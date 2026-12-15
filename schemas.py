from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

Title = Annotated[str, Field(min_length=3, max_length=100)]
Description = Annotated[str, Field(max_length=500)]


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class TaskBase(InputModel):
    title: Title
    description: Description | None = None
    is_important: bool
    deadline_at: date | None = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(InputModel):
    title: Title | None = None
    description: Description | None = None
    is_important: bool | None = None
    deadline_at: date | None = None
    completed: bool | None = None

    @model_validator(mode="after")
    def check_fields(self):
        for name in self.model_fields_set - {"description", "deadline_at"}:
            if getattr(self, name) is None:
                raise ValueError(f"{name} не может быть null")
        return self


class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    quadrant: str
    completed: bool
    created_at: datetime
    completed_at: datetime | None = None
    is_urgent: bool
    days_until_deadline: int | None
    status_message: str
