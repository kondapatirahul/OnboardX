from pydantic import BaseModel, Field, field_validator

class OrganizationUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=255)

    @field_validator('name')
    @classmethod
    def clean(cls, value):
        if len(value.strip()) < 2:
            raise ValueError('Enter a valid organization name')
        return value.strip()
