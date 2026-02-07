import logging
from typing import Any, Dict, List, cast

import pandas as pd
from aria.vectorstore.chroma import VectorStoreManager
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from openevals.llm import create_llm_as_judge
from openevals.prompts import CORRECTNESS_PROMPT

from aria.core.config import Settings

logger = logging.getLogger("RAG_EVAL_LANGCHAIN")


async def run_evaluation(
    dataset: List[Dict[str, Any]],
    settings: Settings,
    output_path: str,
) -> None:
    """
    Runs the RAG pipeline and evaluates results using LLM-as-a-judge.
    Uses GPT-4o to grade correctness against ground truth.
    """

    try:
        vs_manager = VectorStoreManager()

        generator_llm = ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_HOST,
            client_kwargs={
                "headers": {
                    "Authorization": f"Bearer {settings.OLLAMA_CLOUD_API_KEY.get_secret_value()}"
                }
            }
            if settings.OLLAMA_CLOUD_API_KEY.get_secret_value()
            else {},
            temperature=settings.TEMPERATURE,
        )

        api_key = settings.OPENAI_API_KEY.get_secret_value() if settings.OPENAI_API_KEY else None
        if not api_key:
            logger.warning("OPENAI_API_KEY not found in environment. Judge may fail.")

        correctness_evaluator = create_llm_as_judge(
            prompt=CORRECTNESS_PROMPT,
            model="openai:gpt-4o",
            feedback_key="correctness",
        )

        logger.info("Components initialized successfully. Judge: GPT-4o.")

    except Exception as exc:
        logger.error(f"Component initialization failed: {exc}")
        return

    rag_prompt = ChatPromptTemplate.from_template(
        """
You are a senior maintenance technician. Answer the question based ONLY on the context below.

Context:
{context}

Question: {question}
"""
    )

    retriever = vs_manager.get_retriever(search_type="mmr")
    results: List[Dict[str, Any]] = []

    logger.info(f"Starting evaluation on {len(dataset)} items...")

    for i, item in enumerate(dataset):
        question = item.get("question")
        ground_truth = item.get("ground_truth")

        if not question or not ground_truth:
            logger.warning(f"Skipping item {i}: Missing question or ground_truth.")
            continue

        logger.info(f"Evaluating Q{i + 1}: {question[:50]}...")

        try:
            docs = await retriever.ainvoke(question)
            context_text = "\n\n".join([d.page_content for d in docs])

            chain = rag_prompt | generator_llm | StrOutputParser()
            prediction = await chain.ainvoke({"context": context_text, "question": question})

            eval_result = correctness_evaluator(
                inputs={"question": question},
                outputs={"answer": prediction},
                reference_outputs={"answer": ground_truth},
            )

            eval_result = cast(Dict[str, Any], eval_result)

            # openevals returns dict with 'score' (bool/number) and 'comment'
            score = 1 if eval_result.get("score") else 0  # score is boolean
            reasoning = eval_result.get("comment")

            status = "PASS" if score == 1 else "FAIL"
            logger.info(f"   -> Verdict: {status} (Score: {score})")

            results.append(
                {
                    "question": question,
                    "ground_truth": ground_truth,
                    "generated_answer": prediction,
                    "retrieved_context_preview": context_text[:200] + "...",
                    "judge_score": score,
                    "judge_reasoning": reasoning,
                    "source_files": [d.metadata.get("filename") for d in docs],
                }
            )

        except Exception as exc:
            logger.error(f"Error processing item {i}: {exc}")

    if not results:
        logger.error("No results generated.")
        return

    df = pd.DataFrame(results)
    average_score = df["judge_score"].mean()

    print("\n================================================")
    print("FINAL EVALUATION REPORT")
    print("================================================")
    print(f"Total Questions evaluated: {len(df)}")
    print(f"Average Correctness Score: {average_score:.2%} (GPT-4o Judge)")
    print("================================================")

    df.to_csv(output_path, index=False)
    logger.info(f"Detailed evaluation report saved to: {output_path}")
