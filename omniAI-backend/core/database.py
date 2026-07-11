import os
import logging
from contextlib import contextmanager
import psycopg
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from core.config import DATABASE_URL

logger = logging.getLogger(__name__)

# Initialize a global connection pool
# min_size=1, max_size=10 is typical for a small app.
try:
    pool = ConnectionPool(
        conninfo=DATABASE_URL,
        min_size=1,
        max_size=10,
        timeout=3,
        kwargs={"row_factory": dict_row}
    )
except Exception as e:
    logger.error("Failed to initialize database pool: %s", e)
    pool = None


@contextmanager
def get_db():
    """
    Acquire a connection from the pool, yield it, and return it to the pool automatically.
    """
    if pool is None:
        raise RuntimeError("Database connection pool is not initialized. Please check DATABASE_URL.")
    
    with pool.connection() as conn:
        yield conn


def init_db():
    """Create / migrate tables on startup. Safe to call multiple times."""
    if pool is None:
        logger.error("Cannot init_db because connection pool is not initialized.")
        return

    try:
        with get_db() as conn:
            with conn.cursor() as cursor:
                # Users table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    email TEXT UNIQUE NOT NULL,
                    hashed_password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """)

                # Sessions table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    model TEXT NOT NULL,
                    user_id TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
                )
                """)

                # Messages table
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions (id) ON DELETE CASCADE
                )
                """)

                # Make sure user_id column exists (Postgres makes it easy to attempt an ALTER TABLE and catch the DuplicateColumn error)
                try:
                    # using an implicit savepoint/transaction handling for safe failure
                    with conn.transaction():
                        cursor.execute("ALTER TABLE sessions ADD COLUMN user_id TEXT")
                        logger.info("Migrated sessions table: added user_id column.")
                except psycopg.errors.DuplicateColumn:
                    pass  # Column already exists

            conn.commit()
            logger.info("Database initialized successfully at Postgres instance.")
    except Exception as e:
        logger.exception("Database initialization failed: %s", e)

def close_db():
    if pool:
        pool.close()
