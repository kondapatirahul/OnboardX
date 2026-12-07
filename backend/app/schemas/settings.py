from pydantic import BaseModel, Field, field_validator, model_validator

class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=12, max_length=72)

    @field_validator('new_password')
    @classmethod
    def bcrypt_limit(cls, value):
        if len(value.encode('utf-8')) > 72:
            raise ValueError('Password must fit within 72 UTF-8 bytes')
        return value

    @model_validator(mode='after')
    def different(self):
        if self.current_password == self.new_password:
            raise ValueError('Choose a different password')
        return self
