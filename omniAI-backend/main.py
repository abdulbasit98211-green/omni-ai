import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import chat, history, models, upload, voice, authrouter, preferences
from core.database import init_db, close_db
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from core.rate_limit import limiter
from core.config import ALLOWED_ORIGINS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up OmniAI backend — initialising database …")
    init_db()
    logger.info("Database ready.")
    yield
    logger.info("Shutting down OmniAI backend.")
    close_db()

app = FastAPI(title="OmniAI Backend", version="1.0.0", lifespan=lifespan)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public — auth routes must be reachable without a token (NextAuth calls them server-side)
app.include_router(authrouter.router, prefix="/api")  # /api/auth/login, /api/auth/register

# Protected — all other routes require a valid JWT
app.include_router(chat.router,    prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(models.router,  prefix="/api")
app.include_router(upload.router,  prefix="/api")
app.include_router(voice.router,       prefix="/api")
app.include_router(preferences.router, prefix="/api")


@app.get("/")
async def root():
    return {"status": "OmniAI backend running"}
