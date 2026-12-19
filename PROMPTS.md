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

## Entry 3 — Evidence Citation Fix & Live Render Verification (2026-12-18)

### Goal
Ensure decisions cite the applicable final policy when available, alongside the student records that prove the result. Deploy and verify the public endpoint on Render.

### Issue Found (Before Fix)
Running `python test_cases.py` locally returned 6/6 correct decisions, but only 4/6 full PASS results because two cases omitted the policy ID `D1` from `evidence`.

- `disqualifier` returned `["D4"]`, expected `["D1", "D4"]`.
- `correction` returned `["D3", "D5"]`, expected `["D1", "D3", "D5"]`.

### Prompt Update (`agent.py` → `SYSTEM_PROMPT`)
Added explicit citation rules.

> Evidence must prove both the applicable rule and the relevant student facts.
>
> For eligible decisions, cite the final policy and the records proving each requirement.
>
> For ineligible decisions, cite the final policy and the record proving one disqualifier.
>
> For corrected records, cite the effective correction and the applicable policy. Avoid citing superseded records unless needed to establish an unresolved conflict.

### Deployment & Configuration
- **Platform:** Render Web Service (Free tier)
- **Live URL:** https://klymb-context-war.onrender.com
- **Deployed Commit:** `fe45f07`
- **Primary Model:** `gemini-3.5-flash` via Google GenAI
- **Fallback Model:** `openai/gpt-oss-120b` via Groq
- **Build Fix:** Replaced the Windows Conda `pip freeze` output in `requirements.txt` with six direct dependencies: `fastapi`, `uvicorn`, `google-genai`, `groq`, `python-dotenv`, and `pydantic`. Saved the file as UTF-8 to resolve the earlier UTF-16 LE encoding issue.

### Verification Results (Local & Live)

Command

```powershell
python test_cases.py https://klymb-context-war.onrender.com
```
### Groq Fallback Verification (2026-12-18)
Temporarily overrode `GEMINI_API_KEY` in the PowerShell session with an invalid key to force failover to `openai/gpt-oss-120b` (Groq). Re-ran `python test_cases.py`:
- **Result:** **6/6 PASS** (HTTP `200 OK`)
- **Note:** On `conflict`, Groq returned `insufficient_info` citing `['D5', 'D6']` (without `D1`); all other cases matched Gemini's exact citations.
  
 ### Expanded Edge-Case Verification (2026-12-19)
Expanded `test_cases.py` from 6 to 16 cases (adding `correction_chain`, `conflicting_official`, `unrelated_students`, `superseded_disqualifier`, `conflicting_corrections`, `disqualifier_over_missing_info`, `disqualifier_over_conflict`, `draft_cannot_override_final`, `missing_student_record`, and `cgpa_boundary`).
- **Result:** **16/16 PASS** against `https://klymb-context-war.onrender.com`
