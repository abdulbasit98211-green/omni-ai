from fastapi import APIRouter, UploadFile, File, HTTPException
import os
from openai import AsyncOpenAI
from core.config import OPENROUTER_API_KEY

router = APIRouter()

client = None
if OPENROUTER_API_KEY:
    client = AsyncOpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1"
    )

@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    if not client:
        raise HTTPException(status_code=500, detail="Transcription service not configured.")
        
    try:
        # Save temp file
        temp_filename = f"temp_{file.filename}"
        with open(temp_filename, "wb") as buffer:
            buffer.write(await file.read())
            
        # Transcribe using Whisper (OpenRouter supports this or use direct OpenAI)
        # Note: OpenRouter model name for whisper is usually "openai/whisper-1"
        with open(temp_filename, "rb") as audio_file:
            transcript = await client.audio.transcriptions.create(
                model="openai/whisper-1", 
                file=audio_file
            )
            
        # Clean up
        os.remove(temp_filename)
        
        return {"text": transcript.text}
        
    except Exception as e:
        print(f"Transcription error: {str(e)}")
        if os.path.exists(f"temp_{file.filename}"):
            os.remove(f"temp_{file.filename}")
        raise HTTPException(status_code=500, detail=f"Failed to transcribe: {str(e)}")
