import os
from functools import lru_cache
from langchain_groq import ChatGroq

# NOTE: the assignment spec named gemma2-9b-it (extraction/compliance) and
# llama-3.3-70b-versatile (agent reasoning). Both have since been decommissioned
# by Groq (gemma2-9b-it in Aug 2025, llama-3.3-70b-versatile in June 2026) — see
# https://console.groq.com/docs/deprecations. We use Groq's current recommended
# replacements instead, kept swappable via env vars.
PRIMARY_MODEL = os.getenv("GROQ_PRIMARY_MODEL", "openai/gpt-oss-20b")
AGENT_MODEL = os.getenv("GROQ_AGENT_MODEL", "openai/gpt-oss-120b")


@lru_cache
def get_summarizer_llm():
    return ChatGroq(
        model=PRIMARY_MODEL,
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY"),
    )


@lru_cache
def get_agent_llm():
    return ChatGroq(
        model=AGENT_MODEL,
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY"),
    )
