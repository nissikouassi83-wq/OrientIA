"""
Similarité cosinus entre embeddings — aligné Sentence-BERT / pgvector.

En production : les vecteurs viennent de ``sentence_transformers`` (ex. all-mpnet-base-v2 → 768 dims)
ou d’un microservice FastAPI. Ici : exemple **numpy** pur pour tests et documentation.
"""
from __future__ import annotations

import math
from typing import Sequence


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    """
    Similarité cosinus entre deux vecteurs denses de même dimension.

    Retourne une valeur dans [-1, 1] (vecteurs non normalisés) ou typiquement [0, 1]
    si les embeddings SBERT sont L2-normalisés.

    Parameters
    ----------
    a, b
        Embeddings de même longueur (ex. 384 ou 768).

    Raises
    ------
    ValueError
        Dimensions différentes ou vecteurs nuls (division par zéro).
    """
    if len(a) != len(b):
        raise ValueError(f'Dimensions incompatibles : {len(a)} vs {len(b)}')
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        raise ValueError('Vecteur nul : similarité indéfinie.')
    return dot / (na * nb)


def cosine_similarity_to_score_100(sim: float) -> float:
    """
    Mappe une similarité cosinus (souvent [-1, 1] ou [0, 1]) vers un score 0–100 pour l’UI.

    Hypothèse courante avec SBERT normalisé : sim ∈ [0, 1] → score = sim * 100.
    """
    # Clamp prudent si le modèle renvoie légèrement hors plage
    s = max(-1.0, min(1.0, sim))
    if s < 0:
        return max(0.0, (s + 1) * 50.0)
    return round(s * 100.0, 2)


# --- Exemple d’usage avec sentence-transformers (optionnel, hors requirements par défaut) ---
_EXAMPLE_SENTENCE_TRANSFORMERS = '''
# pip install sentence-transformers
# from sentence_transformers import SentenceModel
# model = SentenceModel("all-mpnet-base-v2")  # 768 dims
# emb_cv = model.encode("Ingénieur agro, 2 ans expérience supply chain")
# emb_offre = model.encode("Responsable logistique, Abidjan, SAP")
# score = cosine_similarity(emb_cv.tolist(), emb_offre.tolist())
'''
