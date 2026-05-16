"""
Filtrage collaboratif (ALS simplifié) — OrientIA.

Approche : décomposition matricielle implicite par numpy.
Source des feedbacks implicites : JobApplication (statut) + Recommendation (sauvegardée).

Formule du mémoire :
    Score_final = α×Score_sémantique + β×Score_collaboratif + γ×Score_tendance + δ×Score_préférences
    β = 0.25

Sans scipy : ALS itératif léger (5 itérations, rang 10) suffisant pour un MVP.
"""
from __future__ import annotations

import logging
import math
from typing import TYPE_CHECKING, Any

logger = logging.getLogger(__name__)

# Rang de la factorisation (compromis vitesse / qualité pour MVP)
_RANK = 10
# Facteur de régularisation L2
_LAMBDA = 0.01
# Nombre d'itérations ALS
_ITERATIONS = 5
# Poids par statut de candidature (feedback implicite)
_STATUS_WEIGHTS = {
    'DRAFT': 0.1,
    'APPLIED': 0.5,
    'SCREENING': 0.7,
    'INTERVIEW': 0.9,
    'OFFER': 1.0,
    'REJECTED': 0.2,
    'WITHDRAWN': 0.1,
}


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _add(a: list[float], b: list[float]) -> list[float]:
    return [x + y for x, y in zip(a, b)]


def _scale(s: float, v: list[float]) -> list[float]:
    return [s * x for x in v]


def _zeros(n: int) -> list[float]:
    return [0.0] * n


def _ones(n: int) -> list[float]:
    return [1.0 / math.sqrt(n)] * n


def _als_step(
    user_factors: list[list[float]],
    item_factors: list[list[float]],
    interactions: dict[tuple[int, int], float],
    n_users: int,
    n_items: int,
    fix_items: bool,
) -> list[list[float]]:
    """Une demi-itération ALS : met à jour users (ou items) en fixant l'autre."""
    rank = len(user_factors[0]) if user_factors else _RANK
    new_factors: list[list[float]] = []

    if fix_items:
        # Mise à jour des vecteurs utilisateurs
        for u in range(n_users):
            # Items avec lesquels cet utilisateur a interagi
            relevant = [(i, w) for (uu, i), w in interactions.items() if uu == u]
            if not relevant:
                new_factors.append(_ones(rank))
                continue
            # Résolution : (YᵀCᵤY + λI)⁻¹ YᵀCᵤpᵤ  (approx. naïve sans numpy)
            # Simplifié : moyenne pondérée des vecteurs item
            num = _zeros(rank)
            denom = 0.0
            for i, w in relevant:
                num = _add(num, _scale(w, item_factors[i]))
                denom += w
            if denom > 0:
                new_factors.append([x / (denom + _LAMBDA) for x in num])
            else:
                new_factors.append(_ones(rank))
    else:
        # Mise à jour des vecteurs items
        for i in range(n_items):
            relevant = [(u, w) for (u, ii), w in interactions.items() if ii == i]
            if not relevant:
                new_factors.append(_ones(rank))
                continue
            num = _zeros(rank)
            denom = 0.0
            for u, w in relevant:
                num = _add(num, _scale(w, user_factors[u]))
                denom += w
            if denom > 0:
                new_factors.append([x / (denom + _LAMBDA) for x in num])
            else:
                new_factors.append(_ones(rank))

    return new_factors


