"""Test consistency: run the same query 5 times like the frontend."""
import httpx, json, time

BASE = 'http://localhost:8000/v1/chat/completions'

for i in range(5):
    sid = f'consistency_{i}_{int(time.time())}'
    payload = {
        'messages': [{'role': 'user', 'content': 'Ho un allarme F3046'}],
        'model': 'qwen3-vl:235b-cloud',
        'stream': False,
        'session_id': sid
    }
    r = httpx.post(BASE, json=payload, timeout=120)
    d = json.loads(r.text)
    content = d['choices'][0]['message']['content']
    status = "FAIL" if "don't have" in content.lower() else "OK"
    print(f"[{status}] Run {i+1}: {content[:100]}")
