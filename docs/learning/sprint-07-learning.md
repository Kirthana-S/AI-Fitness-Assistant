
# Sprint 07 – Learning Notes: RAG Testing and Evaluation

## 1. Why RAG Evaluation Matters

Building a RAG pipeline is not enough. We need to verify that it retrieves relevant information and provides useful responses.

Testing helps identify:
- Irrelevant document retrieval.
- Missing knowledge-base context.
- Incorrect source attribution.
- Failures when the vector database is unavailable.

## 2. Retrieval Relevance

The vector database returns documents based on their distance from the query embedding.

Our implementation transforms the returned distance into a score:

similarity = 1 / (1 + distance)

This is a transformed distance score, not a probability or calibrated relevance percentage.

We introduced a provisional relevance threshold of 0.45 to filter out low-scoring results.

## 3. Why General Knowledge Is Still Important

An LLM has pretrained knowledge that it can use independently of our knowledge base.

RAG supplements that knowledge with information from our own documents.

Our assistant therefore follows two paths:

- Relevant documents found: provide retrieved context alongside the user's question.
- No sufficiently relevant documents: answer using general knowledge without claiming that the knowledge base supports the answer.

## 4. Source Attribution

Each stored document includes source metadata.

This allows the application to identify which knowledge-base file contributed to the retrieved context.

The interface displays:
- Source filename.
- Relevance score.

## 5. Error Handling and Fallback

Retrieval can fail if the vector database or embedding service is unavailable.

We added error handling so that a retrieval failure does not automatically prevent the assistant from answering.

The application can continue using the LLM's general knowledge when retrieval is unavailable.

## 6. Key Concepts Learned

- RAG evaluation.
- Semantic retrieval relevance.
- Distance-based scoring.
- Relevance threshold filtering.
- Source metadata and attribution.
- LLM general knowledge versus external knowledge.
- Error handling and fallback mechanisms.

## 7. Code Reference

### Relevance score transformation

Reference pattern from `vector_store.py`:

```python
similarities = [1 / (1 + distance) for distance in distances]
results["similarities"] = [similarities]
```

### Relevance filtering

Reference pattern from `app.py`:

```python
if score >= RELEVANCE_THRESHOLD:
    # Keep the retrieved document
```

### Source metadata

Reference pattern from `app.py`:

```python
source = retrieved_sources[i].get("source", "Unknown")
```

### Retrieval fallback

Reference pattern:

```python
try:
    results = search_documents(user_input, n_results=3)
except Exception:
    # Continue without retrieved knowledge
```

*These are concise reference patterns, not complete copies of the application's source code.*

## Outcome

The RAG pipeline is now tested end to end. The assistant can use relevant external knowledge, retain general LLM knowledge, and handle retrieval failures gracefully.
