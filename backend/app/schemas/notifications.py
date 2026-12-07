from uuid import UUID
from typing import Literal
from app.models.models import NotificationType
from pydantic import BaseModel, Field, field_validator

class AnnouncementInput(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    message: str = Field(min_length=1, max_length=5000)
    recipient_ids: list[UUID] = Field(default_factory=list, max_length=500)
    all_members: bool = False

    @field_validator('title', 'message')
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError('Text cannot be blank')
        return value.strip()

class InboxFilter(BaseModel):
    search: str = Field(default='', max_length=120)


    newest_first: bool = True
    days: Literal["7", "30", "90"] | None = None
    category: NotificationType | None = None

class ReadState(BaseModel):
    is_read: bool
