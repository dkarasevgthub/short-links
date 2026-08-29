from datetime import datetime

from pydantic import BaseModel, ConfigDict, HttpUrl


class LinkCreate(BaseModel):
    long_url: HttpUrl


class LinkRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    short_code: str
    long_url: str
    created_at: datetime
    short_url: str
