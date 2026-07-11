import logging
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import bcrypt
from core.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter()


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    email: str
    password: str


@router.post("/auth/login")
def login(req: LoginRequest):
    """Verify credentials — called by NextAuth's Credentials provider authorize()."""
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, email, hashed_password FROM users WHERE email = %s",
                (req.email.lower().strip(),),
            )
            user = cursor.fetchone()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    if not bcrypt.checkpw(req.password.encode(), user["hashed_password"].encode()):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    logger.info("User logged in: %s", req.email)
    return {"id": user["id"], "email": user["email"]}


@router.post("/auth/register", status_code=201)
def register(req: RegisterRequest):
    """Create a new user account."""
    if len(req.password) < 8:
        raise HTTPException(status_code=422, detail="Password must be at least 8 characters.")

    email = req.email.lower().strip()
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            if cursor.fetchone():
                raise HTTPException(status_code=409, detail="An account with that email already exists.")

            user_id = str(uuid.uuid4())
            hashed = bcrypt.hashpw(req.password.encode(), bcrypt.gensalt()).decode()
            cursor.execute(
                "INSERT INTO users (id, email, hashed_password) VALUES (%s, %s, %s)",
                (user_id, email, hashed),
            )
        conn.commit()

    logger.info("Registered new user: %s (id=%s)", email, user_id)
    return {"id": user_id, "email": email}
