
# Sprint 07 – RAG Testing and Evaluation

## Objective
Validate the end-to-end RAG pipeline, evaluate retrieval relevance, and ensure the assistant can handle both knowledge-base-supported and general questions.

## Implementation

- Added a Knowledge Sources expander in the Streamlit interface.
- Displayed source filenames and relevance scores without exposing full retrieved text.
- Implemented relevance filtering using a provisional threshold of 0.45.
- Added source metadata to retrieved knowledge.
- Enabled general-knowledge responses when no sufficiently relevant knowledge-base content is found.
- Added retrieval error handling so the assistant can fall back to general knowledge when retrieval fails.

## Testing and Results

| Test scenario | Result |
|---|---|
| Fitness knowledge retrieval | Passed |
| Body confidence knowledge retrieval | Passed |
| General knowledge question | Passed |
| Follow-up conversation context | Passed |
| Fitness profile personalisation | Passed |
| Clear conversation | Passed |
| Retrieval failure fallback | Passed |

## Key Decisions

- The assistant is fitness-focused but is not restricted to its knowledge base.
- Retrieved knowledge supplements the LLM's general knowledge.
- Irrelevant knowledge-base content should not be passed as supporting context.
- The relevance threshold is provisional and may require further tuning.

## Outcome

Successfully validated the end-to-end RAG workflow, including retrieval, relevance filtering, source visibility, conversation continuity, and fallback behaviour.

**Sprint Status: Completed**
