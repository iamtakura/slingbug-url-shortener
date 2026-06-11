from datetime import datetime

from pydantic import BaseModel, HttpUrl


class URLCreate(BaseModel):
    original_url: HttpUrl


class URLShortenResponse(BaseModel):
    short_url: str
    short_code: str


class URLStatsResponse(BaseModel):
    original_url: str
    short_code: str
    clicks: int
    created_at: datetime

    model_config = {"from_attributes": True}


class URLListItem(BaseModel):
    id: int
    original_url: str
    short_code: str
    clicks: int
    created_at: datetime

    model_config = {"from_attributes": True}
