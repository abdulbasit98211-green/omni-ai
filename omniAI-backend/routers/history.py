from fastapi import APIRouter, HTTPException
from core.database import get_db
from models.schemas import HistoryItem, SessionDetail, ChatMessage
from typing import List
import uuid

router = APIRouter()

@router.get("/history", response_model=List[HistoryItem])
async def get_history():
    conn = get_db()
    cursor = conn.cursor()
    # Get sessions ordered by update time
    cursor.execute("""
        SELECT s.id, s.title, s.model, s.updated_at, 
               (SELECT content FROM messages WHERE session_id = s.id ORDER BY timestamp DESC LIMIT 1) as preview
        FROM sessions s
        ORDER BY s.updated_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    
    return [
        HistoryItem(
            id=row["id"],
            title=row["title"],
            model=row["model"],
            updated_at=row["updated_at"],
            preview=row["preview"]
        ) for row in rows
    ]

@router.get("/history/{session_id}", response_model=SessionDetail)
async def get_session(session_id: str):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
    session = cursor.fetchone()
    
    if not session:
        conn.close()
        raise HTTPException(status_code=404, detail="Session not found")
        
    cursor.execute("SELECT role, content FROM messages WHERE session_id = ? ORDER BY timestamp ASC", (session_id,))
    messages = cursor.fetchall()
    conn.close()
    
    return SessionDetail(
        id=session["id"],
        title=session["title"],
        model=session["model"],
        messages=[ChatMessage(role=m["role"], content=m["content"]) for m in messages]
    )

@router.post("/history")
async def save_chat(session: SessionDetail):
    conn = get_db()
    cursor = conn.cursor()
    
    # Upsert session
    cursor.execute("""
        INSERT INTO sessions (id, title, model, updated_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(id) DO UPDATE SET
            title = excluded.title,
            model = excluded.model,
            updated_at = excluded.updated_at
    """, (session.id, session.title, session.model))
    
    # For simplicity, we'll clear and re-insert messages for the session
    # In a real app, you'd only insert new ones.
    cursor.execute("DELETE FROM messages WHERE session_id = ?", (session.id,))
    
    for msg in session.messages:
        msg_id = str(uuid.uuid4())
        cursor.execute("""
            INSERT INTO messages (id, session_id, role, content)
            VALUES (?, ?, ?, ?)
        """, (msg_id, session.id, msg.role, msg.content))
        
    conn.commit()
    conn.close()
    return {"status": "saved"}

@router.delete("/history/{session_id}")
async def delete_history(session_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()
    return {"status": "deleted"}

