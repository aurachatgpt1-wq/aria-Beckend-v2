"""Debug: test which parameter combination causes the failure."""
import httpx, json, time

BASE = 'http://localhost:8000/v1/chat/completions'
MSG = [{'role': 'user', 'content': 'Ho un allarme F3046'}]

def test(name, payload):
    r = httpx.post(BASE, json=payload, timeout=120)
    d = json.loads(r.text)
    content = d['choices'][0]['message']['content']
    status = "FAIL" if "don't have" in content.lower() else "OK"
    print(f"[{status}] {name}: {content[:80]}")

# Test combinations
test("no extras", {'messages': MSG})

test("model only", {'messages': MSG, 'model': 'qwen3-vl:235b-cloud'})

test("stream only", {'messages': MSG, 'stream': False})

sid_a = f'sidA_{int(time.time())}'
test("session_id only", {'messages': MSG, 'session_id': sid_a})

sid_b = f'sidB_{int(time.time())}'
test("model+stream", {'messages': MSG, 'model': 'qwen3-vl:235b-cloud', 'stream': False})

sid_c = f'sidC_{int(time.time())}'
test("model+session", {'messages': MSG, 'model': 'qwen3-vl:235b-cloud', 'session_id': sid_c})

sid_d = f'sidD_{int(time.time())}'
test("stream+session", {'messages': MSG, 'stream': False, 'session_id': sid_d})

sid_e = f'sidE_{int(time.time())}'
test("ALL (like frontend)", {'messages': MSG, 'model': 'qwen3-vl:235b-cloud', 'stream': False, 'session_id': sid_e})
