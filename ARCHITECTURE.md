# Architecture & Design Notes — AI-First HCP CRM Module

## 1. The "Log Interaction" screen

The screen offers two entry points into the *same* backend pipeline, so data is
identical in shape regardless of how it was captured:

- **Structured form** — rep picks an HCP, interaction type, and types/dictates
  free-text notes. On submit, the notes are still run through the LLM for
  summarization and entity extraction (this isn't just a dumb form — it's the
  same `log_interaction` tool the chat agent uses).
- **Conversational chat** — rep talks to the agent naturally ("Log a visit with
  Dr. Rao, discussed the new cardiology trial, she seemed positive, left 2
  samples"). The LangGraph agent decides which tool(s) to call, executes them,
  and confirms back in plain language.

Both paths write to the same `interactions` table and appear in the same
history feed below the screen.

## 2. Role of the LangGraph agent

The agent is the reasoning layer between a rep's free-form language and the
CRM's structured data model. Concretely, it:

1. **Interprets intent** — decides whether the rep is logging something new,
   editing a past entry, asking for history/context, setting a reminder, or
   flagging a concern — from a single conversational message, no menus.
2. **Extracts structure from unstructured speech** — pulls out the HCP name,
   topics, products, samples, sentiment, and follow-ups from dictated or typed
   notes, so reps can talk the way they naturally would in the field instead
   of filling out forms.
3. **Orchestrates tools, not just answers** — it's given a fixed toolbox (below)
   and calls one or more tools per turn, using each tool's structured JSON
   result to decide what to do next or how to respond (LangGraph's
   agent → tools → agent loop, implemented with a `StateGraph` and
   `tools_condition`/`ToolNode`).
4. **Keeps a human in the loop** — always reports back what it did in plain
   language ("Logged your visit with Dr. Rao — flagged as positive, 2 samples
   noted") rather than silently mutating data, and asks for clarification when
   it truly can't proceed (e.g. an HCP name it can't match).
5. **Applies domain judgment** — e.g. proactively running a compliance check
   when notes sound like they might contain an off-label or efficacy claim,
   the way a trained MSL/compliance-aware colleague would.

## 3. The five tools

| # | Tool | Purpose |
|---|------|---------|
| 1 | `log_interaction` | **(required)** Takes HCP name + raw notes, runs LLM extraction (summary, topics, products, samples, follow-ups, sentiment via a JSON-mode prompt against `gemma2-9b-it`), fuzzy-matches or creates the HCP, and persists a new `Interaction` row. |
| 2 | `edit_interaction` | **(required)** Updates a single field on an existing interaction by ID. If `raw_notes` changes and `resummarize=true`, it re-runs the same LLM extraction so summary/topics/sentiment stay consistent with the edited text. |
| 3 | `get_hcp_history` | Retrieves an HCP's last N interactions (summary, sentiment, follow-ups) so the agent — and the rep — have context before/during a conversation, e.g. "what did we discuss last time?" |
| 4 | `schedule_followup` | Appends a follow-up action/reminder to a specific interaction (e.g. "send updated efficacy data by Friday"), keeping next-steps attached to the record they came from. |
| 5 | `check_compliance` | Runs a second, narrowly-scoped LLM prompt over the notes to flag potential regulatory issues — off-label promotion, unsubstantiated claims, guaranteed outcomes — and persists the flag onto the interaction. This is the "life-science expert" layer: a generic CRM agent wouldn't know to look for this. |

### Why two models

- `gemma2-9b-it` (Groq) is used for the two structured-extraction sub-tasks
  (summarization/entity-extraction inside `log_interaction`/`edit_interaction`,
  and the compliance JSON check) — fast and cheap for constrained JSON output.
- `llama-3.3-70b-versatile` drives the top-level agent loop (tool selection /
  multi-turn reasoning), since larger models are materially more reliable at
  function-calling and multi-step planning.

Both are swappable via `GROQ_PRIMARY_MODEL` / `GROQ_AGENT_MODEL` env vars.

## 4. Data model

- `HCP` — name, specialty, institution, contact info.
- `Interaction` — belongs to an HCP; stores raw notes plus every LLM-derived
  field (summary, topics, products, samples, follow-ups, sentiment,
  compliance flag), interaction type, rep name, and timestamps.

## 5. Tech stack mapping to requirements

| Requirement | Implementation |
|---|---|
| React UI + Redux | `frontend/` — Redux Toolkit slices for HCPs, interactions, chat |
| Python + FastAPI backend | `backend/app/main.py` + routers |
| LangGraph agent | `backend/app/agent/graph.py` — `StateGraph` with `agent`/`tools` nodes |
| Groq LLMs | `backend/app/agent/llm.py` — `gemma2-9b-it` + `llama-3.3-70b-versatile` |
| MySQL/PostgreSQL | SQLAlchemy models, driven by `DATABASE_URL` (defaults to SQLite for zero-config local runs; switch to Postgres/MySQL by changing one env var) |
| Google Inter font | Loaded in `frontend/public/index.html`, set globally in `index.css` |
