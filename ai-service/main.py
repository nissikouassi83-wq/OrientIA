"""
Microservice IA OrientIA (FastAPI) — embeddings SBERT & coach GPT-4o (phase 2).

Lancer : uvicorn main:app --reload --port 8081
"""
from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="OrientIA AI Service", version="0.1.0")


class EmbedRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Texte à vectoriser (CV, offre, message)")


class EmbedResponse(BaseModel):
    dimensions: int
    vector: list[float]
    model: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "orientia-ai"}


@app.post("/embed/text", response_model=EmbedResponse)
def embed_text(body: EmbedRequest):
    """
    Placeholder : brancher Sentence-BERT (768d) ou appel au worker GPU.

    En intégration, charger le modèle au démarrage pour éviter le cold start.
    """
    # Mock déterministe court pour CI (remplacer par vrai embedding)
    n = 8
    raw = [float((ord(c) + i) % 17) / 17.0 for i, c in enumerate(body.text[:n].ljust(n))]
    norm = sum(x * x for x in raw) ** 0.5 or 1.0
    vec = [x / norm for x in raw]
    return EmbedResponse(dimensions=len(vec), vector=vec, model="mock-deterministic")
