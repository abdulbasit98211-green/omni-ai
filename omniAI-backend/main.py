from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import chat, history, models, upload, voice

app = FastAPI(title="OmniAI Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router,    prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(models.router,  prefix="/api")
app.include_router(upload.router,  prefix="/api")
app.include_router(voice.router,   prefix="/api")


@app.get("/")
async def root():
    return {"status": "OmniAI backend running"}
