# Bonus 1: Design Notes

## Overview

This project implements a question-answering system using FastAPI and LLaMA 3.1 Instruct via the HuggingFace OpenAI-compatible API. The system fetches messages from a public API, organizes them by member, and generates a structured prompt for the model. The model then answers user questions using only the provided context.

The design focuses on leveraging the LLM’s ability to summarize, count, and extract information from text while preventing it from making up data.

---

## Why This Approach

- **Direct LLM Prompting:** All messages are sent as a structured prompt, grouped by member. This allows the model to reason over the content and generate answers dynamically.  
- **Grouped Messages by Member:** Organizing messages by user helps the model identify relevant context for each question more accurately.  
- **Explicit Prompt Instructions:** The prompt instructs the model to:
  - Count, list, or summarize information when needed.
  - Provide available context if the exact answer is missing.
  - Avoid hallucination or fabricating information.

This approach is simple to implement, requires minimal infrastructure, and is fully dynamic — any new messages from the API are automatically included.

---

## Alternatives Considered

1. **Semantic Search with a Vector Database**
   - Messages could be converted into embeddings and stored in a vector database (FAISS, Pinecone, or Weaviate).  
   - At query time, the most relevant messages would be retrieved for the model to process.  
   - *Pros:* Scales better for large datasets; reduces token usage.  
   - *Cons:* Requires additional infrastructure and retrieval logic.

2. **Structured Data Extraction**
   - Extract entities like trips, cars, restaurants, and other preferences into structured tables.  
   - Queries would then use structured data for accurate counting or aggregation.  
   - *Pros:* High accuracy and precise answers.  
   - *Cons:* Less flexible and requires preprocessing.

3. **Hybrid Approach**
   - Combine semantic search with structured extraction, then use the model for natural-language answers.  
   - *Pros:* Balances scalability, accuracy, and natural-language quality.  
   - *Cons:* More complex to implement and maintain.

---

## Design Decisions Made

- Chose **direct LLM prompting** for simplicity and fast iteration.  
- Grouped messages by user to improve comprehension and reasoning.  
- Added instructions in the prompt for counting, summarizing, and returning context if necessary.  
- Ensured that the system **never fabricates information** but can provide context about the person if the exact answer is missing.

This design strikes a balance between usability, accuracy, and maintainability for small-to-medium datasets while staying closely aligned with the current code implementation.
