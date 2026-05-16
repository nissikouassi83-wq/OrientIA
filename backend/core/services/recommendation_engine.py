"""
Moteur de recommandation hybride OrientIA — formule à 4 couches (mémoire §6.2) :

    Score_final = α×Score_sémantique + β×Score_collaboratif + γ×Score_tendance + δ×Score_préférences
    α=0.40  β=0.25  γ=0.25  δ=0.10

Couches :
    - Matching sémantique  : similarité cosinus pgvector / fallback Python
    - Filtrage collaboratif: ALS implicite (JobApplication + Recommendations)
    - Tendance LSTM        : prédiction à 12 mois sur données marché ivoirien
    - Préférences          : adéquation secteur / télétravail déclarés
"""
from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

from django.conf import settings

from core.models import Job

if getattr(settings, 'USE_PGVECTOR', False):
    from pgvector.django import CosineDistance

if TYPE_CHECKING:
    from core.models import Profile

# Pondérations de la formule hybride (calibrées empiriquement, §6.2 du mémoire)
_ALPHA = 0.40  # Score sémantique
_BETA = 0.25   # Score collaboratif
_GAMMA = 0.25  # Score tendance LSTM
_DELTA = 0.10  # Score préférences


def _normaliser_libelle_competence(nom: str) -> str:
    """Normalise un libellé pour comparaison ensemble (insensible à la casse / espaces)."""
    return ' '.join((nom or '').lower().split())


def skill_gap_analysis(
    job: Job,
    competences_profil_normalisees: set[str],
) -> dict[str, Any]:
    """
    Identifie les compétences requises par le métier mais absentes du profil utilisateur.

    Parameters
    ----------
    job : Job
        Fiche métier avec ``required_skills`` (liste de chaînes).
    competences_profil_normalisees : set[str]
        Compétences utilisateur déjà normalisées via :func:`_normaliser_libelle_competence`.

    Returns
    -------
    dict
        ``missing_skills`` (liste affichable) et ``formation_suggestions`` (pistes pédagogiques).
    """
    requises = job.required_skills or []
    manquantes: list[str] = []
    for libelle in requises:
        if _normaliser_libelle_competence(libelle) not in competences_profil_normalisees:
            manquantes.append(libelle)

    suggestions = [
        {
            'skill': libelle,
            'message': (
                f'Formation ou certification recommandée sur « {libelle} » '
                f'(e-learning, institut, ou tutorat métier) pour renforcer votre adéquation '
                f'au poste « {job.title} ».'
            ),
        }
        for libelle in manquantes
    ]
    return {
        'missing_skills': manquantes,
        'formation_suggestions': suggestions,
    }


def _score_preferences(job: Job, onboarding: Any | None) -> float:
    """
    Score d'adéquation préférences déclarées [0, 1] (δ = 0.10).

    Compare le secteur du job avec les préférences d'onboarding de l'utilisateur.
    """
    if onboarding is None:
        return 0.5  # neutre si pas d'onboarding

    identity = onboarding.identity or {}
    preferred_sectors = identity.get('preferred_sectors', [])
    preferred_remote = identity.get('remote_preference')

    score = 0.5
    if preferred_sectors and job.sector:
        sector_lower = job.sector.lower()
        if any(s.lower() in sector_lower or sector_lower in s.lower() for s in preferred_sectors):
            score += 0.3

    # Légère pénalité/bonus selon préférence télétravail (si info disponible dans description)
    if preferred_remote is True and 'remote' in (job.description or '').lower():
        score += 0.2
    elif preferred_remote is False and 'présentiel' in (job.description or '').lower():
        score += 0.2

    return round(min(1.0, score), 4)


