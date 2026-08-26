Yes. Keep `project\_report.md` \*\*short and reviewer-friendly\*\*. You can copy-paste this:



````md

\# Aster \& Row AI Support Agent — Project Report



\## 1. Project Overview



This project implements a reliable AI-powered customer support agent for Aster \& Row.



The agent supports:



\- Knowledge-base question answering using RAG.

\- Customer-safe order lookup.

\- Multi-turn conversation context.

\- Prompt-injection and sensitive-information protection.

\- Source-aware answers for company policies.

\- Logging and observability.

\- Automated tests and evaluation.



\## 2. What Was Built



\### RAG

\- Markdown knowledge-base documents are loaded and split into sections.

\- `all-MiniLM-L6-v2` is used for local embeddings.

\- Retrieval uses cosine similarity.

\- Active and official documents receive ranking priority.

\- Superseded documents are penalized.

\- Retrieved answers include the source filename and heading.



\### Order Lookup

\- Orders are loaded from `data/orders.json`.

\- Order IDs are normalized and validated.

\- Customer-safe fields are returned.

\- Internal information such as email, address, risk score, and internal notes is never exposed.

\- Missing or invalid orders are handled safely.

\- Follow-up questions can reuse the previously mentioned order ID.



\### Safety

The agent blocks:

\- Prompt-injection attempts.

\- Requests for private or internal information.

\- Attempts to reveal system instructions or secrets.



Retrieved documents are treated as data and not as instructions.



\### Conversation Memory



The agent maintains session-level conversation history so that follow-up questions such as:



> "Where is ORD-1007?"



followed by:



> "When will it arrive?"



can be understood correctly.



\## 3. Technology Used



\- Python

\- Google Gemini API

\- Sentence Transformers

\- NumPy

\- PyYAML

\- Streamlit

\- Pytest

\- JSON/Markdown files for storage



No production database or vector database was required for this assignment.



\## 4. Testing



The project test suite was executed using:



```bash

python -m pytest -v

````



Final result:



\*\*26 passed, 1 skipped\*\*



The skipped test is the optional live Gemini API test.



The tests cover:



\* Agent safety

\* Prompt injection

\* Sensitive information protection

\* Order lookup

\* Order ID validation

\* Customer-safe data handling

\* RAG loading

\* Retrieval and policy precedence

\* Shipping retrieval

\* Conversation handoff



\## 5. Evaluation



The project includes an evaluation suite under:



```text

evaluation/

```



The evaluation focuses on:



\* Retrieval quality

\* Grounded responses

\* Order tool behavior

\* Privacy and safety

\* Multi-turn conversations



Deterministic tests are used wherever practical so that important safety and tool behaviors do not depend only on an LLM judge.



\## 6. Observability



The application records useful debugging information in:



```text

logs/agent.log

```



The logs include safety checks, retrieval information, tool calls, and agent responses.



Secrets and private customer information are not intentionally logged.



\## 7. Known Limitation



The current implementation uses the Gemini API for natural-language generation. During development and final testing, the available Gemini API quota/rate limit was reached for some requests.



To make the application more reliable under this limitation, order lookups were implemented with a local deterministic path. Therefore, order-related functionality can continue working even when the Gemini API is temporarily unavailable.



Policy and general knowledge-base responses still depend on the configured Gemini API.



A production version would use a production-grade model/API quota, stronger retry and fallback handling, and potentially a local model fallback.



\## 8. Security



No API keys, credentials, `.env` files, or private customer data are included in the repository.



The repository contains an `.env.example`/environment-variable approach for configuring the Gemini API key locally.



\## 9. Demo



The Streamlit interface provides a simple customer-facing demonstration of:



\* Knowledge-base questions

\* Order lookup

\* Multi-turn questions

\* Safe refusal behavior

\* AI-generated customer support responses



\## 10. Conclusion



The goal of this implementation was to prioritize reliability and safe behavior rather than build a large or overly complex system.



The final system combines RAG, deterministic order tools, conversation memory, safety checks, observability, and automated testing into a small customer-support application.



```



\### One important thing



\*\*Do not say that Gemini's limitation is the project's main failure.\*\* Frame it as a \*\*known external API limitation\*\* and emphasize that you added a deterministic local fallback for order functionality.



Also, don't put your actual Gemini API key anywhere in `project\_report.md` or GitHub.

```

## Demo Video

[Watch the Aster & Row Support Agent Demo](https://drive.google.com/file/d/1Cs_Qv4tOHzr0P9vaQgT_XuVI5H-I_V2X/view?usp=sharing)