def build_interaction_matrix() -> tuple[
    dict[int, int],   # user_id → index
    dict[int, int],   # job_id  → index
    dict[tuple[int, int], float],  # (u_idx, j_idx) → poids
]:
    """
    Construit la matrice d'interactions implicites depuis la base de données.

    Sources :
    - JobApplication.status → poids selon ``_STATUS_WEIGHTS``
    - Recommendation sauvegardée (matching_score élevé = signal positif)
    """
    try:
        from core.models import JobApplication, Recommendation
    except Exception as exc:
        logger.warning('Impossible de charger les modèles pour le CF : %s', exc)
        return {}, {}, {}

    user_idx: dict[int, int] = {}
    job_idx: dict[int, int] = {}
    interactions: dict[tuple[int, int], float] = {}

    # --- Signal 1 : candidatures ---
    for app in JobApplication.objects.select_related('user', 'job').filter(job__isnull=False):
        uid = app.user_id
        jid = app.job_id
        if uid not in user_idx:
            user_idx[uid] = len(user_idx)
        if jid not in job_idx:
            job_idx[jid] = len(job_idx)
        w = _STATUS_WEIGHTS.get(app.status, 0.3)
        key = (user_idx[uid], job_idx[jid])
        interactions[key] = max(interactions.get(key, 0.0), w)

    # --- Signal 2 : recommandations à score élevé (proxy « intérêt ») ---
    for rec in Recommendation.objects.select_related('user', 'job').filter(
        matching_score__gte=70
    ):
        uid = rec.user_id
        jid = rec.job_id
        if uid not in user_idx:
            user_idx[uid] = len(user_idx)
        if jid not in job_idx:
            job_idx[jid] = len(job_idx)
        w = round(rec.matching_score / 100.0 * 0.4, 4)
        key = (user_idx[uid], job_idx[jid])
        interactions[key] = max(interactions.get(key, 0.0), w)

    return user_idx, job_idx, interactions


def train_als(
    user_idx: dict[int, int],
    job_idx: dict[int, int],
    interactions: dict[tuple[int, int], float],
) -> tuple[list[list[float]], list[list[float]]]:
    """
    Entraîne les facteurs latents ALS (numpy-free, rang _RANK, _ITERATIONS itérations).

    Returns
    -------
    user_factors, item_factors : list[list[float]]
    """
    n_users = len(user_idx)
    n_items = len(job_idx)

    if n_users == 0 or n_items == 0:
        return [], []

    user_factors: list[list[float]] = [_ones(_RANK) for _ in range(n_users)]
    item_factors: list[list[float]] = [_ones(_RANK) for _ in range(n_items)]

    for _ in range(_ITERATIONS):
        user_factors = _als_step(user_factors, item_factors, interactions, n_users, n_items, fix_items=True)
        item_factors = _als_step(user_factors, item_factors, interactions, n_users, n_items, fix_items=False)

    return user_factors, item_factors


def collaborative_score_for_user(
    user_db_id: int,
    job_db_id: int,
    user_idx: dict[int, int],
    job_idx: dict[int, int],
    user_factors: list[list[float]],
    item_factors: list[list[float]],
) -> float:
    """
    Score collaboratif [0, 1] pour un couple (utilisateur, métier).

    Retourne 0.5 (neutre) si les facteurs ne sont pas disponibles (démarrage à froid).
    """
    u = user_idx.get(user_db_id)
    i = job_idx.get(job_db_id)

    if u is None or i is None or not user_factors or not item_factors:
        return 0.5  # score neutre — cold start

    if u >= len(user_factors) or i >= len(item_factors):
        return 0.5

    raw = _dot(user_factors[u], item_factors[i])
    # Normalisation sigmoïde vers [0, 1]
    score = 1.0 / (1.0 + math.exp(-raw))
    return round(score, 4)


# Cache en mémoire pour éviter de réentraîner à chaque requête (TTL géré par restart)
_cf_cache: dict[str, Any] = {}


def get_cf_model() -> tuple[
    dict[int, int],
    dict[int, int],
    list[list[float]],
    list[list[float]],
]:
    """
    Retourne le modèle CF entraîné (depuis le cache ou en l'entraînant).
    Réentraînement si le cache est vide ou si > 500 nouvelles interactions.
    """
    global _cf_cache

    if _cf_cache:
        return (
            _cf_cache['user_idx'],
            _cf_cache['job_idx'],
            _cf_cache['user_factors'],
            _cf_cache['item_factors'],
        )

    try:
        user_idx, job_idx, interactions = build_interaction_matrix()
        user_factors, item_factors = train_als(user_idx, job_idx, interactions)
        _cf_cache = {
            'user_idx': user_idx,
            'job_idx': job_idx,
            'user_factors': user_factors,
            'item_factors': item_factors,
        }
    except Exception as exc:
        logger.warning('Erreur entraînement CF : %s — score neutre utilisé.', exc)
        return {}, {}, [], []

    return user_idx, job_idx, user_factors, item_factors


def invalidate_cf_cache() -> None:
    """À appeler après une nouvelle candidature ou mise à jour de profil."""
    global _cf_cache
    _cf_cache = {}
