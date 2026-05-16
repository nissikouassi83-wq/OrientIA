"""
Filtrage des métiers prometteurs (opérateur de recherche).
"""
from __future__ import annotations

from typing import Any

from core.services.trending_careers_data import FILTER_OPTIONS, TRENDING_CAREERS, UPDATED_MONTH
from core.services.lstm_trends import enrich_trending_careers_with_lstm


def _parse_remote(param: str | None) -> bool | None:
    if param is None or param == '':
        return None
    return param.lower() in ('1', 'true', 'yes', 'oui')


def filter_trending_careers(
    country: str | None = None,
    education_level: str | None = None,
    remote: str | None = None,
    q: str | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """
    Applique les filtres sur la liste locale.

    Parameters
    ----------
    country : str | None
        Code pays (CI, FR, SN) ou ALL / vide pour tous.
    education_level : str | None
        Bac, Bac+2, Bac+3, Bac+5 ou vide.
    remote : str | None
        Query string « true » / « false » pour télétravail.
    q : str | None
        Recherche texte sur le titre et le secteur.
    """
    rows = list(TRENDING_CAREERS)
    want_remote = _parse_remote(remote)

    if country and country.upper() not in ('', 'ALL'):
        rows = [r for r in rows if r['country'].upper() == country.upper()]

    if education_level:
        el = education_level.strip()
        rows = [r for r in rows if r['education_level'] == el]

    if want_remote is not None:
        rows = [r for r in rows if r['remote'] is want_remote]

    if q and q.strip():
        needle = q.strip().lower()
        rows = [
            r
            for r in rows
            if needle in r['title'].lower()
            or needle in (r.get('sector') or '').lower()
            or any(needle in s.lower() for s in r.get('key_skills') or [])
        ]

    applied = {
        'country': country or None,
        'education_level': education_level or None,
        'remote': remote if remote not in (None, '') else None,
        'q': q or None,
    }
    return rows, applied


def build_trending_response(
    country: str | None = None,
    education_level: str | None = None,
    remote: str | None = None,
    q: str | None = None,
) -> dict[str, Any]:
    """Charge utile JSON pour GET /api/careers/trending/ — enrichi avec scores LSTM."""
    results, applied = filter_trending_careers(
        country=country,
        education_level=education_level,
        remote=remote,
        q=q,
    )

    # Enrichissement LSTM : prédictions tendances à 6, 12, 24 mois
    results = enrich_trending_careers_with_lstm(results)

    # Tri par score tendance composite décroissant
    results.sort(key=lambda c: c.get('lstm_trend', {}).get('composite', 0), reverse=True)

    return {
        'updated_month': UPDATED_MONTH,
        'filter_options': FILTER_OPTIONS,
        'filters_applied': applied,
        'count': len(results),
        'results': results,
        'source_note': (
            'Données de veille mensuelle enrichies par modèle LSTM (prédictions 6/12/24 mois). '
            'Sources : ONEF CI, AGEPE, Grey Search Africa 2024-2025.'
        ),
    }
