"""
Traitement asynchrone des CV : Celery (file d’attente) ou thread daemon selon la config.

Évolution : en production, privilégier Celery + Redis pour la montée en charge.
"""
from __future__ import annotations

import logging
import os
import threading

from django.conf import settings
from django.db import close_old_connections, transaction

from core.models import Profile, Skill
from core.services.nlp_engine import CVParseError, CVParserService
from core.services.nlp_mock import parse_cv_mock

logger = logging.getLogger(__name__)


def run_cv_analysis(user_id: int, media_relative_path: str, original_filename: str) -> None:
    """
    Exécute de façon synchrone l’analyse NLP d’un CV et persiste le résultat.

    Parameters
    ----------
    user_id : int
        Identifiant de l’utilisateur Django.
    media_relative_path : str
        Chemin relatif du fichier sous ``MEDIA_ROOT``.
    original_filename : str
        Nom d’origine du fichier (extension pour le routeur d’extracteurs).

    Notes
    -----
    En cas d’échec du parsing « réel », un repli sur :func:`parse_cv_mock` est appliqué.
    Les erreurs non gérées doivent être capturées par l’appelant (thread ou tâche Celery).
    """
    full_path = os.path.join(settings.MEDIA_ROOT, media_relative_path)
    if not os.path.isfile(full_path):
        raise FileNotFoundError(f'Fichier CV introuvable sur le disque : {full_path}')

    with open(full_path, 'rb') as fh:
        data = fh.read()

    parser = CVParserService()
    try:
        resultat = parser.parse_cv_bytes(original_filename, data)
    except CVParseError as exc:
        logger.warning('Parsing CV échoué (%s) — repli mock.', exc)
        resultat = parse_cv_mock(original_filename, data)
        meta = resultat.setdefault('nlp_metadata', {})
        meta['parse_fallback'] = str(exc)
        meta['parse_fallback_reason'] = 'CVParseError'

    _persister_resultat_profil(user_id, resultat)


def submit_cv_analysis(user_id: int, media_relative_path: str, original_filename: str) -> None:
    """
    Lance l’analyse d’un CV sans bloquer la réponse HTTP (Celery si activé, sinon thread).

    Parameters
    ----------
    user_id : int
        Identifiant de l’utilisateur Django.
    media_relative_path : str
        Chemin relatif du fichier sous ``MEDIA_ROOT`` (ex. ``cvs/2026/04/fichier.pdf``).
    original_filename : str
        Nom d’origine du fichier (extension pour le routeur d’extracteurs).

    Notes
    -----
    Configurez ``USE_CELERY=1`` et un broker (``CELERY_BROKER_URL``) pour utiliser Celery.
    """

    use_celery = getattr(settings, 'USE_CELERY', False)
    if use_celery:
        try:
            from core.tasks import analyze_cv_task

            if analyze_cv_task is not None:
                analyze_cv_task.delay(user_id, media_relative_path, original_filename)
                return
            logger.warning('Celery non installé (``pip install celery``) — repli thread.')
        except Exception as exc:
            logger.warning('Envoi Celery impossible — repli thread (%s).', exc)

    def _worker() -> None:
        close_old_connections()
        try:
            run_cv_analysis(user_id, media_relative_path, original_filename)
        except Exception as exc:
            logger.exception('Analyse CV interrompue pour user_id=%s', user_id)
            Profile.objects.filter(user_id=user_id).update(
                analysis_status=Profile.AnalysisStatus.FAILED,
                analysis_error=str(exc)[:2000],
            )
        finally:
            close_old_connections()

    threading.Thread(
        target=_worker,
        daemon=True,
        name=f'orientia-cv-{user_id}',
    ).start()


def _persister_resultat_profil(user_id: int, resultat: dict) -> None:
    """
    Écrit les compétences et le profil après analyse (transaction atomique).

    Parameters
    ----------
    user_id : int
    resultat : dict
        Structure renvoyée par :meth:`CVParserService.parse_cv_bytes` ou le mock.
    """
    with transaction.atomic():
        profil = Profile.objects.select_for_update().get(user_id=user_id)
        profil.biography = resultat['biography']
        profil.preparation_score = resultat['preparation_score']
        profil.profile_embedding = resultat['profile_embedding']
        profil.nlp_metadata = resultat.get('nlp_metadata') or {}
        profil.analysis_status = Profile.AnalysisStatus.COMPLETED
        profil.analysis_error = ''
        profil.save()

        Skill.objects.filter(profile=profil).delete()
        for sk in resultat.get('skills') or []:
            Skill.objects.create(
                profile=profil,
                name=sk['name'],
                embedding=sk['embedding'],
            )
