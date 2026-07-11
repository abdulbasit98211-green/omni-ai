"""
routers/preferences.py — Phase 2 compare-mode winner feedback.

POST /api/preferences  →  stores which model the user preferred for a given prompt.
This data can later be used to improve the Phase-1 auto-router.
"""

import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from core.database import get_db
from core.auth import require_user
from core.rate_limit import limiter

logger = logging.getLogger(__name__)
router = APIRouter()


class PreferencePayload(BaseModel):
    prompt: str          # the user's original message (first ~200 chars is fine)
    winner_model: str    # slug of the model the user preferred
    loser_model: str     # slug of the other model


@router.post("/preferences")
@limiter.limit("30/minute")
def save_preference(
    request: Request,
    payload: PreferencePayload,
    user_id: str = Depends(require_user),
):
    if not payload.winner_model or not payload.loser_model:
        raise HTTPException(status_code=422, detail="winner_model and loser_model are required.")
    if payload.winner_model == payload.loser_model:
        raise HTTPException(status_code=422, detail="winner_model and loser_model must differ.")

    pref_id = str(uuid.uuid4())
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO model_preferences (id, user_id, prompt, winner_model, loser_model)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (pref_id, user_id, payload.prompt[:500], payload.winner_model, payload.loser_model),
            )
        conn.commit()

    logger.info(
        "Preference saved: user=%s winner=%s loser=%s",
        user_id, payload.winner_model, payload.loser_model,
    )
    return {"status": "saved", "id": pref_id}
