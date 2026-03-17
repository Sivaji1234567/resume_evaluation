import os
import zipfile

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from evaluator import evaluate_skills
from extractor import cleanup_session, save_and_extract
from github_tracker import calculate_github_score, fetch_github_profile
from models import CandidateResult, SessionResult
from parser import parse_resume

# ── App setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Resume Evaluation API",
    description="Upload a ZIP of resumes (PDF/DOCX), evaluate skills and GitHub activity.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store  {session_id: SessionResult}
_sessions: dict[str, SessionResult] = {}


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health", summary="Health check")
def health():
    return {"status": "ok"}


@app.post(
    "/upload-resumes/",
    summary="Upload a ZIP of resumes and evaluate them",
    response_model=SessionResult,
)
async def upload_resumes(file: UploadFile = File(...)):
    # ── 1. Validate file type ─────────────────────────────────────────────────
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip files are accepted.")

    file_bytes = await file.read()
    await file.close()

    # ── 2. Quick ZIP integrity check ─────────────────────────────────────────
    import io
    if not zipfile.is_zipfile(io.BytesIO(file_bytes)):
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid ZIP archive.")

    # ── 3. Extract resumes ────────────────────────────────────────────────────
    try:
        session_id, _extract_dir, resume_paths = save_and_extract(file_bytes, file.filename)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {exc}")

    if not resume_paths:
        cleanup_session(session_id)
        raise HTTPException(
            status_code=422,
            detail="No supported resume files (PDF/DOCX/TXT) found inside the ZIP.",
        )

    # ── 4. Evaluate each resume ───────────────────────────────────────────────
    candidates: list[CandidateResult] = []

    for path in resume_paths:
        parsed = parse_resume(path)
        raw_text: str = parsed["raw_text"]

        # Skill evaluation
        matched_skills, skill_score = evaluate_skills(raw_text)

        # GitHub tracking
        github_data = None
        github_score = 0.0
        if parsed["github_url"]:
            github_data = await fetch_github_profile(parsed["github_url"])
            github_score = calculate_github_score(github_data)

        total_score = round(skill_score + github_score, 2)

        candidates.append(
            CandidateResult(
                filename=os.path.basename(path),
                name=parsed["name"],
                email=parsed["email"],
                github_url=parsed["github_url"],
                matched_skills=matched_skills,
                skill_score=skill_score,
                github_data=github_data,
                github_score=github_score,
                total_score=total_score,
            )
        )

    print("HHHHHHHHHHHHHHHHHHHHHHh",candidates)

    # Sort by total score descending
    candidates.sort(key=lambda c: c.total_score, reverse=True)

    result = SessionResult(
        session_id=session_id,
        total_resumes=len(candidates),
        candidates=candidates,
    )

    _sessions[session_id] = result
    return result


@app.get(
    "/results/{session_id}",
    summary="Get evaluation results for a session",
    response_model=SessionResult,
)
def get_results(session_id: str):
    result = _sessions.get(session_id)
    if not result:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")
    return result


@app.delete(
    "/results/{session_id}",
    summary="Delete a session and its files",
)
def delete_session(session_id: str):
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")
    del _sessions[session_id]
    cleanup_session(session_id)
    return JSONResponse(content={"message": f"Session '{session_id}' deleted."})
