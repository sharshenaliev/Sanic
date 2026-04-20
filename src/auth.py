from functools import wraps
from pyexpat.errors import messages

import jwt
from sanic import json
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from src.schemas import ErrorResponse
from src.service import get_user
from src.models import Status


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password):
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def check_token(request):
    if not request.token:
        return False

    try:
        payload = jwt.decode(
            request.token, request.app.config.SECRET, algorithms=["HS256"]
        )
        request.ctx.user_id = payload.get("id")
    except jwt.exceptions.InvalidTokenError:
        return False
    else:
        return True

def protected(wrapped):
    def decorator(f):
        @wraps(f)
        async def decorated_function(request, *args, **kwargs):
            is_authenticated = check_token(request)

            if is_authenticated:
                response = await f(request, *args, **kwargs)
                return response
            else:
                return json(ErrorResponse(message="You are unauthorized.").model_dump(), 401)

        return decorated_function

    return decorator(wrapped)


def check_password(request, user, plain_password: str):
    if verify_password(plain_password, user.password):
        token_payload = {
            "type": "access",
            "id": user.id,
            "iat": datetime.now(tz=timezone.utc),
            "exp": datetime.now(tz=timezone.utc) + timedelta(days=request.app.config.TOKEN_EXPIRATION),
        }
        return jwt.encode(token_payload, request.app.config.SECRET)
    return None


def protected_admin(wrapped):
    def decorator(f):
        @wraps(f)
        async def decorated_function(request, *args, **kwargs):
            is_authenticated = check_token(request)

            if is_authenticated:
                user = await get_user(request.ctx.session, id=request.ctx.user_id)
                if user:
                    if user.status == Status.ADMIN:
                        response = await f(request, *args, **kwargs)
                        return response

            return json(ErrorResponse(message="You are unauthorized.").model_dump(), 401)

        return decorated_function

    return decorator(wrapped)
