"""Debug: test with logging to see what happens during failures."""
import httpx, json, time, sys, logging

logging.basicConfig(level=logging.INFO, format='%(name)s - %(levelname)s - %(message)s')

sys.path.insert(0, '.')
from aria.storage.chroma import ChromaVectorStore
from aria.embedding.ollama import OllamaEmbedder
from aria.rag.pipeline import RAGPipeline, _extract_alarm_code
from aria.api.v1.schemas.chat import ChatMessage

embedder = OllamaEmbedder()
vs = ChromaVectorStore(embedder=embedder)
pipeline = RAGPipeline(vector_store=vs, embedder=embedder)

print(f"\nDB count: {vs.count()}")
print(f"Keyword search F3046: {len(vs.search_by_keyword('F3046', k=5))} results")

# Now test the full pipeline 5 times
for i in range(5):
    messages = [ChatMessage(role='user', content='Ho un allarme F3046')]
    
    # Test aretrieve directly
    import asyncio
    results = asyncio.run(pipeline.aretrieve('Ho un allarme F3046'))
    
    print(f"\n--- Run {i+1} ---")
    print(f"  aretrieve returned {len(results)} results")
    if results:
        print(f"  Top result score: {results[0].score:.4f}")
        print(f"  Top result alarm_code: {results[0].metadata.get('alarm_code', 'N/A')}")
        print(f"  Content snippet: {results[0].content[:100]}")
    
    # Test the full generation 
    full_response = ""
    async def run_stream():
        global full_response
        full_response = ""
        async for chunk_str in pipeline.astream_openai_format(messages, "qwen3-vl:235b-cloud"):
            if "[DONE]" in chunk_str:
                break
            try:
                json_str = chunk_str.replace("data: ", "").strip()
                if json_str:
                    data = json.loads(json_str)
                    c = data["choices"][0]["delta"].get("content", "")
                    if c:
                        full_response += c
            except:
                pass
    
    asyncio.run(run_stream())
    status = "FAIL" if "don't have" in full_response.lower() else "OK"
    print(f"  [{status}] Response: {full_response[:120]}")
