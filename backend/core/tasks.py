"""
Tâches Celery — analyse CV en file d’attente (alternative aux threads).

Activez avec ``USE_CELERY=1`` et un broker Redis (voir ``CELERY_BROKER_URL``).
Nécessite le paquet ``celery`` (voir ``requirements.txt``).
"""
from __future__ import annotations

import logging

from django.db import close_old_connections

from core.models import Profile

logger = logging.getLogger(__name__)

try:
    from celery import shared_task
except ImportError:  # Celery optionnel tant que ``pip install celery`` n’est pas fait
    shared_task = None


def _analyze_cv_impl(user_id: int, media_relative_path: str, original_filename: str) -> None:
    """
    Lance l’analyse NLP d’un CV en arrière-plan (worker Celery).

    Parameters
    ----------
    user_id : int
        Identifiant utilisateur Django.
    media_relative_path : str
        Chemin relatif sous ``MEDIA_ROOT``.
    original_filename : str
        Nom d’origine du fichier (extension pour l’extracteur).

    Notes
    -----
    La logique métier est partagée avec :func:`core.services.cv_async.run_cv_analysis`.
    En cas d’erreur, le profil passe en ``FAILED`` (comme le repli thread).
    """
    from core.services.cv_async import run_cv_analysis

    logger.debug('Celery analyze_cv_task user_id=%s fichier=%s', user_id, original_filename)
    close_old_connections()
    try:
        run_cv_analysis(user_id, media_relative_path, original_filename)
    except Exception as exc:
        logger.exception('Analyse CV Celery échouée user_id=%s', user_id)
        Profile.objects.filter(user_id=user_id).update(
            analysis_status=Profile.AnalysisStatus.FAILED,
            analysis_error=str(exc)[:2000],
        )
    finally:
        close_old_connections()


if shared_task is not None:
    analyze_cv_task = shared_task(name='core.analyze_cv_task')(_analyze_cv_impl)
else:
    analyze_cv_task = None
