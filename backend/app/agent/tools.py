import json
from typing import Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from ..database import SessionLocal
from .. import crud, models, schemas
from .llm import get_summarizer_llm

EXTRACTION_PROMPT = """You are a life-sciences CRM assistant. Read the field rep's raw
notes about a Healthcare Professional (HCP) interaction and return ONLY a JSON object
(no markdown fences, no commentary) with these exact keys:

{{
  "summary": "2-3 sentence neutral summary of what happened",
  "attendees": "comma-separated list of people present (HCP name plus anyone else mentioned), or empty string",
  "topics_discussed": "comma-separated list of clinical/therapeutic topics",
  "products_discussed": "comma-separated list of product/brand names mentioned, or empty string",
  "materials_shared": "comma-separated list of non-sample materials left behind, e.g. brochures, leave-behinds, or empty string",
  "samples_provided": "comma-separated list of drug samples left with the HCP, or empty string",
  "outcomes": "1 sentence on key outcomes or agreements reached, or empty string",
  "follow_up_actions": "comma-separated list of any next steps mentioned, or empty string",
  "sentiment": "positive | neutral | negative"
}}

Raw notes:
\"\"\"{notes}\"\"\"
"""

COMPLIANCE_PROMPT = """You are a pharma compliance reviewer. Examine these field rep
notes for potential regulatory red flags: off-label promotion, unsubstantiated
efficacy/safety claims, guaranteed outcomes, or inducements. Return ONLY JSON:

{{
  "flagged": true or false,
  "reason": "short explanation, empty string if not flagged"
}}

Notes:
\"\"\"{notes}\"\"\"
"""


def _safe_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.split("\n", 1)[-1] if "\n" in text else text
    try:
        return json.loads(text)
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Tool 1: Log Interaction
# ---------------------------------------------------------------------------
class LogInteractionArgs(BaseModel):
    hcp_name: str = Field(description="Name of the healthcare professional visited")
    raw_notes: str = Field(description="Free-text / dictated notes about the interaction")
    interaction_type: str = Field(
        default="in_person",
        description="One of: in_person, video_call, phone_call, email, conference",
    )
    rep_name: str = Field(default="Field Rep", description="Name of the sales rep logging this")


@tool("log_interaction", args_schema=LogInteractionArgs)
def log_interaction(
    hcp_name: str, raw_notes: str, interaction_type: str = "in_person", rep_name: str = "Field Rep"
) -> str:
    """Log a new HCP interaction. Uses the LLM to summarize the raw notes and
    extract topics, products, samples, follow-ups and sentiment, then persists
    a new Interaction record linked to the (fuzzy-matched or newly-created) HCP."""
    db = SessionLocal()
    try:
        hcp = crud.find_hcp_by_name(db, hcp_name)
        if not hcp:
            hcp = crud.create_hcp(db, schemas.HCPCreate(name=hcp_name))

        llm = get_summarizer_llm()
        extracted = _safe_json(llm.invoke(EXTRACTION_PROMPT.format(notes=raw_notes)).content)

        valid_types = {t.value for t in models.InteractionType}
        if interaction_type not in valid_types:
            interaction_type = "in_person"
        sentiment = extracted.get("sentiment", "neutral")
        if sentiment not in {s.value for s in models.SentimentType}:
            sentiment = "neutral"

        obj = crud.create_interaction(
            db,
            {
                "hcp_id": hcp.id,
                "rep_name": rep_name,
                "interaction_type": interaction_type,
                "raw_notes": raw_notes,
                "summary": extracted.get("summary", raw_notes[:280]),
                "attendees": extracted.get("attendees", ""),
                "topics_discussed": extracted.get("topics_discussed", ""),
                "products_discussed": extracted.get("products_discussed", ""),
                "materials_shared": extracted.get("materials_shared", ""),
                "samples_provided": extracted.get("samples_provided", ""),
                "outcomes": extracted.get("outcomes", ""),
                "follow_up_actions": extracted.get("follow_up_actions", ""),
                "sentiment": sentiment,
            },
        )
        return json.dumps(
            {
                "status": "logged",
                "interaction_id": obj.id,
                "hcp": hcp.name,
                "hcp_id": hcp.id,
                "summary": obj.summary,
                "sentiment": obj.sentiment,
            }
        )
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 2: Edit Interaction
# ---------------------------------------------------------------------------
class EditInteractionArgs(BaseModel):
    interaction_id: str = Field(description="ID of the interaction to edit")
    field: str = Field(
        description=(
            "Field to update: raw_notes, summary, attendees, topics_discussed, "
            "products_discussed, materials_shared, samples_provided, outcomes, "
            "follow_up_actions, sentiment, interaction_type"
        )
    )
    new_value: str = Field(description="New value for that field")
    resummarize: bool = Field(
        default=False,
        description="If true and field is raw_notes, re-run LLM extraction to refresh summary/topics/etc.",
    )


