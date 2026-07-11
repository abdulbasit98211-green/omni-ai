import logging
import tempfile
import os
from fastapi import APIRouter, UploadFile, File, HTTPException, Request, Depends
from openai import AsyncOpenAI
from core.config import OPENAI_API_KEY
from core.auth import require_user
from core.rate_limit import limiter

logger = logging.getLogger(__name__)
router = APIRouter()

_whisper_client: AsyncOpenAI | None = None
if OPENAI_API_KEY:
    _whisper_client = AsyncOpenAI(api_key=OPENAI_API_KEY)
else:
    logger.warning("OPENAI_API_KEY not set — /api/transcribe will return 503.")


@router.post("/transcribe")
@limiter.limit("10/minute")
async def transcribe_audio(request: Request, file: UploadFile = File(...), user_id: str = Depends(require_user)):
    if _whisper_client is None:
        raise HTTPException(
            status_code=503,
            detail="Transcription not configured: OPENAI_API_KEY is missing.",
        )

    suffix = os.path.splitext(file.filename or "audio")[1] or ".webm"
    tmp_path: str | None = None
    try:
        audio_bytes = await file.read()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        with open(tmp_path, "rb") as audio_file:
            transcript = await _whisper_client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
            )

        logger.info("Transcription successful (%d bytes).", len(audio_bytes))
        return {"text": transcript.text}

    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Transcription error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to transcribe audio.")
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
