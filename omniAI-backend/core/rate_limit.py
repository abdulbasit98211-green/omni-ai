import jwt
from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from core.config import NEXTAUTH_SECRET

def get_user_or_ip(request: Request) -> str:
    """
    Attempts to extract user_id from the Authorization header.
    Falls back to the client's IP address if not authenticated or invalid token.
    """
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Bearer "):
        token = auth[7:]
        try:
            payload = jwt.decode(token, NEXTAUTH_SECRET, algorithms=["HS256"])
            user_id = payload.get("sub")
            if user_id:
                return f"user:{user_id}"
        except Exception:
            pass
            
    # Fallback to IP
    return f"ip:{get_remote_address(request)}"

limiter = Limiter(key_func=get_user_or_ip)
