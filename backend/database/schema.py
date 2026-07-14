from psycopg2 import sql
from .db import get_admin_connection, get_maintenance_connection
from config import settings

ROLES = ("citizen", "officer", "department_admin", "mayor", "super_admin")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS departments (
    department_id   SERIAL PRIMARY KEY,
    code            VARCHAR(50) UNIQUE NOT NULL,
    name            VARCHAR(200) NOT NULL,
    description     TEXT,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS services (
    service_id      SERIAL PRIMARY KEY,
    department_id   INTEGER REFERENCES departments(department_id) ON DELETE CASCADE,
    code            VARCHAR(80) NOT NULL,
    name            VARCHAR(200) NOT NULL,
    description     TEXT,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (department_id, code)
);

CREATE TABLE IF NOT EXISTS users (
    uid             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(200) NOT NULL,
    email           VARCHAR(255) UNIQUE NOT NULL,
    password_hash   TEXT NOT NULL,
    role            VARCHAR(30) NOT NULL DEFAULT 'citizen'
                    CHECK (role IN ('citizen', 'officer', 'department_admin', 'mayor', 'super_admin')),
    department_id   INTEGER REFERENCES departments(department_id),
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active       BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS sessions (
    session_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    uid             UUID REFERENCES users(uid) ON DELETE CASCADE,
    metadata        JSONB DEFAULT '{}'::jsonb,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    message_count   INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS queries (
    qid             BIGSERIAL PRIMARY KEY,
    uid             UUID REFERENCES users(uid),
    session_id      UUID REFERENCES sessions(session_id) ON DELETE CASCADE,
    content         TEXT NOT NULL,
    department_id   INTEGER REFERENCES departments(department_id),
    query_time      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    token_count     INTEGER,
    model_name      VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS responses (
    rid                 BIGSERIAL PRIMARY KEY,
    qid                 BIGINT REFERENCES queries(qid) ON DELETE CASCADE,
    uid                 UUID REFERENCES users(uid),
    session_id          UUID REFERENCES sessions(session_id) ON DELETE CASCADE,
    provider            VARCHAR(50),
    tokens_generated    INTEGER,
    cost                NUMERIC(10,6) DEFAULT 0,
    content             TEXT NOT NULL,
    confidence_score    NUMERIC(4,3),
    source_document_ids BIGINT[],
    latency_ms          INTEGER,
    response_code       INTEGER,
    cached_tokens       INTEGER,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS documents (
    document_id         BIGSERIAL PRIMARY KEY,
    uploaded_by          UUID REFERENCES users(uid) ON DELETE SET NULL,
    department_id        INTEGER REFERENCES departments(department_id),
    service_id           INTEGER REFERENCES services(service_id),
    filename              VARCHAR(255) NOT NULL,
    file_type             VARCHAR(50),
    document_type         VARCHAR(100),
    title                 VARCHAR(300),
    law                   VARCHAR(300),
    rule                  VARCHAR(300),
    procedure_summary     TEXT,
    required_documents    TEXT,
    government_fee        VARCHAR(200),
    timeline              VARCHAR(200),
    office                VARCHAR(200),
    contact               VARCHAR(200),
    version               VARCHAR(50) DEFAULT '1.0',
    effective_date        DATE,
    language              VARCHAR(20) DEFAULT 'en',
    approval_status       VARCHAR(30) DEFAULT 'pending'
                          CHECK (approval_status IN ('pending', 'approved', 'rejected', 'archived')),
    keywords              TEXT[],
    source_url            TEXT,
    chunk_count           INTEGER DEFAULT 0,
    uploaded_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS document_chunks (
    chunk_id        BIGSERIAL PRIMARY KEY,
    document_id     BIGINT REFERENCES documents(document_id) ON DELETE CASCADE,
    department_id   INTEGER REFERENCES departments(department_id),
    service_id      INTEGER REFERENCES services(service_id),
    chunk_index     INTEGER NOT NULL,
    content         TEXT NOT NULL,
    metadata        JSONB DEFAULT '{}'::jsonb,
    embedding       vector(1536)
);

CREATE TABLE IF NOT EXISTS refresh_token (
    token_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    uid             UUID REFERENCES users(uid) ON DELETE CASCADE,
    token_hash      TEXT NOT NULL,
    expires_at      TIMESTAMP NOT NULL,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    revoked         BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id          BIGSERIAL PRIMARY KEY,
    uid             UUID REFERENCES users(uid) ON DELETE SET NULL,
    action          VARCHAR(100) NOT NULL,
    resource        VARCHAR(200),
    detail          JSONB DEFAULT '{}'::jsonb,
    ip_address      VARCHAR(64),
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_email                ON users(email);
CREATE INDEX IF NOT EXISTS idx_sessions_uid               ON sessions(uid);
CREATE INDEX IF NOT EXISTS idx_sessions_last_activity      ON sessions(last_activity DESC);
CREATE INDEX IF NOT EXISTS idx_queries_uid                ON queries(uid);
CREATE INDEX IF NOT EXISTS idx_queries_session            ON queries(session_id);
CREATE INDEX IF NOT EXISTS idx_queries_time               ON queries(query_time DESC);
CREATE INDEX IF NOT EXISTS idx_responses_qid              ON responses(qid);
CREATE INDEX IF NOT EXISTS idx_responses_session          ON responses(session_id);
CREATE INDEX IF NOT EXISTS idx_documents_department       ON documents(department_id);
CREATE INDEX IF NOT EXISTS idx_documents_service          ON documents(service_id);
CREATE INDEX IF NOT EXISTS idx_documents_approval_status  ON documents(approval_status);
CREATE INDEX IF NOT EXISTS idx_document_chunks_doc        ON document_chunks(document_id);
CREATE INDEX IF NOT EXISTS idx_document_chunks_department ON document_chunks(department_id);
CREATE INDEX IF NOT EXISTS idx_document_chunks_service    ON document_chunks(service_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_uid             ON audit_logs(uid);
CREATE INDEX IF NOT EXISTS idx_audit_logs_time            ON audit_logs(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_document_chunks_embedding
    ON document_chunks USING hnsw (embedding vector_cosine_ops);

CREATE OR REPLACE VIEW chat_history AS
SELECT q.session_id, q.qid,
       q.content AS query,      r.content AS response,
       q.query_time,            r.created_at AS response_time,
       q.model_name,            r.tokens_generated,
       r.latency_ms,            r.cost,
       r.confidence_score,      r.source_document_ids
FROM queries q LEFT JOIN responses r ON q.qid = r.qid;

CREATE OR REPLACE VIEW sidebar_sessions AS
SELECT s.session_id, s.uid,
       COALESCE(s.metadata->>'title', 'New Chat') AS title,
       s.last_activity, s.message_count,
       COUNT(q.qid) AS total_queries
FROM sessions s LEFT JOIN queries q ON s.session_id = q.session_id
GROUP BY s.session_id, s.uid, s.metadata, s.last_activity, s.message_count;

CREATE OR REPLACE VIEW conversation_context AS
SELECT q.session_id, q.qid, 'user' AS role, q.content, q.query_time AS created_at
FROM queries q
UNION ALL
SELECT r.session_id, r.qid, 'assistant' AS role, r.content, r.created_at
FROM responses r;
"""

SEED_DEPARTMENTS = [
    ("cdo_dao", "District Administration Office", "Citizenship, national ID, passport recommendation, marriage/migration/character certificates."),
    ("nepal_police", "Nepal Police (including Cyber Bureau)", "Cybercrime, online fraud/harassment, FIR, missing persons, theft, emergency complaints."),
    ("municipality", "Municipality / Metropolitan Office", "Birth/death registration, business registration, building permits, property tax, local recommendations."),
    ("public_health", "Public Health Office", "Health certificates, vaccination programs, government health schemes, advisories, hospital referrals."),
]

def create_extensions(cur, conn) -> None:
    for ext in ("pgcrypto", "vector"):
        try:
            cur.execute(f"CREATE EXTENSION IF NOT EXISTS {ext};")
            conn.commit()
        except Exception as exc:
            conn.rollback()
            print(f"[WARN] Extension '{ext}' skipped: {exc}")

def ensure_database_exists() -> None:

    conn = get_maintenance_connection()
    conn.autocommit = True
    cur = conn.cursor()
    try:
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (settings.DB_NAME,))
        if cur.fetchone() is None:
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(settings.DB_NAME)))
            print(f"[LOG] Created database '{settings.DB_NAME}' (did not exist yet)")
    finally:
        cur.close()
        conn.close()

def create_table() -> None:
    ensure_database_exists()

    conn = get_admin_connection()
    cur = conn.cursor()

    create_extensions(cur, conn)

    cur.execute(SCHEMA_SQL)
    conn.commit()

    for code, name, description in SEED_DEPARTMENTS:
        cur.execute(
            """
            INSERT INTO departments (code, name, description)
            VALUES (%s, %s, %s)
            ON CONFLICT (code) DO NOTHING
            """,
            (code, name, description),
        )
    conn.commit()

    db_user = sql.Identifier(settings.DB_USER)
    grants = [
        sql.SQL("GRANT USAGE ON SCHEMA public TO {u}").format(u=db_user),
        sql.SQL("GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {u}").format(u=db_user),
        sql.SQL("GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO {u}").format(u=db_user),
        sql.SQL("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {u}").format(u=db_user),
        sql.SQL("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO {u}").format(u=db_user),
    ]
    for stmt in grants:
        try:
            cur.execute(stmt)
            conn.commit()
        except Exception as exc:
            conn.rollback()
            print(f"[WARN] GRANT skipped: {exc}")

    cur.close()
    conn.close()
    print("[LOG] Schema ready")

if __name__ == "__main__":
    create_table()
