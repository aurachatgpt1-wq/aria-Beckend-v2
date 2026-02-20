"""Debug script to check qwen3 think mode output."""
import asyncio
import json
from aria.rag.pipeline import RAGPipeline
from aria.api.v1.schemas.chat import ChatMessage

pipeline = RAGPipeline()
msgs = [ChatMessage(role="user", content="Ho un allarme F2101")]

async def debug():
    full_text = ""
    async for chunk_str in pipeline.astream_openai_format(msgs, "qwen3-vl:235b-cloud"):
        if "[DONE]" in chunk_str:
            break
        try:
            js = chunk_str.replace("data: ", "").strip()
            if js:
                d = json.loads(js)
                c = d["choices"][0]["delta"].get("content", "")
                full_text += c
        except:
            pass
    
    print(f"Total output length: {len(full_text)}")
    has_think = "<think>" in full_text
    print(f"Has think tags: {has_think}")
    if has_think:
        think_end = full_text.find("</think>")
        print(f"Think block length: {think_end}")
        print(f"Think content preview: {full_text[:500]}")
        print("---")
        print(f"After think: {full_text[think_end+8:think_end+500]}")
    else:
        print(f"First 800 chars:")
        print(repr(full_text[:800]))

asyncio.run(debug())
