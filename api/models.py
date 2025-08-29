# api/models.py
from sqlalchemy import Column, Integer, String, DateTime, Float
from datetime import datetime
from .db import Base

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, default="manual")
    text = Column(String, nullable=False)
    url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    collected_at = Column(DateTime, default=datetime.utcnow)

    # NEW:
    hate_score = Column(Float, nullable=True)   # 0.0 - 1.0
    hate_label = Column(String, nullable=True)  # "HATE" / "RISK" / "SAFE"