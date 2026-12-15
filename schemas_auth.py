from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr

from models import UserRole


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nickname: str = Field(min_length=3, max_length=50, pattern=r"^\S+$")
    email: EmailStr = Field(max_length=100)
    password: SecretStr = Field(min_length=6, max_length=128)


class PasswordChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    old_password: SecretStr
    new_password: SecretStr = Field(min_length=6, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nickname: str
    email: EmailStr
    role: UserRole


class UserStats(UserResponse):
    task_count: int


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
