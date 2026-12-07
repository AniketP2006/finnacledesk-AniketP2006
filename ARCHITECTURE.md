# FinnacleDesk Architecture

FinnacleDesk separates **AI reasoning and extraction** from **authorization, financial rules, and state changes**. Prompts guide the model, while privacy checks, call limits, expense claim decisions, and manager approvals are enforced in Python.

## System Diagram

```mermaid
flowchart TD
    classDef client fill:#eff6ff,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef api fill:#e0e7ff,stroke:#4338ca,stroke-width:2px,color:#1e1b4b
    classDef agent fill:#f0fdfa,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef receipt fill:#fffbeb,stroke:#d97706,stroke-width:2px,color:#78350f
    classDef approval fill:#fff1f2,stroke:#e11d48,stroke-width:2px,color:#881337
    classDef ai fill:#f5f3ff,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef store fill:#f1f5f9,stroke:#475569,stroke-width:2px,color:#0f172a

    UI(["Employee Chat UI"]):::client --> API["FastAPI Server & Handler"]:::api
    MGR(["Manager Browser"]):::client --> APPROVAL["Manager Approval (HMAC)"]:::approval

    API -->|"Text question"| AGENT["Privacy Guard & LangGraph Agent"]:::agent
    API -->|"Receipt upload"| RECEIPT["Receipt Flow & Reader"]:::receipt

    AGENT <-->|"MCP + _meta"| MCP["MCP Server (Handbook & Claims)"]:::agent
    AGENT -->|"Up to 4 calls"| AI["Gemini API / Replay & LangSmith"]:::ai
    RECEIPT -->|"Extract fields"| AI
    RECEIPT -->|"Confirmed"| RULES["Python Claim Rules"]:::receipt

    MCP --> CHROMA[("ChromaDB Vector Index")]:::store
    MCP --> DB[("SQLite Claims DB & CSVs")]:::store
    RULES --> DB
    RULES -->|"manager_review"| APPROVAL
    APPROVAL --> DB
```

## Request & Data Flows

1. **Entry & Routing (`main.py`, `handler.py`, `approval_pages.py`)**
   - `main.py` serves the chat UI (`ui/index.html`), staff API (`GET /api/employees`), chat endpoint (`POST /api/chat`), and manager approval routes (`GET /manager`, `GET /approve`, `POST /approve`).
   - `handler.py` validates the caller against `data/employees.csv` and routes each message through receipt handling, the privacy guard, or the agent loop.

2. **Policy & Claims Q&A (`guard.py`, `agent.py`, `mcp_runtime.py`, `finnacle_mcp_server/server.py`, `handbook_search.py`)**
   - `guard.refusal_for()` blocks messages referencing another employee's staff ID (`\b[Ee]\d{3,4}\b`) before any AI call is made.
   - `mcp_runtime.py` runs `agent.answer()` with a fresh stdio MCP session in a worker thread and attaches `asker_id` in request `_meta`.
   - `agent.py` uses a LangGraph `StateGraph` (`model` -> `route` -> `tools` -> `model`) capped at `MAX_AI_CALLS = 4`.
   - `finnacle_mcp_server/server.py` exposes `search_handbook` (top-5 cosine similarity search in ChromaDB `chroma_data/`) and `get_my_expense_claims` (zero-argument schema `NoInput` with `extra="forbid"`, reading `asker_id` strictly from `_meta`).
   - `handler.py` validates cited rule IDs against the passages returned by `search_handbook` and assigns a confidence level (`verified`, `partial`, or `unsure`).

3. **Receipt Processing & Deterministic Rules (`receipt_flow.py`, `receipt_reader.py`, `claim_decision.py`, `claim_rules.py`, `claims_store.py`)**
   - `receipt_reader.py` sends uploaded PNG/JPEG/WebP receipt bytes to Gemini with a structured Pydantic JSON schema (`ReceiptReading`) and omits image bytes from LangSmith traces.
   - `receipt_flow.py` stores pending details in `waiting_claims` (`data/claims.db`) so the employee can confirm, correct (`vendor`, `date`, `total`), or cancel.
   - On confirmation, `claim_decision.py` and pure-Python `claim_rules.decide_claim()` evaluate `FIN-001` (grade meal limit from `data/rule_card.csv`), `FIN-003` (30-day deadline), `FIN-008` (duplicate `(vendor, expense_date)` lookup), and `AUTO-001` guardrails (meal category, `ORDER_PHRASES` prompt-injection check, and auto-approval limit).

4. **Human-in-the-Loop Manager Approval (`approvals.py`, `links.py`, `approval_pages.py`)**
   - Claims marked `manager_review` receive 48-hour links (`claim_id.decision.expiry.signature`) signed with HMAC-SHA256 using `data/approval.key`.
   - Signatures are verified in constant time with `hmac.compare_digest()`, and `links.record_decision()` applies a single conditional `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` inside a transaction so only the first click wins.

5. **Observability, Replay & CI Evals (`model_mode.py`, `evals/`, `.github/workflows/evals.yml`)**
   - Gemini calls use Tenacity exponential backoff (`3` attempts) and LangSmith tracing (`gemini_call`, `gemini_agent_call`, `gemini_receipt_read`, `finnacledesk_message`).
   - Setting `MODEL_MODE=replay` replays recorded responses from `evals/recordings/` so `uv run pytest evals` runs deterministically in CI without API keys or live model calls.
