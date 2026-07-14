from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Optional

import bcrypt
from jose import jwt
from psycopg2 import errors as pg_errors
from psycopg2.extras import Json

from .db import get_connection

_DUMMY_HASH = bcrypt.hashpw(b"dummy", bcrypt.gensalt(12)).decode()

def create_user(name: str, email: str, password_hash: str, role: str = "citizen", department_id: Optional[int] = None):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO users (name, email, password_hash, role, department_id)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING uid
            """,
            (name, email, password_hash, role, department_id),
        )
        uid = cur.fetchone()["uid"]
        conn.commit()
        return uid
    except pg_errors.UniqueViolation:
        conn.rollback()
        return None
    finally:
        cur.close()
        conn.close()

def verify_user(email: str, password: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT uid, password_hash, role, department_id FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    if user:
        valid = bcrypt.checkpw(password.encode("utf-8"), user["password_hash"].encode("utf-8"))
        return (user["uid"], user["role"], user["department_id"]) if valid else None

    bcrypt.checkpw(password.encode("utf-8"), _DUMMY_HASH.encode("utf-8"))
    return None

def get_user_role(uid: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT role FROM users WHERE uid = %s", (uid,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row["role"] if row else None

def get_user_role_and_department(uid: str):

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT role, department_id FROM users WHERE uid = %s", (uid,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return (row["role"], row["department_id"]) if row else (None, None)

def set_user_role(uid: str, role: str):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE users SET role = %s WHERE uid = %s RETURNING uid, email, role",
            (role, uid),
        )
    except pg_errors.CheckViolation:
        conn.rollback()
        cur.close()
        conn.close()
        raise ValueError(f"'{role}' is not a valid role.")

    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return dict(row) if row else None

def set_user_department(uid: str, department_id: int | None):

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET department_id = %s WHERE uid = %s RETURNING uid, email, role, department_id",
        (department_id, uid),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return dict(row) if row else None

def get_user_by_email(email: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT uid, name, email, role FROM users WHERE email = %s", (email,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row

def ensure_super_admin(name: str, email: str, password_hash: str):

    existing = get_user_by_email(email)
    conn = get_connection()
    cur = conn.cursor()
    try:
        if existing is None:
            cur.execute(
                """
                INSERT INTO users (name, email, password_hash, role)
                VALUES (%s, %s, %s, 'super_admin')
                RETURNING uid
                """,
                (name, email, password_hash),
            )
            action = "created"
        else:
            cur.execute(
                """
                UPDATE users SET role = 'super_admin', password_hash = %s, is_active = TRUE
                WHERE email = %s
                """,
                (password_hash, email),
            )
            action = "promoted"
        conn.commit()
        return action
    finally:
        cur.close()
        conn.close()

def delete_user(uid: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT email FROM users WHERE uid = %s", (uid,))
    user = cur.fetchone()
    if not user:
        cur.close()
        conn.close()
        return None

    cur.execute("DELETE FROM users WHERE uid = %s", (uid,))
    conn.commit()
    cur.close()
    conn.close()
    return {"email": user["email"]}

def get_session_owner(session_id: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT uid FROM sessions WHERE session_id = %s", (session_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row["uid"] if row else None

def get_latest_session(uid: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT session_id FROM sessions WHERE uid = %s ORDER BY last_activity DESC LIMIT 1",
        (uid,),
    )
    session = cur.fetchone()
    cur.close()
    conn.close()
    return session["session_id"] if session else None

def create_session(uid: str, metadata: Optional[dict] = None):
    if metadata is None:
        metadata = {"title": "New Chat"}
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO sessions (uid, metadata)
        VALUES (%s, %s)
        RETURNING session_id
        """,
        (uid, Json(metadata)),
    )
    session_id = cur.fetchone()["session_id"]
    conn.commit()
    cur.close()
    conn.close()
    return session_id

def update_session_metadata(session_id: str, metadata: dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE sessions SET metadata = %s WHERE session_id = %s",
        (Json(metadata), session_id),
    )
    conn.commit()
    cur.close()
    conn.close()

