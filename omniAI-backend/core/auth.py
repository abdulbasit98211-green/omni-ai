import logging
import jwt
from fastapi import Header, HTTPException
from core.config import NEXTAUTH_SECRET

logger = logging.getLogger(__name__)


def require_user(authorization: str = Header(...)) -> str:
    """FastAPI dependency — verifies Bearer JWT signed by NextAuth, returns user_id (sub claim).

    Usage:
        @router.get("/history")
        async def get_history(user_id: str = Depends(require_user)):
            ...
    """
    if not NEXTAUTH_SECRET:
        raise HTTPException(status_code=500, detail="Auth not configured on server (NEXTAUTH_SECRET missing).")

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authorization header must start with 'Bearer '.")

    token = authorization[7:]

    try:
        payload = jwt.decode(token, NEXTAUTH_SECRET, algorithms=["HS256"])
        user_id: str | None = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token: missing sub claim.")
        return user_id
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired — please sign in again.")
    except jwt.InvalidTokenError as exc:
        logger.warning("Token validation failed: %s", exc)
        raise HTTPException(status_code=401, detail="Invalid token.")
