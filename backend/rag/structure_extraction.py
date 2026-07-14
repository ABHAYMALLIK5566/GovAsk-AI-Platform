from __future__ import annotations

import re

_HEADING_RE = re.compile(r"^(#{1,6}\s+.+|[A-Z][A-Z0-9 ,'/&-]{6,80})$")
_NUMBERED_STEP_RE = re.compile(r"^\s*(\d{1,2}[.)]|step\s*\d{1,2}[:.]?)\s+", re.IGNORECASE)
_BULLET_RE = re.compile(r"^\s*[-*•]\s+")
_PHONE_RE = re.compile(r"(\+?\d{1,3}[-.\s]?)?(\(?\d{2,4}\)?[-.\s]?)?\d{6,9}\b")
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_LAW_REF_RE = re.compile(
    r"\b((?:[A-Z][a-zA-Z']*\s){1,5}(?:Act|Rule[s]?|Regulation[s]?|Ordinance)(?:,?\s?\d{4})?)\b"
)

def detect_heading(line: str) -> bool:
    line = line.strip()
    if not line or len(line) > 90:
        return False
    return bool(_HEADING_RE.match(line))

def detect_numbered_step(line: str) -> bool:
    return bool(_NUMBERED_STEP_RE.match(line))

def detect_bullet(line: str) -> bool:
    return bool(_BULLET_RE.match(line))

def extract_contacts(text: str) -> list[str]:
    emails = _EMAIL_RE.findall(text)
    phones = [m.group(0).strip() for m in _PHONE_RE.finditer(text) if len(re.sub(r"\D", "", m.group(0))) >= 7]
    return sorted(set(emails + phones))

def extract_legal_references(text: str) -> list[str]:
    return sorted(set(m.strip() for m in _LAW_REF_RE.findall(text)))

def chunk_structure_metadata(chunk_text: str) -> dict:

    lines = chunk_text.splitlines()
    headings = [line.strip() for line in lines if detect_heading(line)]
    has_procedure_steps = any(detect_numbered_step(line) for line in lines)
    has_bullets = any(detect_bullet(line) for line in lines)
    contacts = extract_contacts(chunk_text)
    legal_refs = extract_legal_references(chunk_text)

    return {
        "headings": headings[:5],
        "has_procedure_steps": has_procedure_steps,
        "has_bullets": has_bullets,
        "contacts": contacts,
        "legal_references": legal_refs,
    }
