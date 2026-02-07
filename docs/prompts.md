# Prompt Engineering Guide

## RAG System Prompt

The system prompt is critical for RAG quality. Located in `src/aria/rag/prompts.py`.

### Current System Prompt

```python
RAG_SYSTEM_TEMPLATE = """
You are an expert assistant for industrial plant maintenance.
Answer questions based ONLY on the provided context.

Context:
{context}

Previous conversation:
{history}

Current question: {question}

Instructions:
- Answer precisely based on the context
- If the context doesn't contain the answer, say so
- Include relevant technical details
- Cite sources when available
"""
```

## Prompt Optimization Strategies

### 1. Context Formatting

**Current**:
```python
context_str = "\n\n".join([
    f"[Source: {d.metadata.get('filename')}]\n{d.page_content}"
    for d in documents
])
```

**Improved** (with relevance scores):
```python
context_str = "\n\n".join([
    f"[Source: {d.metadata.get('filename')} | Relevance: {d.metadata.get('score', 'N/A')}]\n{d.page_content}"
    for d in documents
])
```

### 2. Few-Shot Examples

Add examples to guide response format:

```python
RAG_SYSTEM_TEMPLATE = """
You are an expert maintenance assistant.

Examples:
Q: What is the oil capacity of pump P-101?
A: According to maintenance_manual.pdf section 3.2, pump P-101 has an oil capacity of 15 liters...

Q: How often should bearings be inspected?
A: The inspection schedule in preventive_maintenance.pdf states that bearings should be inspected monthly...

Now answer based on the context below:

Context:
{context}

Question: {question}
"""
```

### 3. Role-Based Prompts

Tailor to user expertise:

```python
def get_system_prompt(user_role: str):
    if user_role == "technician":
        return "You are a maintenance technician assistant. Provide step-by-step procedures..."
    elif user_role == "engineer":
        return "You are an engineering consultant. Provide technical analysis and design rationale..."
    elif user_role == "manager":
        return "You are a maintenance manager assistant. Focus on scheduling, costs, and compliance..."
```

### 4. Chain-of-Thought Prompting

Encourage reasoning:

```python
RAG_SYSTEM_TEMPLATE = """
Answer the maintenance question following these steps:

1. Identify relevant information in the context
2. Explain the reasoning
3. Provide the answer
4. Cite sources

Context:
{context}

Question: {question}

Let's think step by step:
"""
```

### 5. Structured Output

Request specific format:

```python
RAG_SYSTEM_TEMPLATE = """
Answer in this format:

**Answer**: [Direct answer]

**Details**: [Supporting information]

**Sources**: [Document references]

**Safety Notes**: [If applicable]

Context:
{context}

Question: {question}
"""
```

## Retrieval Optimization

### Query Expansion

Improve retrieval by expanding queries:

```python
async def expand_query(query: str, llm: ChatOllama) -> str:
    """Generate alternative phrasings."""
    expansion_prompt = f"""
    Generate 3 alternative phrasings of this question:
    {query}

    Output as comma-separated list.
    """
    expanded = await llm.ainvoke(expansion_prompt)
    return f"{query}, {expanded}"
```

### Hypothetical Document Embeddings (HyDE)

Generate hypothetical answer, then search:

```python
async def hypothetical_answer(query: str, llm: ChatOllama) -> str:
    """Generate hypothetical answer to improve retrieval."""
    hyde_prompt = f"""
    Given this question: {query}

    Generate a hypothetical answer that might appear in a maintenance manual.
    Focus on technical details and procedures.
    """
    return await llm.ainvoke(hyde_prompt)

# Use in retrieval
hypothetical = await hypothetical_answer(query, llm)
documents = await retriever.ainvoke(hypothetical)
```

## Context Management

### Context Window Optimization

```python
def truncate_context(documents: List[Document], max_tokens: int = 2000) -> str:
    """Truncate context to fit token limit."""
    context_parts = []
    current_tokens = 0

    for doc in documents:
        doc_tokens = len(doc.page_content) // 4  # Rough estimate
        if current_tokens + doc_tokens > max_tokens:
            break
        context_parts.append(f"[{doc.metadata['filename']}]\n{doc.page_content}")
        current_tokens += doc_tokens

    return "\n\n".join(context_parts)
```

### Relevance Filtering

```python
def filter_by_relevance(documents: List[Document], threshold: float = 0.7) -> List[Document]:
    """Filter documents below relevance threshold."""
    return [d for d in documents if d.metadata.get('score', 0) >= threshold]
```

## History Management

### Summarization

Summarize long conversations:

```python
async def summarize_history(messages: List[ChatMessage], llm: ChatOllama) -> str:
    """Summarize conversation history."""
    if len(messages) <= 5:
        return format_history(messages)

    summary_prompt = f"""
    Summarize this conversation, focusing on:
    - Main topics discussed
    - Key maintenance issues
    - Important technical details

    Conversation:
    {format_history(messages)}
    """
    return await llm.ainvoke(summary_prompt)
```

## Evaluation Prompts

### LLM-as-a-Judge

```python
JUDGE_PROMPT = """
Evaluate if the generated answer correctly answers the question based on the reference answer.

Question: {question}
Reference Answer: {reference}
Generated Answer: {generated}

Score 1 if correct, 0 if incorrect.

Reasoning: [Explain your evaluation]
Score: [0 or 1]
"""
```

## Best Practices

1. **Be Specific**: Avoid vague instructions
2. **Use Examples**: Few-shot examples improve consistency
3. **Set Constraints**: Explicitly state what NOT to do
4. **Format Output**: Request structured responses
5. **Iterate**: Test and refine prompts with real queries
6. **Version Control**: Track prompt changes

## Testing Prompts

```python
# tests/unit/test_prompts.py
def test_prompt_formatting():
    from aria.rag.prompts import RAG_SYSTEM_TEMPLATE

    formatted = RAG_SYSTEM_TEMPLATE.format(
        context="Test context",
        history="No history",
        question="Test question"
    )

    assert "Test context" in formatted
    assert "Test question" in formatted
```

## Monitoring Prompt Performance

Track metrics:
- Response accuracy (evaluation score)
- Response length
- Source citation rate
- "I don't know" rate (good for unanswerable questions)
- User feedback (thumbs up/down)