def get_session_metadata(session_id: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT metadata FROM sessions WHERE session_id = %s", (session_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row["metadata"] if row else None

def get_user_sessions(uid: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM sidebar_sessions WHERE uid = %s ORDER BY last_activity DESC",
        (uid,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def update_session_stats(session_id: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE sessions
        SET last_activity = NOW(), updated_at = NOW(), message_count = message_count + 2
        WHERE session_id = %s
        """,
        (session_id,),
    )
    conn.commit()
    cur.close()
    conn.close()

def delete_session(session_id: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT session_id FROM sessions WHERE session_id = %s", (session_id,))
    res = cur.fetchone()
    if not res:
        cur.close()
        conn.close()
        return None

    cur.execute("DELETE FROM sessions WHERE session_id = %s", (session_id,))
    conn.commit()
    cur.close()
    conn.close()
    return True

def retrieve_message(session_id: str, limit: Optional[int] = None):
    conn = get_connection()
    cur = conn.cursor()
    query = """
        SELECT role, content FROM conversation_context
        WHERE session_id = %s
        ORDER BY created_at
    """
    params = [session_id]
    if limit:
        query += " LIMIT %s"
        params.append(limit)
    cur.execute(query, tuple(params))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"role": r["role"], "content": r["content"]} for r in rows]

def save_query(uid, session_id, content, token_count, model_name, created_at, department_id=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO queries (uid, session_id, content, token_count, model_name, query_time, department_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING qid
        """,
        (uid, session_id, content, token_count, model_name, created_at, department_id),
    )
    qid = cur.fetchone()["qid"]
    conn.commit()
    cur.close()
    conn.close()
    return qid

def save_response(
    qid, uid, session_id, content, cached_tokens, tokens_generated, latency_ms, provider,
    cost=0, response_code=200, created_at=None, confidence_score=None, source_document_ids=None,
):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO responses (
            qid, uid, session_id, content, cached_tokens, tokens_generated, latency_ms,
            provider, cost, response_code, created_at, confidence_score, source_document_ids
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING rid
        """,
        (
            qid, uid, session_id, content, cached_tokens, tokens_generated, latency_ms,
            provider, cost, response_code, created_at, confidence_score, source_document_ids,
        ),
    )
    rid = cur.fetchone()["rid"]
    conn.commit()
    cur.close()
    conn.close()
    return rid

def get_chat_history(session_id: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM chat_history WHERE session_id = %s ORDER BY query_time",
        (session_id,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def get_departments():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM departments WHERE is_active = TRUE ORDER BY name")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def get_department_by_code(code: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM departments WHERE code = %s", (code,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row

def get_services(department_id: Optional[int] = None):
    conn = get_connection()
    cur = conn.cursor()
    if department_id:
        cur.execute("SELECT * FROM services WHERE department_id = %s AND is_active = TRUE ORDER BY name", (department_id,))
    else:
        cur.execute("SELECT * FROM services WHERE is_active = TRUE ORDER BY name")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def create_document(
    uploaded_by: str, filename: str, file_type: str, department_id: Optional[int] = None,
    service_id: Optional[int] = None, metadata: Optional[dict] = None,
):
    metadata = metadata or {}
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO documents (
            uploaded_by, filename, file_type, department_id, service_id,
            document_type, title, law, rule, procedure_summary, required_documents,
            government_fee, timeline, office, contact, version, effective_date,
            language, approval_status, keywords, source_url
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING document_id
        """,
        (
            uploaded_by, filename, file_type, department_id, service_id,
            metadata.get("document_type"), metadata.get("title"), metadata.get("law"),
            metadata.get("rule"), metadata.get("procedure_summary"), metadata.get("required_documents"),
            metadata.get("government_fee"), metadata.get("timeline"), metadata.get("office"),
            metadata.get("contact"), metadata.get("version", "1.0"), metadata.get("effective_date"),
            metadata.get("language", "en"), metadata.get("approval_status", "pending"),
            metadata.get("keywords"), metadata.get("source_url"),
        ),
    )
    document_id = cur.fetchone()["document_id"]
    conn.commit()
    cur.close()
    conn.close()
    return document_id

def update_document_chunk_count(document_id: int, chunk_count: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE documents SET chunk_count = %s WHERE document_id = %s",
        (chunk_count, document_id),
    )
    conn.commit()
    cur.close()
    conn.close()

def set_document_approval_status(document_id: int, status: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE documents SET approval_status = %s WHERE document_id = %s RETURNING document_id, approval_status",
        (status, document_id),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return dict(row) if row else None

def save_chunk(document_id: int, chunk_index: int, content: str, metadata: dict, embedding, department_id=None, service_id=None):
    conn = get_connection()
    cur = conn.cursor()
    vector_literal = "[" + ",".join(str(x) for x in embedding) + "]"
    cur.execute(
        """
        INSERT INTO document_chunks (document_id, chunk_index, content, metadata, embedding, department_id, service_id)
        VALUES (%s, %s, %s, %s, %s::vector, %s, %s)
        """,
        (document_id, chunk_index, content, Json(metadata), vector_literal, department_id, service_id),
    )
    conn.commit()
    cur.close()
    conn.close()

def get_documents(department_id: Optional[int] = None, approval_status: Optional[str] = None):
    conn = get_connection()
    cur = conn.cursor()
    clauses, params = [], []
    if department_id:
        clauses.append("department_id = %s")
        params.append(department_id)
    if approval_status:
        clauses.append("approval_status = %s")
        params.append(approval_status)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    cur.execute(
        f"""
        SELECT document_id, filename, department_id, service_id, document_type, title,
               approval_status, version, effective_date, chunk_count, uploaded_at
        FROM documents
        {where}
        ORDER BY uploaded_at DESC
        """,
        tuple(params),
    )
    docs = cur.fetchall()
    cur.close()
    conn.close()
    return docs

def get_document_owner(document_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT uploaded_by FROM documents WHERE document_id = %s", (document_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row["uploaded_by"] if row else None

def delete_document(document_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT filename FROM documents WHERE document_id = %s", (document_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        return None

    cur.execute("DELETE FROM documents WHERE document_id = %s", (document_id,))
    conn.commit()
    cur.close()
    conn.close()
    return row["filename"]

def get_chunks(department_id: Optional[int] = None, service_id: Optional[int] = None):

    conn = get_connection()
    cur = conn.cursor()
    clauses, params = ["d.approval_status = 'approved'"], []
    if department_id:
        clauses.append("c.department_id = %s")
        params.append(department_id)
    if service_id:
        clauses.append("c.service_id = %s")
        params.append(service_id)
    where = f"WHERE {' AND '.join(clauses)}"
    cur.execute(
        f"""
        SELECT c.chunk_id, c.document_id, c.content, c.metadata, c.department_id, c.service_id
        FROM document_chunks c
        JOIN documents d ON d.document_id = c.document_id
        {where}
        ORDER BY c.document_id, c.chunk_index
        """,
        tuple(params),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def search_similar_chunks(embedding, top_k: int = 8, department_id: Optional[int] = None, service_id: Optional[int] = None):

    conn = get_connection()
    cur = conn.cursor()
    vector_literal = "[" + ",".join(str(x) for x in embedding) + "]"

    clauses, params = ["d.approval_status = 'approved'"], []
    if department_id:
        clauses.append("c.department_id = %s")
        params.append(department_id)
    if service_id:
        clauses.append("c.service_id = %s")
        params.append(service_id)
    where = f"WHERE {' AND '.join(clauses)}"

    cur.execute(
        f"""
        SELECT
            c.chunk_id, c.document_id, c.content, c.metadata,
            c.department_id, c.service_id,
            d.title, d.law, d.rule, d.procedure_summary, d.required_documents,
            d.government_fee, d.timeline, d.office, d.contact, d.source_url,
            1 - (c.embedding <=> %s::vector) AS similarity
        FROM document_chunks c
        JOIN documents d ON d.document_id = c.document_id
        {where}
        ORDER BY c.embedding <=> %s::vector
        LIMIT %s
        """,
        tuple([vector_literal] + params + [vector_literal, top_k]),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def _hash_token(token: str) -> str:
    digest = hashlib.sha256(token.encode()).hexdigest()
    return bcrypt.hashpw(digest.encode(), bcrypt.gensalt(10)).decode()

def _verify_token(token: str, token_hash: str) -> bool:
    digest = hashlib.sha256(token.encode()).hexdigest()
    return bcrypt.checkpw(digest.encode(), token_hash.encode())

def store_refresh_token(uid: str, token: str) -> None:
    payload = jwt.get_unverified_claims(token)
    expires = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    hashed = _hash_token(token)

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO refresh_token (uid, token_hash, expires_at) VALUES (%s, %s, %s)",
        (uid, hashed, expires),
    )
    conn.commit()
    cur.close()
    conn.close()

def _find_token_row(uid: str, token: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT token_id, token_hash, revoked, expires_at
        FROM refresh_token
        WHERE uid = %s AND revoked = FALSE
        """,
        (uid,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()

    for row in rows:
        if _verify_token(token, row["token_hash"]):
            return row
    return None

def _revoke_token_row(token_id: str) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE refresh_token SET revoked = TRUE WHERE token_id = %s", (token_id,))
    conn.commit()
    cur.close()
    conn.close()

def rotate_refresh_token(uid: str, old_token: str, details: dict):
    from routes.jwt_handler import create_access_token, create_refresh_token
    from fastapi import HTTPException

    row = _find_token_row(uid, old_token)
    if row is None:
        raise HTTPException(status_code=401, detail="Refresh token not recognised or already revoked")

    _revoke_token_row(row["token_id"])

    new_access = create_access_token(details)
    new_refresh = create_refresh_token(details)
    store_refresh_token(uid, new_refresh)
    return new_access, new_refresh

def revoke_refresh_token(uid: str, token: str) -> None:
    row = _find_token_row(uid, token)
    if row is None:
        return
    _revoke_token_row(row["token_id"])

def revoke_all_refresh_tokens(uid: str) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE refresh_token SET revoked = TRUE WHERE uid = %s AND revoked = FALSE", (uid,))
    conn.commit()
    cur.close()
    conn.close()

def log_audit(uid: Optional[str], action: str, resource: Optional[str] = None, detail: Optional[dict] = None, ip_address: Optional[str] = None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO audit_logs (uid, action, resource, detail, ip_address)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (uid, action, resource, Json(detail or {}), ip_address),
    )
    conn.commit()
    cur.close()
    conn.close()

def get_audit_logs(limit: int = 100, uid: Optional[str] = None):
    conn = get_connection()
    cur = conn.cursor()
    if uid:
        cur.execute(
            "SELECT * FROM audit_logs WHERE uid = %s ORDER BY created_at DESC LIMIT %s",
            (uid, limit),
        )
    else:
        cur.execute("SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def list_users(role: Optional[str] = None, department_id: Optional[int] = None):
    conn = get_connection()
    cur = conn.cursor()
    clauses, params = [], []
    if role:
        clauses.append("role = %s")
        params.append(role)
    if department_id:
        clauses.append("department_id = %s")
        params.append(department_id)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    cur.execute(
        f"SELECT uid, name, email, role, department_id, is_active, created_at FROM users {where} ORDER BY created_at DESC",
        tuple(params),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def set_user_active(uid: str, is_active: bool):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET is_active = %s WHERE uid = %s RETURNING uid, email, is_active",
        (is_active, uid),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return dict(row) if row else None

def get_analytics_overview(department_id: Optional[int] = None):
    conn = get_connection()
    cur = conn.cursor()
    dept_params = (department_id,) if department_id else ()

    if department_id:
        cur.execute("SELECT COUNT(*) AS total FROM documents WHERE department_id = %s", dept_params)
    else:
        cur.execute("SELECT COUNT(*) AS total FROM documents")
    total_documents = cur.fetchone()["total"]

    if department_id:
        cur.execute("SELECT COUNT(*) AS total FROM documents WHERE department_id = %s AND approval_status = 'approved'", dept_params)
    else:
        cur.execute("SELECT COUNT(*) AS total FROM documents WHERE approval_status = 'approved'")
    approved_documents = cur.fetchone()["total"]

    if department_id:
        cur.execute("SELECT COUNT(*) AS total FROM queries WHERE department_id = %s", dept_params)
    else:
        cur.execute("SELECT COUNT(*) AS total FROM queries")
    total_queries = cur.fetchone()["total"]

    if department_id:
        cur.execute(
            """
            SELECT COALESCE(AVG(r.confidence_score), 0) AS avg_confidence,
                   COUNT(*) FILTER (WHERE r.confidence_score IS NOT NULL AND r.confidence_score < 0.35) AS low_confidence_count,
                   COUNT(*) AS total_responses
            FROM responses r
            JOIN queries q ON q.qid = r.qid
            WHERE q.department_id = %s
            """,
            dept_params,
        )
    else:
        cur.execute(
            """
            SELECT COALESCE(AVG(r.confidence_score), 0) AS avg_confidence,
                   COUNT(*) FILTER (WHERE r.confidence_score IS NOT NULL AND r.confidence_score < 0.35) AS low_confidence_count,
                   COUNT(*) AS total_responses
            FROM responses r
            """
        )
    confidence_row = cur.fetchone()

    cur.execute(
        """
        SELECT d.name AS department, COUNT(q.qid) AS query_count
        FROM departments d
        LEFT JOIN queries q ON q.department_id = d.department_id
        GROUP BY d.name
        ORDER BY query_count DESC
        """
    )
    queries_by_department = cur.fetchall()

    cur.execute("SELECT COUNT(*) AS total FROM users")
    total_users = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM sessions")
    total_sessions = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM departments")
    total_departments = cur.fetchone()["total"]

    cur.close()
    conn.close()
    return {
        "total_documents": total_documents,
        "approved_documents": approved_documents,
        "total_queries": total_queries,
        "avg_confidence": round(float(confidence_row["avg_confidence"]), 3),
        "low_confidence_responses": confidence_row["low_confidence_count"],
        "total_responses": confidence_row["total_responses"],
        "queries_by_department": queries_by_department,
        "total_users": total_users,
        "total_sessions": total_sessions,
        "total_departments": total_departments,
    }
