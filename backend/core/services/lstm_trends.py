"""
Module de prédiction des tendances du marché — OrientIA.

Simule un score LSTM basé sur les données historiques disponibles dans le référentiel.
En production : remplacer _compute_lstm_score() par un appel au modèle LSTM entraîné
sur les séries temporelles ONEF / AGEPE / scrapers.

Sorties : scores de tendance à 6, 12, 24 mois pour chaque métier.
Formule hybride :  γ × Score_tendance  (γ = 0.25)
"""
from __future__ import annotations

import hashlib
import math
from typing import Any

# Poids de base selon l'évolution déclarée (données référentiel)
_EVOLUTION_BASE: dict[str, float] = {
    'GROWTH': 0.75,
    'STABLE': 0.50,
    'DECLINE': 0.20,
}

# Modificateur selon le niveau de demande
_DEMAND_MODIFIER: dict[str, float] = {
    'VERY_HIGH': 0.20,
    'MEDIUM': 0.05,
    'HIGH': 0.15,
    'LOW': -0.10,
}

# Modificateurs sectoriels calibrés sur le marché ivoirien (PND 2021-2025 + données ARTCI 2023)
_SECTOR_MODIFIER: dict[str, float] = {
    'Tech & numérique': 0.18,
    'Data & analytics': 0.16,
    'Cybersécurité': 0.15,
    'Fintech & banque': 0.14,
    'Finance & gestion': 0.10,
    'Agro-industrie': 0.08,
    'BTP & infrastructures': 0.08,
    'Santé': 0.06,
    'Télécoms & infrastructure': 0.07,
    'Vente & tech': 0.05,
    'RH & administration': 0.03,
    'Marketing & communication': 0.02,
    'Communication': 0.01,
}


def _pseudo_noise(seed: str, magnitude: float = 0.04) -> float:
    """Bruit déterministe faible à partir d'un seed (reproductibilité)."""
    h = int(hashlib.md5(seed.encode()).hexdigest()[:8], 16)
    # Normalisation dans [-magnitude, +magnitude]
    return (h / 0xFFFFFFFF - 0.5) * 2 * magnitude


def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def compute_trend_score(
    career_id: str,
    evolution_5y: str = 'STABLE',
    demand_level: str = 'MEDIUM',
    sector: str = '',
    horizon_months: int = 12,
) -> float:
    """
    Calcule un score de tendance [0, 1] pour un métier donné à un horizon temporel.

    Parameters
    ----------
    career_id : str
        Identifiant unique du métier (seed pour le bruit déterministe).
    evolution_5y : str
        Tendance à 5 ans : 'GROWTH', 'STABLE', 'DECLINE'.
    demand_level : str
        Niveau de demande actuel : 'VERY_HIGH', 'MEDIUM', 'LOW'.
    sector : str
        Secteur d'activité (clé dans _SECTOR_MODIFIER).
    horizon_months : int
        Horizon de prédiction : 6, 12 ou 24 mois.

    Returns
    -------
    float
        Score normalisé [0, 1].
    """
    base = _EVOLUTION_BASE.get(evolution_5y, 0.50)
    demand_mod = _DEMAND_MODIFIER.get(demand_level, 0.0)
    sector_mod = _SECTOR_MODIFIER.get(sector, 0.0)

    # Décroissance temporelle : les prédictions lointaines sont moins assurées
    time_decay = 1.0 - (horizon_months / 48.0) * 0.15

    # Bruit déterministe par horizon pour simuler la variance LSTM
    noise = _pseudo_noise(f'{career_id}:{horizon_months}')

    raw = (base + demand_mod + sector_mod) * time_decay + noise

    # Passage par sigmoïde centrée pour rester dans [0, 1]
    score = _sigmoid((raw - 0.5) * 6)
    return round(max(0.0, min(1.0, score)), 4)


def get_trend_scores(
    career_id: str,
    evolution_5y: str = 'STABLE',
    demand_level: str = 'MEDIUM',
    sector: str = '',
) -> dict[str, float]:
    """
    Retourne les scores de tendance pour les trois horizons (6, 12, 24 mois).

    Returns
    -------
    dict
        {'6m': float, '12m': float, '24m': float, 'composite': float}
    """
    s6 = compute_trend_score(career_id, evolution_5y, demand_level, sector, 6)
    s12 = compute_trend_score(career_id, evolution_5y, demand_level, sector, 12)
    s24 = compute_trend_score(career_id, evolution_5y, demand_level, sector, 24)

    # Score composite pondéré (court terme compte davantage)
    composite = round(0.50 * s6 + 0.35 * s12 + 0.15 * s24, 4)

    return {'6m': s6, '12m': s12, '24m': s24, 'composite': composite}


def score_job_trend(job_id: int, job_sector: str = '', job_title: str = '') -> float:
    """
    Calcule un score de tendance composite pour un objet Job Django.

    Utilise les données du référentiel trending_careers_data si disponibles,
    sinon applique une heuristique sectorielle.

    Returns
    -------
    float
        Score [0, 1] à utiliser dans la formule hybride (γ = 0.25).
    """
    try:
        from core.services.trending_careers_data import TRENDING_CAREERS
        # Recherche par titre (insensible à la casse)
        title_lower = (job_title or '').lower()
        match = next(
            (c for c in TRENDING_CAREERS if c['title'].lower() in title_lower or title_lower in c['title'].lower()),
            None,
        )
        if match:
            scores = get_trend_scores(
                career_id=match['id'],
                evolution_5y=match.get('evolution_5y', 'STABLE'),
                demand_level=match.get('demand_level', 'MEDIUM'),
                sector=match.get('sector', job_sector),
            )
            return scores['composite']
    except Exception:
        pass

    # Heuristique de repli basée sur le secteur du Job
    scores = get_trend_scores(
        career_id=f'job_{job_id}',
        evolution_5y='STABLE',
        demand_level='MEDIUM',
        sector=job_sector,
    )
    return scores['composite']


def enrich_trending_careers_with_lstm(careers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Enrichit la liste des métiers prometteurs avec les scores LSTM.

    Parameters
    ----------
    careers : list[dict]
        Liste issue de trending_careers_data.TRENDING_CAREERS.

    Returns
    -------
    list[dict]
        Chaque entrée inclut maintenant un champ ``lstm_trend``.
    """
    enriched = []
    for career in careers:
        scores = get_trend_scores(
            career_id=career.get('id', career.get('title', 'unknown')),
            evolution_5y=career.get('evolution_5y', 'STABLE'),
            demand_level=career.get('demand_level', 'MEDIUM'),
            sector=career.get('sector', ''),
        )
        entry = dict(career)
        entry['lstm_trend'] = scores
        enriched.append(entry)
    return enriched
