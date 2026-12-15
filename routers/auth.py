from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from dependencies import CurrentUser, DB
from auth_utils import create_token, passwords
from models import User
from schemas_auth import PasswordChange, Token, UserCreate, UserResponse

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(data: UserCreate, db: DB):
    hashed = await run_in_threadpool(passwords.hash, data.password.get_secret_value())
    user = User(nickname=data.nickname, email=data.email.lower(), hashed_password=hashed)
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(400, "Адрес или никнейм уже занят")
    return user


@router.post("/login", response_model=Token)
async def login(db: DB, form: OAuth2PasswordRequestForm = Depends()):
    user = await db.scalar(select(User).where(User.email == form.username.lower()))
    if not user or not await run_in_threadpool(
        passwords.verify, form.password, user.hashed_password
    ):
        raise HTTPException(401, "Неверный email или пароль",
                            headers={"WWW-Authenticate": "Bearer"})
    return Token(access_token=create_token(user))


@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser):
    return user


@router.patch("/change-password")
async def change_password(data: PasswordChange, user: CurrentUser, db: DB):
    await db.refresh(user, with_for_update=True)
    old = data.old_password.get_secret_value()
    new = data.new_password.get_secret_value()
    if not await run_in_threadpool(passwords.verify, old, user.hashed_password):
        raise HTTPException(400, "Неверный текущий пароль")
    if old == new:
        raise HTTPException(400, "Новый пароль совпадает со старым")
    user.hashed_password = await run_in_threadpool(passwords.hash, new)
    user.token_version += 1
    await db.commit()
    return {"message": "Пароль изменён. Войдите заново."}
