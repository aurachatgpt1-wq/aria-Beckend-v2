"""Debug endpoints for RAG system diagnostics."""

import logging
from fastapi import APIRouter, Query

from aria.api.dependencies import RAGPipelineDep, SettingsDep
from aria.api.v1.schemas.chat import ChatMessage

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/debug/retrieval")
async def debug_retrieval(
    query: str = Query(...),
    k: int = Query(5),
    pipeline: RAGPipelineDep = None,
    settings: SettingsDep = None,
):
    """Debug endpoint: show what documents are retrieved for a query.
    
    This helps diagnose why the RAG system is giving wrong or hallucinated answers.
    
    Args:
        query: The search query
        k: Number of results to retrieve
        
    Returns:
        List of retrieved documents with scores and metadata
    """
    try:
        results = await pipeline.aretrieve(query, k=k)

        
        return {
            "query": query,
            "num_results": len(results),
            "results": [
                {
                    "rank": i + 1,
                    "filename": r.metadata.get("filename", "Unknown"),
                    "relevance_score": round(r.score, 3),
                    "relevance_percentage": f"{r.score * 100:.1f}%",
                    "content_preview": r.content[:200] + "..." if len(r.content) > 200 else r.content,
                    "metadata": r.metadata,
                }
                for i, r in enumerate(results)
            ],
            "confidence_level": "HIGH" if results and results[0].score > 0.7 else "MEDIUM" if results and results[0].score > 0.5 else "LOW",
            "debug_info": {
                "retrieval_k": k,
                "retrieval_fetch_k": settings.RETRIEVAL_FETCH_K,
                "retrieval_lambda_mult": settings.RETRIEVAL_LAMBDA_MULT,
                "message": f"Top result has {results[0].score * 100:.1f}% relevance" if results else "No results found - consider updating documentation or query",
            }
        }
    except Exception as e:
        logger.error(f"Error in debug retrieval: {e}")
        return {
            "error": str(e),
            "query": query,
            "num_results": 0,
            "results": [],
        }


@router.get("/debug/rag-diagnostics")
async def debug_rag_diagnostics(
    query: str = Query(...),
    pipeline: RAGPipelineDep = None,
    settings: SettingsDep = None,
):
    """Full RAG pipeline diagnostics.
    
    Shows: retrieval results, context formatting, and quality checks.
    
    Args:
        query: The search query
        
    Returns:
        Detailed diagnostics of the RAG pipeline
    """
    try:
        # Build dummy message list for history
        messages = [ChatMessage(role="user", content=query)]
        
        # 1. Get retrieval results
        results = await pipeline.aretrieve(query)
        
        # 2. Format history
        history_str = pipeline._format_history(messages) if len(messages) > 1 else "No history"
        
        # 3. Format context
        if results:
            context_str = "\n\n---\n\n".join([
                f"[{r.metadata.get('filename', 'Unknown')}]\n{r.content[:150]}..."
                for r in results
            ])
        else:
            context_str = "No documents found"
        
        # 4. Confidence assessment
        if not results:
            confidence = "CRITICAL: No documents retrieved"
            confidence_score = 0.0
        elif results[0].score < 0.5:
            confidence = "LOW: Retrieved documents have low relevance"
            confidence_score = results[0].score
        elif results[0].score < 0.6:
            confidence = "MEDIUM: Consider checking if answer is accurate"
            confidence_score = results[0].score
        else:
            confidence = "HIGH: Retrieved documents are relevant"
            confidence_score = results[0].score
        
        return {
            "query": query,
            "diagnostics": {
                "retrieval": {
                    "documents_found": len(results),
                    "top_relevance_score": round(results[0].score, 3) if results else 0,
                    "confidence_assessment": confidence,
                    "expected_accuracy": "Very High" if confidence_score > 0.7 else "Medium" if confidence_score > 0.5 else "Very Low - likely hallucination",
                },
                "context": {
                    "history_messages": len([m for m in messages if hasattr(m, 'role')]),
                    "history_length_chars": len(history_str),
                    "context_length_chars": len(context_str),
                    "preview": context_str[:300] + "..." if len(context_str) > 300 else context_str,
                },
                "configuration": {
                    "temperature": settings.TEMPERATURE,
                    "retrieval_k": settings.RETRIEVAL_K,
                    "fetch_k": settings.RETRIEVAL_FETCH_K,
                    "lambda_mult": settings.RETRIEVAL_LAMBDA_MULT,
                },
                "recommendations": _get_recommendations(results, confidence_score),
            }
        }
    except Exception as e:
        logger.error(f"Error in RAG diagnostics: {e}")
        return {
            "error": str(e),
            "query": query,
            "diagnostics": None,
        }


def _get_recommendations(results: list, confidence_score: float) -> list[str]:
    """Generate recommendations based on retrieval confidence."""
    recommendations = []
    
    if not results:
        recommendations.append("❌ NO DOCUMENTS RETRIEVED: Check if documents are ingested into vector store")
        recommendations.append("💡 Try: Run 'make ingest' to load documents, then retry")
        return recommendations
    
    if confidence_score < 0.5:
        recommendations.append("⚠️ LOW CONFIDENCE RETRIEVAL - System may hallucinate")
        recommendations.append("💡 Consider: Adding more relevant documentation or improving document structure")
        recommendations.append("💡 Answer may be inaccurate - verify with user")
    
    if confidence_score < 0.6:
        recommendations.append("⚠️ MODERATE CONFIDENCE - Check response accuracy")
        recommendations.append("💡 If answer is wrong, documentation may need to be added or improved")
    
    if confidence_score >= 0.7:
        recommendations.append("✅ HIGH CONFIDENCE RETRIEVAL - Response should be accurate")
    
    return recommendations
