from pydantic import BaseModel, Field, field_validator

class OrganizationUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=255)

    @field_validator('name')
    @classmethod
    def clean(cls, value):
        if len(value.strip()) < 2:
            raise ValueError('Enter a valid organization name')
        return value.strip()

from typing import Literal

class MemberFilter(BaseModel):
    search: str = Field(default='', max_length=120)
    role: Literal['SUPER_ADMIN', 'HR_ADMIN', 'MANAGER', 'EMPLOYEE'] | None = None
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)


    active: bool | None = None
    sort: Literal["name", "email", "created"] = "name"

    search_scope: Literal["all", "name", "email"] = "all"
    direction: Literal["asc", "desc"] = "asc"
