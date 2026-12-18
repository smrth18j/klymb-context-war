# AI Usage & Prompt Log — Klymb Context War

## Entry 1: Architecture & Initial Setup
- **Goal:** Choose the best problem for solo execution and set up a clean FastAPI + Gemini/Groq architecture exposing `POST /api/context-war`.
- **Key Decision:** Chose FastAPI instead of plain Streamlit because Context War requires a direct JSON API endpoint (`POST /api/context-war`) returning `decision` and `evidence` (1–5 distinct valid IDs).
- **Next Step:** Generate starter code with strict Python validation so duplicate, unknown, or >5 IDs can never be returned.