@tool("edit_interaction", args_schema=EditInteractionArgs)
def edit_interaction(interaction_id: str, field: str, new_value: str, resummarize: bool = False) -> str:
    """Modify a single field of a previously logged interaction. Optionally
    re-runs LLM summarization when raw_notes changes."""
    db = SessionLocal()
    try:
        allowed = {
            "raw_notes", "summary", "attendees", "topics_discussed", "products_discussed",
            "materials_shared", "samples_provided", "outcomes", "follow_up_actions",
            "sentiment", "interaction_type",
        }
        if field not in allowed:
            return json.dumps({"status": "error", "message": f"field '{field}' is not editable"})

        updates = {field: new_value}
        if field == "raw_notes" and resummarize:
            llm = get_summarizer_llm()
            extracted = _safe_json(llm.invoke(EXTRACTION_PROMPT.format(notes=new_value)).content)
            updates.update(
                {
                    "summary": extracted.get("summary"),
                    "attendees": extracted.get("attendees"),
                    "topics_discussed": extracted.get("topics_discussed"),
                    "products_discussed": extracted.get("products_discussed"),
                    "materials_shared": extracted.get("materials_shared"),
                    "samples_provided": extracted.get("samples_provided"),
                    "outcomes": extracted.get("outcomes"),
                    "follow_up_actions": extracted.get("follow_up_actions"),
                    "sentiment": extracted.get("sentiment"),
                }
            )

        obj = crud.update_interaction(db, interaction_id, updates)
        if not obj:
            return json.dumps({"status": "error", "message": "interaction not found"})
        return json.dumps({"status": "updated", "interaction_id": obj.id, "hcp_id": obj.hcp_id, "field": field})
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 3: Get HCP History
# ---------------------------------------------------------------------------
class HCPHistoryArgs(BaseModel):
    hcp_name: str = Field(description="Name of the HCP to look up prior interactions for")
    limit: int = Field(default=5, description="Max number of past interactions to return")


@tool("get_hcp_history", args_schema=HCPHistoryArgs)
def get_hcp_history(hcp_name: str, limit: int = 5) -> str:
    """Retrieve a HCP's recent interaction history so the rep/agent has context
    (e.g. what was discussed last time, prior sentiment, open follow-ups)."""
    db = SessionLocal()
    try:
        rows = crud.list_interactions_for_hcp_name(db, hcp_name, limit=limit)
        if not rows:
            return json.dumps({"status": "not_found", "hcp_name": hcp_name})
        history = [
            {
                "interaction_id": r.id,
                "date": r.interaction_date.isoformat(),
                "type": r.interaction_type,
                "summary": r.summary,
                "sentiment": r.sentiment,
                "follow_up_actions": r.follow_up_actions,
            }
            for r in rows
        ]
        return json.dumps({"status": "ok", "hcp_name": hcp_name, "history": history})
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 4: Schedule Follow-up
# ---------------------------------------------------------------------------
class ScheduleFollowupArgs(BaseModel):
    interaction_id: str = Field(description="Interaction to attach the follow-up to")
    follow_up_note: str = Field(description="What needs to happen and roughly when, e.g. 'send new efficacy data by Friday'")


@tool("schedule_followup", args_schema=ScheduleFollowupArgs)
def schedule_followup(interaction_id: str, follow_up_note: str) -> str:
    """Append/set a follow-up action on an interaction, e.g. 'send samples next
    visit' or 'follow up in 2 weeks about trial enrollment'."""
    db = SessionLocal()
    try:
        interaction = crud.get_interaction(db, interaction_id)
        if not interaction:
            return json.dumps({"status": "error", "message": "interaction not found"})
        existing = interaction.follow_up_actions or ""
        merged = f"{existing}; {follow_up_note}".strip("; ") if existing else follow_up_note
        obj = crud.update_interaction(db, interaction_id, {"follow_up_actions": merged})
        return json.dumps({"status": "scheduled", "interaction_id": obj.id, "follow_up_actions": obj.follow_up_actions})
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 5: Compliance Check
# ---------------------------------------------------------------------------
class ComplianceCheckArgs(BaseModel):
    interaction_id: Optional[str] = Field(default=None, description="Existing interaction ID to check, if already logged")
    notes: Optional[str] = Field(default=None, description="Raw notes to check directly if not yet logged")


@tool("check_compliance", args_schema=ComplianceCheckArgs)
def check_compliance(interaction_id: Optional[str] = None, notes: Optional[str] = None) -> str:
    """Run an LLM-based compliance scan for off-label promotion, unsubstantiated
    claims, or inducements, and persist the flag onto the interaction if an ID is given."""
    db = SessionLocal()
    try:
        text = notes
        if interaction_id and not text:
            interaction = crud.get_interaction(db, interaction_id)
            if not interaction:
                return json.dumps({"status": "error", "message": "interaction not found"})
            text = interaction.raw_notes or interaction.summary or ""

        if not text:
            return json.dumps({"status": "error", "message": "no notes provided to check"})

        llm = get_summarizer_llm()
        result = _safe_json(llm.invoke(COMPLIANCE_PROMPT.format(notes=text)).content)
        flagged = bool(result.get("flagged", False))
        reason = result.get("reason", "")

        if interaction_id:
            crud.update_interaction(
                db, interaction_id, {"compliance_flag": reason if flagged else None}
            )
        return json.dumps({"status": "ok", "flagged": flagged, "reason": reason})
    finally:
        db.close()


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    get_hcp_history,
    schedule_followup,
    check_compliance,
]
