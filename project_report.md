# Aster & Row AI Support Agent — Project Report

## 1. Project Overview

This project implements a reliable AI-powered customer support agent for Aster & Row.

The agent supports:

- Knowledge-base question answering using RAG.
- Customer-safe order lookup.
- Multi-turn conversation context.
- Prompt-injection and sensitive-information protection.
- Source-aware policy answers.
- Logging and observability.
- Automated testing and evaluation.

## 2. What Was Built

### RAG

- Markdown knowledge-base documents are loaded and split into sections.
- `all-MiniLM-L6-v2` is used for local embeddings.
- Retrieval uses cosine similarity.
- Active and authoritative documents receive ranking priority.
- Superseded documents are penalized.
- Policy answers include the source filename and relevant heading.

### Order Lookup

- Orders are loaded from `data/orders.json`.
- Order IDs are normalized and validated.
- Only customer-safe fields are returned.
- Internal information such as email, address, risk score, and internal notes is not exposed.
- Missing and invalid orders are handled safely.
- Follow-up questions can reuse the previously mentioned order ID.

### Safety

The agent blocks:

- Prompt-injection attempts.
- Requests for private or internal information.
- Attempts to reveal system instructions or secrets.

Retrieved documents are treated as data, not instructions.

### Conversation Memory

The agent maintains session-level conversation history so that follow-up questions such as:

> "Where is ORD-1007?"

followed by:

> "When will it arrive?"

can be understood correctly.

## 3. Technology Used

- Python
- Google Gemini API
- Sentence Transformers
- NumPy
- PyYAML
- Streamlit
- Pytest
- JSON and Markdown for storage

No production database or vector database was required for this assignment.

## 4. Testing

The project test suite was executed using:
Final result:

26 passed, 1 skipped

The skipped test is the optional live Gemini API test.

The tests cover:

Agent safety
Prompt injection
Sensitive-information protection
Order lookup
Order ID validation
Customer-safe data handling
RAG loading
Retrieval and policy precedence
Shipping retrieval
Conversation handoff
5. Evaluation

The project includes an evaluation suite under:

evaluation/

The evaluation focuses on:

Retrieval quality
Grounded responses
Order tool behavior
Privacy and safety
Multi-turn conversations

Deterministic assertions are used wherever practical so that important safety and tool behaviors do not depend only on an LLM judge.

6. Observability

The application records debugging information in:

logs/agent.log

The logs include safety checks, retrieval information, tool calls, and agent responses.

Secrets and private customer information are not intentionally logged.

7. Known Limitations

The implementation uses the Gemini API for natural-language generation. During development and testing, the available Gemini API quota/rate limit was reached for some requests.

To improve reliability under this limitation, order lookups use a deterministic local path. Therefore, order-related functionality can continue working when the Gemini API is temporarily unavailable.

Policy and general knowledge-base responses still depend on the configured Gemini API.

For production, I would use a production-grade API quota, stronger retry and fallback handling, and potentially a local model fallback.

8. Security

No API keys, credentials, .env files, or private customer data are included in the repository.

The application uses environment variables for configuring the Gemini API key locally.

9. Demo

The Streamlit interface demonstrates: 

Knowledge-base questions
Order lookup
Multi-turn questions
Safe refusal behavior
AI-generated customer support responses

Demo video:

https://drive.google.com/file/d/1Cs_Qv4tOHzr0P9vaQgT_XuVI5H-I_V2X/view?usp=sharing

10. Conclusion

The implementation prioritizes reliability, grounded answers, privacy, and safe behavior rather than unnecessary complexity.

The final system combines RAG, deterministic order lookup, conversation memory, safety checks, observability, and automated testing into a small customer-support application.


