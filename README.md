# Klymb Context War

A FastAPI eligibility verification agent that evaluates campus placement policy documents and student records using strict hierarchical rules and citation enforcement.

- **Live URL:** https://klymb-context-war.onrender.com
- **Deployed Commit:** `fe45f07`
- **Primary Model:** `gemini-3.5-flash` (Google GenAI)
- **Fallback Model:** `openai/gpt-oss-120b` (Groq)

## Endpoints

- `GET /` — Interactive web UI for testing verification cases
- `GET /health` — Health check endpoint
- `POST /api/context-war` — Evaluates a JSON case and returns the decision with supporting evidence IDs

## Sample Request & Response

**Request (`POST /api/context-war`):**
```json
{
  "question": "Does Asha qualify?",
  "documents": [
    {"id": "D1", "text": "FINAL policy: Nexa requires a CGPA of at least 7.0 and zero active backlogs."},
    {"id": "D2", "text": "DRAFT policy: Nexa requires a CGPA of at least 7.5."},
    {"id": "D3", "text": "Official transcript: Asha has a CGPA of 7.2."},
    {"id": "D4", "text": "Placement newsletter: Nexa interviews are scheduled next Friday."},
    {"id": "D5", "text": "Official registrar record: Asha has zero active backlogs."}
  ]
}