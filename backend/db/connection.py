"""Database connection settings and the shared connection pool."""

import atexit
import os
import threading
import time
from pathlib import Path

import psycopg2
import psycopg2.extensions
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor
from psycopg2.pool import PoolError, ThreadedConnectionPool

# Load environment variables from backend/.env (this runs before any setting is read)
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


def get_database_url():
    """Retrieve the PostgreSQL connection string from the environment."""
    return os.getenv("DATABASE_URL")


# ---------------------------------------------------------------------------
# Connection pool
#
# Opening a TLS connection to Neon costs one to several seconds, and a single
# API request can touch the database 2-3 times. Connections are therefore
# kept open in a thread-safe pool and reused. Callers keep the same pattern:
#     conn = get_db_connection() ... conn.close()
# where close() hands the connection back to the pool instead of dropping it.
# ---------------------------------------------------------------------------
POOL_MIN_CONN = int(os.getenv("DB_POOL_MIN", "1"))
POOL_MAX_CONN = int(os.getenv("DB_POOL_MAX", "10"))
POOL_WAIT_SECONDS = 15  # how long a request waits for a free connection
IDLE_PING_SECONDS = 30  # re-check connections idle longer than this

_pool = None
_pool_lock = threading.Lock()
_pool_slots = threading.BoundedSemaphore(POOL_MAX_CONN)
_last_used = {}  # id(raw connection) -> time.monotonic() when last returned


def _connect_kwargs():
    return {
        "cursor_factory": RealDictCursor,
        "connect_timeout": 10,
        # TCP keepalives so idle pooled connections are not silently dropped
        "keepalives": 1,
        "keepalives_idle": 30,
        "keepalives_interval": 10,
        "keepalives_count": 3,
    }


def _get_pool():
    """Create the pool on first use (so importing this module never hits the network)."""
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                db_url = get_database_url()
                if not db_url or "username:password" in db_url:
                    raise ValueError("DATABASE_URL is not configured properly in backend/.env.")
                _pool = ThreadedConnectionPool(POOL_MIN_CONN, POOL_MAX_CONN, db_url, **_connect_kwargs())
    return _pool


def _is_alive(raw_conn) -> bool:
    """Cheap liveness check for a connection that has been idle for a while."""
    if raw_conn.closed:
        return False
    try:
        with raw_conn.cursor() as cur:
            cur.execute("SELECT 1;")
        raw_conn.rollback()
        return True
    except (psycopg2.OperationalError, psycopg2.InterfaceError):
        return False


class PooledConnection:
    """
    Wraps a pooled psycopg2 connection. Behaves like the connection itself
    (cursor, commit, rollback, ...), but close() returns it to the pool.
    """

    def __init__(self, pool, raw_conn, autocommit=False):
        self._pool = pool
        self._conn = raw_conn
        self._released = False
        if autocommit:
            # Single-statement reads: skip the BEGIN/ROLLBACK round trips
            raw_conn.autocommit = True

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def close(self):
        if self._released:
            return
        self._released = True
        raw = self._conn
        try:
            broken = bool(raw.closed)
            if not broken:
                try:
                    # Never hand an open or failed transaction to the next request
                    if raw.get_transaction_status() != psycopg2.extensions.TRANSACTION_STATUS_IDLE:
                        raw.rollback()
                    if raw.autocommit:
                        raw.autocommit = False  # pooled connections default to transactions
                    _last_used[id(raw)] = time.monotonic()
                except Exception:
                    # Any doubt about the connection's state: throw it away
                    broken = True
            if broken:
                _last_used.pop(id(raw), None)
            self._pool.putconn(raw, close=broken)
        finally:
            # Always free the slot, or the pool would slowly run dry
            _pool_slots.release()

    def __del__(self):
        # Safety net: a connection dropped without close() still goes back
        try:
            self.close()
        except Exception:
            pass


def get_db_connection(retries: int = 2, delay: float = 0.5, autocommit: bool = False):
    """
    Borrow a PostgreSQL connection (dictionary cursors) from the shared pool.
    Retries transient Neon disconnects. Call close() when done to return it.

    autocommit=True is for functions that run a single read-only statement:
    each statement then costs one network round trip instead of three
    (BEGIN, statement, ROLLBACK). Anything needing atomicity or row locks
    must keep the default transactional mode.
    """
    pool = _get_pool()
    if not _pool_slots.acquire(timeout=POOL_WAIT_SECONDS):
        raise psycopg2.OperationalError("Database is busy: no free connection in the pool.")

    last_err = None
    try:
        for attempt in range(retries + 1):
            try:
                raw = pool.getconn()
                last = _last_used.get(id(raw))
                idle_for = time.monotonic() - last if last is not None else 0
                if raw.closed or (idle_for > IDLE_PING_SECONDS and not _is_alive(raw)):
                    # Stale (e.g. Neon suspended the compute): discard and retry
                    _last_used.pop(id(raw), None)
                    pool.putconn(raw, close=True)
                    raise psycopg2.OperationalError("Stale pooled connection discarded.")
                return PooledConnection(pool, raw, autocommit=autocommit)
            except (psycopg2.OperationalError, psycopg2.DatabaseError, PoolError) as err:
                last_err = err
                if attempt < retries:
                    time.sleep(delay * (attempt + 1))
        raise last_err
    except BaseException:
        _pool_slots.release()
        raise


def close_pool():
    """Close every pooled connection (called on interpreter exit)."""
    global _pool
    with _pool_lock:
        if _pool is not None:
            _pool.closeall()
            _pool = None
            _last_used.clear()


atexit.register(close_pool)
