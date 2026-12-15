import os
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

passwords = PasswordHash.recommended()
SECRET_KEY = os.environ["SECRET_KEY"]
if len(SECRET_KEY) < 32:
    raise RuntimeError("Укажите случайный SECRET_KEY длиной от 32 символов")


def create_token(user):
    payload = {
        "sub": str(user.id),
        "version": user.token_version,
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def decode_token(token):
    return jwt.decode(token, SECRET_KEY, algorithms=["HS256"],
                      options={"require": ["sub", "exp", "version"]})