def compute_recommendations_for_profile(
    user_profile: Profile,
    top_k: int | None = None,
) -> list[dict[str, Any]]:
    """
    Retourne les métiers classés par score hybride à 4 couches (§6.2 du mémoire).

    Formule : Score_final = α×S_sémantique + β×S_collaboratif + γ×S_tendance + δ×S_préférences
              avec α=0.40, β=0.25, γ=0.25, δ=0.10

    Parameters
    ----------
    user_profile : Profile
        Profil avec ``profile_embedding`` renseigné.
    top_k : int | None
        Nombre maximum de résultats. Défaut : ``settings.RECOMMENDATION_TOP_K``.

    Returns
    -------
    list[dict]
        Chaque élément contient ``job``, ``matching_score``, ``distance``,
        ``skill_gap``, ``score_breakdown``.
    """
    if user_profile.profile_embedding is None:
        return []

    k = top_k if top_k is not None else int(settings.RECOMMENDATION_TOP_K)

    competences_user = {
        _normaliser_libelle_competence(s.name) for s in user_profile.skills.all()
    }
    user_embedding = list(user_profile.profile_embedding or [])

    # Onboarding pour le score préférences
    try:
        onboarding = getattr(user_profile.user, 'onboarding', None)
    except Exception:
        onboarding = None

    # --- Couche 1 : Score sémantique (pgvector ou fallback Python) ---
    if getattr(settings, 'USE_PGVECTOR', False):
        queryset = (
            Job.objects.annotate(distance=CosineDistance('embedding', user_embedding))
            .order_by('distance')[:k * 3]  # pool plus large pour le reranking hybride
        )
        semantic_rows = [(row, float(row.distance)) for row in queryset]
    else:
        semantic_rows = []
        for row in Job.objects.all()[:500]:
            dist = _cosine_distance_python(user_embedding, list(row.embedding or []))
            semantic_rows.append((row, dist))
        semantic_rows.sort(key=lambda x: x[1])
        semantic_rows = semantic_rows[:k * 3]

    # --- Couches 2, 3, 4 : CF, tendance, préférences ---
    try:
        from core.services.collaborative_filtering import collaborative_score_for_user, get_cf_model
        user_idx, job_idx, user_factors, item_factors = get_cf_model()
        cf_available = True
    except Exception:
        cf_available = False

    try:
        from core.services.lstm_trends import score_job_trend
        lstm_available = True
    except Exception:
        lstm_available = False

    resultats: list[dict[str, Any]] = []
    for row, dist in semantic_rows:
        # Score sémantique [0, 1]
        s_semantique = max(0.0, min(1.0, 1.0 - dist))

        # Score collaboratif [0, 1]
        if cf_available:
            s_collaboratif = collaborative_score_for_user(
                user_profile.user_id, row.id, user_idx, job_idx, user_factors, item_factors
            )
        else:
            s_collaboratif = 0.5

        # Score tendance [0, 1]
        if lstm_available:
            s_tendance = score_job_trend(row.id, job_sector=row.sector or '', job_title=row.title)
        else:
            s_tendance = 0.5

        # Score préférences [0, 1]
        s_preferences = _score_preferences(row, onboarding)

        # Formule hybride pondérée
        score_final = (
            _ALPHA * s_semantique
            + _BETA * s_collaboratif
            + _GAMMA * s_tendance
            + _DELTA * s_preferences
        )

        matching_score = round(score_final * 100.0, 2)
        ecarts = skill_gap_analysis(row, competences_user)

        resultats.append({
            'job': row,
            'matching_score': matching_score,
            'distance': dist,
            'skill_gap': ecarts,
            'score_breakdown': {
                'semantique': round(s_semantique * 100, 1),
                'collaboratif': round(s_collaboratif * 100, 1),
                'tendance': round(s_tendance * 100, 1),
                'preferences': round(s_preferences * 100, 1),
            },
        })

    # Tri par score hybride décroissant
    resultats.sort(key=lambda x: x['matching_score'], reverse=True)
    return resultats[:k]


def _cosine_distance_python(a: list[float], b: list[float]) -> float:
    """Distance cosinus (0 meilleur, 2 pire) en mode fallback JSON."""
    if not a or not b:
        return 1.0
    n = min(len(a), len(b))
    a2 = a[:n]
    b2 = b[:n]
    dot = sum(float(x) * float(y) for x, y in zip(a2, b2))
    na = math.sqrt(sum(float(x) * float(x) for x in a2))
    nb = math.sqrt(sum(float(y) * float(y) for y in b2))
    if na == 0.0 or nb == 0.0:
        return 1.0
    cos_sim = dot / (na * nb)
    cos_sim = max(-1.0, min(1.0, cos_sim))
    return 1.0 - cos_sim
