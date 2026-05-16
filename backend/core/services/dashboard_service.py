"""
Agrégation des indicateurs pour le tableau de bord utilisateur.
"""
from __future__ import annotations

import logging
from collections import Counter
from typing import Any

from core.models import CoachMessage, Job, Profile, Recommendation, Skill

logger = logging.getLogger(__name__)
from core.services.recommendation_engine import compute_recommendations_for_profile


def build_dashboard_payload(user) -> dict[str, Any]:
    """
    Construit la charge utile ``/api/dashboard/stats/``.

    Parameters
    ----------
    user
        Instance ``User`` Django authentifié.

    Returns
    -------
    dict
        ``employability_score``, ``top_sectors``, ``top_market_skills``, métadonnées de profil.
    """
    total_jobs = Job.objects.count()
    secteurs_offres = (
        Job.objects.exclude(sector='').values_list('sector', flat=True).distinct().count()
    )
    coach_count = CoachMessage.objects.filter(user=user).count()

    try:
        profil: Profile = user.profile
    except Profile.DoesNotExist:
        return {
            'employability_score': None,
            'preparation_score': None,
            'top_sectors': [],
            'top_market_skills': [],
            'analysis_status': None,
            'has_cv_embedding': False,
            'has_cv_file': False,
            'detail': 'Profil absent.',
            'total_jobs_in_database': total_jobs,
            'unique_sectors_in_jobs': secteurs_offres,
            'recommendations_count': 0,
            'profile_skills_count': 0,
            'coach_messages_count': coach_count,
            'top_recommendation': None,
            'avg_recommendation_score': None,
            'profile_updated_at': None,
        }

    prep = profil.preparation_score
    recs = list(
        Recommendation.objects.filter(user=user)
        .select_related('job')
        .order_by('-matching_score')[:10]
    )

    if recs and prep is not None:
        top3_avg = sum(r.matching_score for r in recs[:3]) / min(3, len(recs))
        employability = round(0.55 * float(prep) + 0.45 * float(top3_avg), 1)
    elif prep is not None:
        employability = float(prep)
    else:
        employability = None

    secteurs_vus: list[dict[str, Any]] = []
    deja: set[str] = set()
    for r in recs:
        sec = (r.job.sector or '').strip()
        if sec and sec not in deja:
            deja.add(sec)
            secteurs_vus.append(
                {
                    'sector': sec,
                    'best_matching_score': r.matching_score,
                    'job_title': r.job.title,
                }
            )
        if len(secteurs_vus) >= 3:
            break

    if len(secteurs_vus) < 3 and profil.profile_embedding is not None:
        try:
            lignes = compute_recommendations_for_profile(profil, top_k=10)
            for ligne in lignes:
                job = ligne['job']
                sec = (job.sector or '').strip()
                if sec and sec not in deja:
                    deja.add(sec)
                    secteurs_vus.append(
                        {
                            'sector': sec,
                            'best_matching_score': ligne['matching_score'],
                            'job_title': job.title,
                        }
                    )
                if len(secteurs_vus) >= 3:
                    break
        except Exception as exc:
            logger.debug('Dashboard — secteurs via similarité : %s', exc)

    compteur = Counter()
    for job in Job.objects.only('required_skills').iterator():
        for lib in job.required_skills or []:
            compteur[lib] += 1

    top5_marche = [
        {'skill': libelle, 'demand_count': count} for libelle, count in compteur.most_common(5)
    ]

    reco_total = Recommendation.objects.filter(user=user).count()
    skills_cv = Skill.objects.filter(profile=profil).count()

    top_reco_payload = None
    if recs:
        r0 = recs[0]
        top_reco_payload = {
            'job_title': r0.job.title,
            'sector': (r0.job.sector or '').strip() or None,
            'company': r0.job.company,
            'matching_score': round(float(r0.matching_score), 1),
        }

    avg_reco = None
    if recs:
        avg_reco = round(sum(float(r.matching_score) for r in recs) / len(recs), 1)

    has_cv_file = bool(getattr(profil.cv, 'name', None))

    return {
        'employability_score': employability,
        'preparation_score': prep,
        'top_sectors': secteurs_vus,
        'top_market_skills': top5_marche,
        'analysis_status': profil.analysis_status,
        'has_cv_embedding': profil.profile_embedding is not None,
        'has_cv_file': has_cv_file,
        'total_jobs_in_database': total_jobs,
        'unique_sectors_in_jobs': secteurs_offres,
        'recommendations_count': reco_total,
        'profile_skills_count': skills_cv,
        'coach_messages_count': coach_count,
        'top_recommendation': top_reco_payload,
        'avg_recommendation_score': avg_reco,
        'profile_updated_at': profil.updated_at.isoformat() if profil.updated_at else None,
    }
