# AI-First CRM — HCP Module: Log Interaction Screen

A "Log Interaction" screen for pharma/life-sciences field reps that supports
logging Healthcare Professional (HCP) interactions via either a **structured
form** or a **conversational chat interface**, backed by a **LangGraph** agent
with 5 tools running on **Groq** LLMs.

See [`ARCHITECTURE.md`](./ARCHITECTURE.md) for the design write-up (agent role,
tool descriptions, data model).

## Stack

- **Frontend:** React + Redux Toolkit, Google Inter font
- **Backend:** Python, FastAPI
- **Agent:** LangGraph (`langgraph` + `langchain-groq`)
- **LLMs:** Groq `gemma2-9b-it` (extraction/compliance) + `llama-3.3-70b-versatile` (agent reasoning)
- **Database:** SQLAlchemy — SQLite by default (zero config), swappable to PostgreSQL/MySQL

## Prerequisites

- Python 3.10+
- Node.js 18+
- A free Groq API key: https://console.groq.com (Settings → API Keys)

## 1. Backend setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# then edit .env and paste your GROQ_API_KEY

python seed.py                  # creates hcp_crm.db and seeds 3 sample HCPs
uvicorn app.main:app --reload --port 8000
```

Backend now runs at `http://localhost:8000`. Interactive API docs at
`http://localhost:8000/docs`.

### Using PostgreSQL or MySQL instead of SQLite

Set `DATABASE_URL` in `.env`, e.g.:

```
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/hcp_crm
```

then `pip install psycopg2-binary` (or `pymysql` for MySQL) and re-run
`python seed.py` to create tables against the new database.

## 2. Frontend setup

```bash
cd frontend
npm install
npm start
```

Runs at `http://localhost:3000` and talks to the backend at
`http://localhost:8000` (override with `REACT_APP_API_URL` if needed).

## 3. Using the app

- **Structured Form tab:** pick an HCP, type notes, submit — the same LLM
  extraction pipeline used by chat summarizes/tags it automatically.
- **Chat with Agent tab:** talk naturally, e.g.:
  - *"Log a visit with Dr. Anjali Rao — discussed the new cardiology trial
    data, she was positive, left 2 samples."*
  - *"What did we last discuss with Dr. Marcus Chen?"*
  - *"Edit that last interaction — she actually wants a follow-up call, not
    an email."*
  - *"Schedule a follow-up to send updated efficacy data next week."*
- **Recent Interactions** below the screen shows everything logged, with
  inline summary editing.

## Project structure

```
backend/
  app/
    agent/
      llm.py        # Groq client factory (2 models)
      tools.py       # the 5 LangGraph tools
      graph.py       # LangGraph StateGraph (agent <-> tools loop)
    routers/
      hcps.py
      interactions.py  # structured-form REST path
      chat.py          # conversational agent path
    models.py, schemas.py, crud.py, database.py, main.py
  seed.py
  requirements.txt
frontend/
  src/
    store/           # Redux Toolkit slices (hcps, interactions, chat)
    components/       # LogInteractionScreen, StructuredForm, ChatInterface, InteractionList
    api/api.js
ARCHITECTURE.md        # conceptual write-up (agent role + 5 tools)
```

## Notes

- Both the structured form and the chat agent write through the **same**
  `log_interaction` / `edit_interaction` tool functions, so data stays
  consistent regardless of entry point.
- `check_compliance` and the extraction step in `log_interaction` both call
  the LLM with a JSON-only prompt and a defensive parser, since Groq's
  smaller models don't guarantee tool-call-formatted structured output on
  every call.
- No API keys are committed; `.env` is gitignored — copy `.env.example`.
