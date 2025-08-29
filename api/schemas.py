# api/schemas.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class PostCreate(BaseModel):
    text: str
    url: Optional[str] = None
    source: Optional[str] = "manual"

class PostRead(BaseModel):
    id: int
    text: str
    url: Optional[str] = None
    source: str
    created_at: datetime
    collected_at: datetime
    hate_score: Optional[float] = None     # NEW
    hate_label: Optional[str] = None       # NEW

    class Config:
        from_attributes = True