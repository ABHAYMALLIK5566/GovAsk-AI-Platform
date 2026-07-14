from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form

from database.operations import (
    get_department_by_code,
    get_services,
    get_documents,
    get_document_owner,
    delete_document,
    set_document_approval_status,
    log_audit,
)
from schemas.document import DocumentMetadataIn, DocumentApprovalRequest
from services import indexer, retriever_cache
from routes.rbac import require_officer, require_department_admin, require_department_match
from .deps import get_current_user

router = APIRouter(prefix="/documents", tags=["Documents"])

_ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".html", ".htm", ".png", ".jpg", ".jpeg", ".tiff", ".bmp"}

@router.get("")
def list_documents(department_code: str | None = None, approval_status: str | None = None, current_user=Depends(get_current_user)):
    department_id = None
    if department_code:
        dept = get_department_by_code(department_code)
        if not dept:
            raise HTTPException(status_code=404, detail="Unknown department_code")
        department_id = dept["department_id"]
    return get_documents(department_id=department_id, approval_status=approval_status)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    department_code: str = Form(...),
    service_code: str | None = Form(None),
    title: str | None = Form(None),
    document_type: str | None = Form(None),
    law: str | None = Form(None),
    rule: str | None = Form(None),
    government_fee: str | None = Form(None),
    timeline: str | None = Form(None),
    office: str | None = Form(None),
    contact: str | None = Form(None),
    current_user=Depends(require_officer),
):
    ext = Path(file.filename).suffix.lower()
    if ext not in _ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext or 'unknown'}")

    dept = get_department_by_code(department_code)
    if not dept:
        raise HTTPException(status_code=404, detail="Unknown department_code")

    require_department_match(current_user, dept["department_id"])

    service_id = None
    if service_code:
        matches = [s for s in get_services(dept["department_id"]) if s["code"] == service_code]
        if not matches:
            raise HTTPException(status_code=404, detail="Unknown service_code for this department")
        service_id = matches[0]["service_id"]

    metadata = DocumentMetadataIn(
        department_code=department_code,
        service_code=service_code,
        title=title,
        document_type=document_type,
        law=law,
        rule=rule,
        government_fee=government_fee,
        timeline=timeline,
        office=office,
        contact=contact,
    ).model_dump(exclude={"department_code", "service_code"})

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp) / file.filename
        tmp_path.write_bytes(await file.read())

        indexer.configure_models()
        _, chunk_count, document_id = indexer.index_file(
            uploaded_by=current_user["uid"],
            file_path=tmp_path,
            department_id=dept["department_id"],
            service_id=service_id,
            metadata=metadata,
        )

    retriever_cache.invalidate_retriever(dept["department_id"])
    log_audit(current_user["uid"], "upload_document", resource=f"documents/{document_id}", detail={"filename": file.filename, "chunk_count": chunk_count})

    return {"document_id": document_id, "chunk_count": chunk_count, "approval_status": "pending"}

@router.put("/{document_id}/approval")
def set_approval(document_id: int, body: DocumentApprovalRequest, current_user=Depends(require_department_admin)):
    owner = get_document_owner(document_id)
    if owner is None:
        raise HTTPException(status_code=404, detail="Document not found")

    result = set_document_approval_status(document_id, body.status)
    log_audit(current_user["uid"], "set_document_approval", resource=f"documents/{document_id}", detail={"status": body.status})
    retriever_cache.invalidate_all()
    return result

@router.delete("/{document_id}")
def remove_document(document_id: int, current_user=Depends(require_department_admin)):
    filename = delete_document(document_id)
    if filename is None:
        raise HTTPException(status_code=404, detail="Document not found")
    retriever_cache.invalidate_all()
    log_audit(current_user["uid"], "delete_document", resource=f"documents/{document_id}", detail={"filename": filename})
    return {"status": "deleted", "filename": filename}
