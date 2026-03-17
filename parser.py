import os
import re
from typing import Optional

# ── PDF ──────────────────────────────────────────────────────────────────────
def _extract_pdf(file_path: str) -> str:
    try:
        import pdfplumber
        text_parts: list[str] = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        return "\n".join(text_parts)
    except Exception:
        return ""


# ── DOCX ─────────────────────────────────────────────────────────────────────
def _extract_docx(file_path: str) -> str:
    try:
        from docx import Document
        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except Exception:
        return ""


# ── TXT ──────────────────────────────────────────────────────────────────────
def _extract_txt(file_path: str) -> str:
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""


# ── Dispatcher ────────────────────────────────────────────────────────────────
def extract_text(file_path: str) -> str:
    """Return plain text from a PDF, DOCX, or TXT file."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return _extract_pdf(file_path)
    elif ext == ".docx":
        return _extract_docx(file_path)
    elif ext == ".txt":
        return _extract_txt(file_path)
    return ""


# ── Field extraction helpers ──────────────────────────────────────────────────
def extract_email(text: str) -> Optional[str]:
    pattern = r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
    match = re.search(pattern, text)
    return match.group(0) if match else None


def extract_github_url(text: str) -> Optional[str]:
    """Return the first GitHub profile URL found in the resume text."""
    # Matches: https://github.com/username  or  github.com/username
    pattern = r"(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9\-]+)"
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return f"https://github.com/{match.group(1)}"
    return None


def extract_name(text: str) -> Optional[str]:
    """
    Heuristic: the candidate's name is typically the first non-empty line
    that looks like a person's name (2-4 capitalised words, no digits).
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    name_pattern = re.compile(r"^([A-Z][a-z]+)(\s[A-Z][a-z]+){1,3}$")
    for line in lines[:10]:  # Only check the first 10 lines
        if name_pattern.match(line):
            return line
    return None


# ── Full resume parser ────────────────────────────────────────────────────────
def parse_resume(file_path: str) -> dict:
    """
    Parse a single resume file and return a dict with:
    - raw_text
    - name
    - email
    - github_url
    """
    text = extract_text(file_path)
    return {
        "raw_text": text,
        "name": extract_name(text),
        "email": extract_email(text),
        "github_url": extract_github_url(text),
    }
