from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class FormRecordCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    sensitive_data: str = Field(min_length=1, max_length=500)


class FormRecordResponse(BaseModel):
    id: int
    user_id: int
    name: str
    email: str
    sensitive_data: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
