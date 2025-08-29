# api/main.py
from fastapi import FastAPI, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session

from .db import Base, engine, SessionLocal
from .models import Post
from .schemas import PostCreate, PostRead
from fastapi.middleware.cors import CORSMiddleware

# ---- NEW: HF imports
from transformers import pipeline

app = FastAPI(title="Content Safety API", version="0.2.0")

# --- DB setup ---
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health():
    return {"status": "ok"}

# --- lazy-load toxicity pipeline (unitary/toxic-bert is a common choice) ---
tox_pipe = None
def get_tox_pipe():
    global tox_pipe
    if tox_pipe is None:
        tox_pipe = pipeline(
            "text-classification",
            model="unitary/toxic-bert",          # downloaded on first use
            top_k=None,                          # return all labels; we’ll pick "toxic"
            truncation=True
        )
    return tox_pipe

# --- Create a post ---
@app.post("/posts", response_model=PostRead)
def create_post(payload: PostCreate, db: Session = Depends(get_db)):
    post = Post(text=payload.text, url=payload.url, source=payload.source)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

# --- Get latest posts ---
@app.get("/feed", response_model=List[PostRead])
def feed(limit: int = 50, db: Session = Depends(get_db)):
    rows = (
        db.query(Post)
        .order_by(Post.collected_at.desc())
        .limit(limit)
        .all()
    )
    return rows

# --- NEW: classify one post for toxicity ---
@app.post("/classify/{post_id}", response_model=PostRead)
def classify_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    pipe = get_tox_pipe()
    result = pipe(post.text, truncation=True)

    # result can be a list of dicts; find "toxic" probability if present
    # different models output different label names; for unitary/toxic-bert, label is "toxic"
    toxic_score = None
    if isinstance(result, list):
        # some pipelines return list[dict]; some list[list[dict]]; handle both
        flat = result if (result and isinstance(result[0], dict)) else (result[0] if result else [])
        for item in flat:
            lbl = item.get("label", "").lower()
            if "toxic" in lbl:
                toxic_score = float(item.get("score", 0.0))
                break

    # fallback: if not found, try first label
    if toxic_score is None:
        first = result[0] if isinstance(result, list) and result else {}
        toxic_score = float(first.get("score", 0.0))

    post.hate_score = round(toxic_score, 4)
    post.hate_label = "HATE" if toxic_score >= 0.85 else ("RISK" if toxic_score >= 0.6 else "SAFE")

    db.add(post)
    db.commit()
    db.refresh(post)
    return post
# allow the Vite dev server (React) to call your API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],   # Vite dev URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)