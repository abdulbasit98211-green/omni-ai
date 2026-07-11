import logging
import uuid
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from core.database import get_db
from core.auth import require_user
from models.schemas import HistoryItem, SessionDetail, ChatMessage
from typing import List
from agents.memory import summarize_if_needed

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/history", response_model=List[HistoryItem])
def get_history(user_id: str = Depends(require_user)):
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT s.id, s.title, s.model, s.updated_at,
                       (SELECT content FROM messages WHERE session_id = s.id ORDER BY timestamp DESC LIMIT 1) as preview
                FROM sessions s
                WHERE s.user_id = %s
                ORDER BY s.updated_at DESC
            """, (user_id,))
            rows = cursor.fetchall()

    return [
        HistoryItem(
            id=row["id"],
            title=row["title"],
            model=row["model"],
            updated_at=row["updated_at"],
            preview=row["preview"],
        )
        for row in rows
    ]


@router.get("/history/{session_id}", response_model=SessionDetail)
def get_session(session_id: str, user_id: str = Depends(require_user)):
    with get_db() as conn:
        with conn.cursor() as cursor:
            # Ownership check — prevents user B from reading user A's sessions
            cursor.execute("SELECT * FROM sessions WHERE id = %s AND user_id = %s", (session_id, user_id))
            session = cursor.fetchone()

            if not session:
                raise HTTPException(status_code=404, detail="Session not found")

            cursor.execute(
                "SELECT role, content FROM messages WHERE session_id = %s ORDER BY timestamp ASC",
                (session_id,),
            )
            messages = cursor.fetchall()

    return SessionDetail(
        id=session["id"],
        title=session["title"],
        model=session["model"],
        messages=[ChatMessage(role=m["role"], content=m["content"]) for m in messages],
    )


@router.post("/history")
def save_chat(session: SessionDetail, background_tasks: BackgroundTasks, user_id: str = Depends(require_user)):
    with get_db() as conn:
        with conn.cursor() as cursor:
            # Upsert session — only updates when user_id matches (or it is a new insert)
            cursor.execute("""
                INSERT INTO sessions (id, title, model, user_id, updated_at)
                VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    model = excluded.model,
                    updated_at = excluded.updated_at
                WHERE sessions.user_id = excluded.user_id
            """, (session.id, session.title, session.model, user_id))

            # Ownership guard — verify the session is ours before touching messages.
            # The upsert above is a no-op when user_id doesn't match, so we must
            # check explicitly to prevent wiping another user's messages.
            cursor.execute(
                "SELECT user_id FROM sessions WHERE id = %s", (session.id,)
            )
            row = cursor.fetchone()
            if row is None:
                # Insert somehow failed — treat as forbidden
                raise HTTPException(status_code=403, detail="Cannot save session.")
            if row["user_id"] != user_id:
                raise HTTPException(
                    status_code=403,
                    detail="You do not have permission to modify this session.",
                )

            # Clear and re-insert messages for the session
            cursor.execute("DELETE FROM messages WHERE session_id = %s", (session.id,))

            for msg in session.messages:
                msg_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO messages (id, session_id, role, content)
                    VALUES (%s, %s, %s, %s)
                """, (msg_id, session.id, msg.role, msg.content))

        conn.commit()
    logger.info("Saved session %s (%d messages) for user %s.", session.id, len(session.messages), user_id)

    # Phase 4: fire memory summarizer in background
    from agents.memory import summarize_if_needed
    # We must convert Pydantic ChatMessage objects to dicts for summarize_if_needed
    msg_dicts = [{"role": m.role, "content": m.content} for m in session.messages]
    background_tasks.add_task(summarize_if_needed, session.id, user_id, msg_dicts)

    return {"status": "saved"}



@router.delete("/history/{session_id}")
def delete_history(session_id: str, user_id: str = Depends(require_user)):
    with get_db() as conn:
        with conn.cursor() as cursor:
            # Ownership check before delete
            cursor.execute("SELECT id FROM sessions WHERE id = %s AND user_id = %s", (session_id, user_id))
            if not cursor.fetchone():
                raise HTTPException(status_code=404, detail="Session not found")

            # Belt-and-suspenders: delete messages first even though FK CASCADE handles it.
            cursor.execute("DELETE FROM messages WHERE session_id = %s", (session_id,))
            cursor.execute("DELETE FROM sessions WHERE id = %s AND user_id = %s", (session_id, user_id))
        conn.commit()
    logger.info("Deleted session %s for user %s.", session_id, user_id)
    return {"status": "deleted"}
