
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.detector import analyze_offer

app = FastAPI(
    title="InternShield AI",
    description="Fake Internship Offer Detector API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class OfferRequest(BaseModel):
    offer_text: str = Field(
        min_length=10,
        max_length=20000
    )


@app.get("/")
def home():
    return {
        "message": "InternShield AI backend is running"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze(request: OfferRequest):
    try:
        return analyze_offer(request.offer_text)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc
