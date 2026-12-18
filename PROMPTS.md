# AI Usage & Prompt Log — Klymb Context War

## Entry 1: Architecture & Initial Setup
- **Goal:** Choose the best problem for solo execution and set up a clean FastAPI + Gemini/Groq architecture exposing `POST /api/context-war`.
- **Key Decision:** Chose FastAPI instead of plain Streamlit because Context War requires a direct JSON API endpoint (`POST /api/context-war`) returning `decision` and `evidence` (1–5 distinct valid IDs).
- **Next Step:** Generate starter code with strict Python validation so duplicate, unknown, or >5 IDs can never be returned.

## Entry 2: Core API, Fallback LLM & Strict Evidence Validator

- **Goal:** Generate `agent.py`, `main.py`, and `static/index.html` for the Context War API and a one-click demo UI.
- **Key Decision:** Use Gemini (`gemini-2.5-flash`) as the primary LLM and Groq (`llama-3.3-70b-versatile`) as the fallback. Validate every response in Python before returning it.
- **Prompt Steering:** Prioritize final policies and official corrections, accept one proven disqualifier, and return `insufficient_info` for unresolved evidence gaps or equal-authority conflicts.
- **Debugging:** Identified that silently removing invalid citations or inserting an arbitrary ID could reduce scoring accuracy. Updated validation to reject invalid outputs and trigger fallback.
- **Evidence Rules:** Require 1–5 distinct IDs present in the supplied documents. Return HTTP 503 if both providers fail.
- **Testing Plan:** Verify the Nexa/Asha demo returns `eligible` with `["D1", "D3", "D5"]`. Test duplicate IDs, unknown IDs, empty evidence, corrections, and provider fallback.
- **Next Step:** Copy the files into the repository, run local tests, and record actual results.