from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import AliasChoices, BaseModel, Field

from agent import evaluate_case

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Klymb Context War Agent", version="1.0.0")

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class CaseRequest(BaseModel):
    case_id: str = Field(
        default="unknown_case",
        validation_alias=AliasChoices("case_id", "caseId", "id"),
    )
    question: str = Field(
        min_length=1,
        validation_alias=AliasChoices("question", "query", "prompt"),
    )
    documents: list[dict] = Field(
        min_length=1,
        validation_alias=AliasChoices("documents", "records", "docs"),
    )


@app.get("/")
def serve_home():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "Context War API is running."}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/context-war")
def context_war_endpoint(case: CaseRequest):
    try:
        return evaluate_case(
            case.case_id,
            case.question,
            case.documents,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail="Both AI providers are unavailable or returned invalid results.",
        ) from exc