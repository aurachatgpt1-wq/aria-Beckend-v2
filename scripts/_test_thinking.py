"""Quick test: thinking mode + streaming speed."""
import httpx
import json
import time

t0 = time.time()
first_token_time = None
full = ""

with httpx.stream(
    "POST",
    "http://localhost:8000/v1/chat/completions",
    json={"messages": [{"role": "user", "content": "Ho un allarme F2101"}], "stream": True},
    timeout=180,
) as resp:
    for line in resp.iter_lines():
        if not line.startswith("data: "):
            continue
        payload = line[6:]
        if payload == "[DONE]":
            break
        try:
            data = json.loads(payload)
            content = data["choices"][0]["delta"].get("content", "")
            if content:
                if first_token_time is None:
                    first_token_time = time.time() - t0
                full += content
        except (json.JSONDecodeError, KeyError):
            pass

total = time.time() - t0
has_think = "<think>" in full
think_end = full.find("</think>")
if think_end > 0:
    think_text = full[full.find("<think>") + 7 : think_end].strip()
    answer = full[think_end + 8 :].strip()
else:
    think_text = ""
    answer = full

print(f"First token: {first_token_time:.1f}s")
print(f"Total: {total:.1f}s")
print(f"Thinking: {has_think}")
if think_text:
    print(f"Think length: {len(think_text)} chars")
    print(f"Think preview: {think_text[:200]}...")
print(f"\nAnswer:\n{answer[:500]}")
