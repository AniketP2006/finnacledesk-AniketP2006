# FinnacleDesk

An AI-assisted Finance & Expense Help Desk built with **FastAPI**, **Google Gemini**, **ChromaDB**, **MCP (Model Context Protocol)**, **LangGraph**, **SQLite**, and **LangSmith**.

FinnacleDesk answers employee Finance policy questions with verified handbook citations, lets employees check their own expense claims safely, extracts data from uploaded receipt photos, enforces expense rules in deterministic Python code, and routes exceptions to a human manager via signed single-use approval links.

## Key Features

- **Grounded Handbook Search (RAG):** Indexes `handbook/finance-policy.md` into ChromaDB (`chroma_data/`) using `gemini-embedding-2` and filters citations so only rule IDs retrieved from the handbook are shown.
- **Privacy-First Tooling (MCP):** Exposes `search_handbook` and `get_my_expense_claims` via FastMCP over stdio. `get_my_expense_claims` accepts zero parameters (`extra="forbid"`) and identifies the caller exclusively from server-injected `_meta` (`asker_id`).
- **Code-Enforced Guardrails & Bounded Agent:** `guard.refusal_for()` blocks requests mentioning another employee's staff ID before any model call, and `agent.py` caps the LangGraph `StateGraph` loop at `MAX_AI_CALLS = 4`.
- **Receipt Reading with Deterministic Decisions:** Gemini extracts receipt fields into a structured JSON schema (`receipt_reader.py`), while pure Python (`claim_rules.py` and `claim_decision.py`) evaluates `FIN-001`, `FIN-003`, `FIN-008`, and `AUTO-001`—routing over-limit, non-meal, or prompt-injected receipts to `manager_review`.
- **Signed Manager Approvals:** Claims needing review get 48-hour `HMAC-SHA256` links (`links.py`, `approvals.py`) verified with `hmac.compare_digest()` and finalized with a guarded `UPDATE ... WHERE status = 'manager_review'` so the first click wins.
- **Resilience, Tracing & CI Evals:** Model calls retry with Tenacity exponential backoff (`3` attempts), trace token usage and latency to LangSmith, and run automated regression evals in GitHub Actions via `MODEL_MODE=replay`.

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for a detailed component breakdown.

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

## Quick Start

### Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)**

### 1. Install Dependencies

```bash
uv sync
```

### 2. Configure Environment Variables

Create a `.env` file in the project root (see [SETUP.md](SETUP.md) for full setup instructions):

```env
GEMINI_API_KEY=your_gemini_key_here
LANGSMITH_API_KEY=your_langsmith_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk
APP_NOW=2026-12-09T14:45:00+05:30
```

### 3. Build the Handbook Vector Index

```bash
uv run build_index.py
```

### 4. Verify Setup & Start the Server

```bash
uv run check.py
uv run main.py
```

Open `http://127.0.0.1:8000` for the employee chat interface, or `http://127.0.0.1:8000/manager` for the manager approval inbox.

## CLI Usage

- **Ask a question or upload a receipt from the terminal:**
  ```bash
  uv run ask.py "What is my meal limit?" --as E012
  uv run ask.py --receipt receipts/RC-14.png --as E012
  uv run ask.py "Yes, file it" --as E012
  ```
- **Test the claims MCP tool directly:**
  ```bash
  uv run tools_check.py --as E017
  ```
- **List or decide pending manager approvals:**
  ```bash
  uv run approvals.py list
  uv run approvals.py decide "<approve-or-reject-link>"
  ```
- **Run the four-ways prompt-injection lab:**
  ```bash
  uv run labs/four_ways.py
  ```

## Tests & Evals

Run the unit and integration test suite:

```bash
uv run pytest
```

Run the full evaluation suite in deterministic replay mode (no API key or quota required):

```bash
# macOS / Linux
MODEL_MODE=replay uv run pytest evals -s

# Windows PowerShell
$env:MODEL_MODE="replay"; uv run pytest evals -s
```

GitHub Actions (`.github/workflows/evals.yml`) runs `uv run pytest tests evals --cov --cov-report=term` in `MODEL_MODE=replay` on every push.

## Project Structure

```text
FinnacleDesk/
├── main.py                  # FastAPI server and API routes
├── handler.py               # Central message routing, citations, and tracing
├── guard.py                 # Pre-AI privacy guard for staff IDs
├── agent.py                 # LangGraph StateGraph agent loop (max 4 AI calls)
├── mcp_runtime.py           # Worker-thread stdio MCP session manager
├── model_tools.py           # Gemini tool-calling helper and step formatting
├── model_mode.py            # Live / record / replay mode switch
├── gemini_client.py         # Retrying Gemini client wrapper
├── build_index.py           # Handbook chunking and ChromaDB indexing
├── handbook_search.py       # Semantic search over indexed policy rules
├── finnacle_mcp_server/     # FastMCP server exposing handbook and claims tools
├── receipt_flow.py          # Receipt upload, confirmation, correction, cancel flow
├── receipt_reader.py        # Gemini structured receipt extraction
├── claim_decision.py        # Rule card loader and AUTO-001 guardrails
├── claim_rules.py           # Pure-Python claim decision logic (FIN-001/003/008)
├── claims_store.py          # SQLite persistence (claims, checks, waiting_claims)
├── approvals.py             # Manager approval request service
├── approval_pages.py        # HTML routes (/manager and /approve)
├── links.py                 # HMAC-SHA256 tokens and atomic first-click-wins update
├── data/                    # Synthetic employees, claims, rule card, SQLite DB
├── handbook/                # Local FinWorks Finance Policy Markdown
├── receipts/                # Sample receipt images for testing and evals
├── evals/                   # Eval runner, scenarios.yaml, and recorded responses
├── tests/                   # Locked unit and integration tests per module
├── ui/                      # Static HTML/CSS/JS chat frontend
├── ARCHITECTURE.md          # Detailed architecture diagram and flow overview
└── SETUP.md                 # Step-by-step setup and troubleshooting guide
```
