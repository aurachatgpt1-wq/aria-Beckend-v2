# API Reference

## Base URL

```
http://localhost:8000
```

## OpenAI-Compatible Endpoints

AriA RAG implements OpenAI-compatible chat completions API.

### List Models

```http
GET /v1/models
```

**Response**:
```json
{
  "object": "list",
  "data": [
    {
      "id": "gpt-oss:20b-cloud",
      "object": "model",
      "created": 1706745600,
      "owned_by": "aria-backend"
    }
  ]
}
```

### Chat Completions

```http
POST /v1/chat/completions
```

**Request Body**:
```json
{
  "model": "gpt-oss:20b-cloud",
  "messages": [
    {"role": "user", "content": "What is the maintenance procedure for turbines?"}
  ],
  "stream": false
}
```

**Parameters**:
- `model` (string, optional): Model name (uses default from config)
- `messages` (array, required): Array of message objects
  - `role` (string): "user" or "assistant"
  - `content` (string): Message text
- `stream` (boolean, optional): Enable streaming response (default: false)

#### Non-Streaming Response

**Response** (stream=false):
```json
{
  "id": "chatcmpl-1706745600",
  "object": "chat.completion",
  "created": 1706745600,
  "model": "gpt-oss:20b-cloud",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Based on the maintenance documentation...\n\nSources:\n- turbine_manual.pdf\n- maintenance_guide.pdf"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "total_tokens": 0
  }
}
```

#### Streaming Response

**Response** (stream=true):

Server-Sent Events (SSE) format:

```
data: {"id":"chatcmpl-1706745600","object":"chat.completion.chunk","created":1706745600,"model":"gpt-oss:20b-cloud","choices":[{"index":0,"delta":{"content":"Based"},"finish_reason":null}]}

data: {"id":"chatcmpl-1706745600","object":"chat.completion.chunk","created":1706745600,"model":"gpt-oss:20b-cloud","choices":[{"index":0,"delta":{"content":" on"},"finish_reason":null}]}

...

data: [DONE]
```

## Health Endpoints

### Root Health Check

```http
GET /
```

**Response**:
```json
{
  "status": "healthy",
  "service": "aria-backend",
  "version": "0.0.1",
  "timestamp": 1706745600
}
```

### Health Check

```http
GET /health
```

**Response**:
```json
{
  "status": "healthy",
  "service": "aria-backend",
  "version": "0.0.1",
  "timestamp": 1706745600
}
```

## Error Responses

### Validation Error

```json
{
  "detail": [
    {
      "loc": ["body", "messages"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### Server Error

```json
{
  "detail": "Internal server error"
}
```

## Usage Examples

### cURL

```bash
# List models
curl http://localhost:8000/v1/models

# Non-streaming chat
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "What is preventive maintenance?"}],
    "stream": false
  }'

# Streaming chat
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Explain turbine maintenance"}],
    "stream": true
  }'
```

### Python

```python
import httpx

# Using httpx
client = httpx.Client()

response = client.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "messages": [
            {"role": "user", "content": "What is routine inspection?"}
        ],
        "stream": False
    }
)

print(response.json())
```

### JavaScript

```javascript
// Fetch API
const response = await fetch('http://localhost:8000/v1/chat/completions', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    messages: [
      { role: 'user', content: 'What safety procedures should I follow?' }
    ],
    stream: false
  })
});

const data = await response.json();
console.log(data.choices[0].message.content);
```

## Rate Limiting

No rate limiting currently implemented.

## Authentication

No authentication currently required.
