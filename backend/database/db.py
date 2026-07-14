from __future__ import annotations

import sys
import time

import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool

from config import settings

_REQUIRED = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
_missing = [k for k in _REQUIRED if not getattr(settings, k, None)]
if _missing:
    print(
        f"\n[FATAL] Missing required DB settings: {', '.join(_missing)}\n"
        f"Set them in your .env file.\n",
        file=sys.stderr,
    )
    sys.exit(1)

_pool: ThreadedConnectionPool | None = None

def _create_pool(retries: int = 5, delay_seconds: float = 2.0) -> ThreadedConnectionPool:
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            return ThreadedConnectionPool(
                minconn=settings.DB_POOL_MIN,
                maxconn=settings.DB_POOL_MAX,
                host=settings.DB_HOST,
                port=settings.DB_PORT,
                dbname=settings.DB_NAME,
                user=settings.DB_USER,
                password=settings.DB_PASSWORD,
                cursor_factory=RealDictCursor,
            )
        except psycopg2.OperationalError as exc:
            last_error = exc
            print(f"[WARN] DB pool init attempt {attempt}/{retries} failed: {exc}", file=sys.stderr)
            if attempt < retries:
                time.sleep(delay_seconds)
    raise RuntimeError(f"Could not establish the database connection pool after {retries} attempts") from last_error

def _get_pool() -> ThreadedConnectionPool:
    global _pool
    if _pool is None:
        _pool = _create_pool()
    return _pool

class PooledConnection:

    def __init__(self, conn):
        self._conn = conn

    def cursor(self, *a, **kw):
        return self._conn.cursor(*a, **kw)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        _get_pool().putconn(self._conn)

    def __getattr__(self, item):
        return getattr(self._conn, item)

def get_connection() -> PooledConnection:
    return PooledConnection(_get_pool().getconn())

def get_admin_connection():

    return psycopg2.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        dbname=settings.DB_NAME,
        user=settings.DB_ADMIN_USER,
        password=settings.DB_ADMIN_PASSWORD,
        cursor_factory=RealDictCursor,
    )

def get_maintenance_connection():

    return psycopg2.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        dbname="postgres",
        user=settings.DB_ADMIN_USER,
        password=settings.DB_ADMIN_PASSWORD,
        cursor_factory=RealDictCursor,
    )

def close_pool() -> None:
    if _pool is not None:
        _pool.closeall()
