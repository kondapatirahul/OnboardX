from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, field_validator, model_validator

class EventInput(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(default='', max_length=4000)
    event_type: Literal['general', 'meeting', 'holiday', 'training', 'onboarding'] = 'general'
    start_date: datetime
    end_date: datetime | None = None

    @field_validator('title')
    @classmethod
    def clean_title(cls, value):
        if not value.strip():
            raise ValueError('Title is required')
        return value.strip()

    @field_validator('start_date', 'end_date')
    @classmethod
    def normalize_date(cls, value):
        if value is not None and value.tzinfo is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

    @model_validator(mode='after')
    def validate_range(self):
        if self.end_date and self.end_date < self.start_date:
            raise ValueError('End must not precede start')
        return self

class EventFilter(BaseModel):
    search: str = Field(default='', max_length=120)
    event_type: Literal['general', 'meeting', 'holiday', 'training', 'onboarding'] | None = None


    sort: Literal["earliest", "latest"] = "earliest"

    search_scope: Literal["all", "title", "description"] = "all"
    audience: Literal["all", "organization", "personal"] = "all"
    duration: Literal["all", "timed", "instant"] = "all"
