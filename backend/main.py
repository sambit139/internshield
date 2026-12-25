
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.detector import analyze_offer, model, MODEL_STATUS


app = FastAPI(
    title="InternShield AI",
    description="Fake Internship Offer Detector API",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://internshield-snowy.vercel.app"
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


# ============================================================
# Request schema
# ============================================================

class OfferRequest(BaseModel):
    offer_text: str = Field(
        min_length=10,
        max_length=20000,
        description="Internship offer or job posting text"
    )


# ============================================================
# Response schema
# ============================================================

class OfferAnalysisResponse(BaseModel):

    risk_category: Literal[
        "high_risk",
        "suspicious",
        "needs_verification"
    ]

    model_status: str

    ml_prediction: int | None
    model_confidence_percent: float | None
    ml_fraud_probability_percent: float | None
    ml_threshold_percent: float | None
    ml_flagged: bool

    indicators: list[str]
    explanation: str
    next_steps: list[str]
    disclaimer: str


# ============================================================
# API endpoints
# ============================================================

@app.get("/")
def home():
    return {
        "message": "InternShield AI backend is running"
    }


@app.get("/health")
def health():

    if model is None:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "model_status": MODEL_STATUS
            }
        )

    return {
        "status": "ok",
        "model_status": "loaded"
    }


@app.post(
    "/analyze",
    response_model=OfferAnalysisResponse
)
def analyze(request: OfferRequest):

    try:
        return analyze_offer(request.offer_text)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc
