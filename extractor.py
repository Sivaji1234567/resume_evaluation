import os
import shutil
import uuid
import zipfile

BASE_UPLOAD_DIR = "uploads"
BASE_EXTRACT_DIR = "extracted_resumes"

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def _ensure_dirs():
    os.makedirs(BASE_UPLOAD_DIR, exist_ok=True)
    os.makedirs(BASE_EXTRACT_DIR, exist_ok=True)


def save_and_extract(file_bytes: bytes, original_filename: str) -> tuple[str, str, list[str]]:
    """
    Save the uploaded ZIP bytes to disk, extract its contents, and return
    (session_id, extraction_dir, list_of_resume_file_paths).

    Only files with allowed extensions (.pdf, .docx, .txt) are kept.
    """
    _ensure_dirs()

    session_id = str(uuid.uuid4())
    upload_dir = os.path.join(BASE_UPLOAD_DIR, session_id)
    extract_dir = os.path.join(BASE_EXTRACT_DIR, session_id)
    os.makedirs(upload_dir, exist_ok=True)
    os.makedirs(extract_dir, exist_ok=True)

    zip_path = os.path.join(upload_dir, original_filename)

    # Write ZIP to disk
    with open(zip_path, "wb") as f:
        f.write(file_bytes)

    # Extract all files
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(extract_dir)

    # Collect only allowed resume files (skip __MACOSX and hidden files)
    resume_paths: list[str] = []
    for root, dirs, files in os.walk(extract_dir):
        # Skip macOS metadata directories
        dirs[:] = [d for d in dirs if not d.startswith("__") and not d.startswith(".")]
        for fname in files:
            if fname.startswith(".") or fname.startswith("__"):
                continue
            ext = os.path.splitext(fname)[1].lower()
            if ext in ALLOWED_EXTENSIONS:
                resume_paths.append(os.path.join(root, fname))

    return session_id, extract_dir, resume_paths


def cleanup_session(session_id: str):
    """Remove all uploaded and extracted files for a given session."""
    for base in (BASE_UPLOAD_DIR, BASE_EXTRACT_DIR):
        folder = os.path.join(base, session_id)
        if os.path.exists(folder):
            shutil.rmtree(folder)
