"""
Coach IA — appel LLM réel (Anthropic Claude) avec repli sur le mock.

Configuration :
    ANTHROPIC_API_KEY=sk-ant-...   dans backend/.env ou variables d'environnement
    LLM_MODEL=claude-haiku-4-5-20251001   (optionnel, défaut : claude-haiku-4-5-20251001)
    USE_LLM=true                   (optionnel, activé automatiquement si clé présente)

Repli automatique vers coach_mock si :
    - ANTHROPIC_API_KEY absent ou vide
    - La bibliothèque ``anthropic`` n'est pas installée
    - Une erreur réseau survient
"""
from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """Tu es OrientIA Coach, un conseiller en orientation professionnelle expert \
du marché du travail ivoirien et d'Afrique francophone.

Ton rôle :
- Aider les jeunes diplômés à préparer leurs entretiens d'embauche
- Conseiller sur les secteurs porteurs en Côte d'Ivoire (Tech, Fintech, BTP, Agro-industrie, Santé)
- Analyser les candidatures et proposer des améliorations concrètes
- Répondre en français, avec des exemples contextualisés au marché ivoirien
- Citer des salaires en FCFA quand pertinent, en référence au Guide Grey Search Africa 2024-2025
- Être encourageant, concis et actionnable

Secteurs clés à connaître : Numérique/Tech (+35% recrutements/an), Fintech (Wave, Orange Money, \
MTN MoMo), BTP (PND 2021-2025), Agro-industrie (cacao, anacarde), Banque/Finance (hub UEMOA).

Garde tes réponses concises (3-5 phrases max sauf si l'utilisateur demande plus de détails)."""


def _get_anthropic_client():
    """Retourne un client Anthropic ou None si indisponible."""
    api_key = os.environ.get('ANTHROPIC_API_KEY', '').strip()
    if not api_key:
        return None
    try:
        import anthropic
        return anthropic.Anthropic(api_key=api_key)
    except ImportError:
        logger.warning("Package 'anthropic' non installé — utilisation du mock coach.")
        return None
    except Exception as exc:
        logger.warning('Erreur initialisation Anthropic : %s', exc)
        return None


def generer_reponse_llm(
    message_utilisateur: str,
    extraits_historique: list[str] | None = None,
) -> str:
    """
    Génère une réponse du coach via l'API Anthropic (Claude).

    Parameters
    ----------
    message_utilisateur : str
        Dernier message de l'utilisateur.
    extraits_historique : list[str] | None
        Derniers messages du fil (alternance user/assistant).

    Returns
    -------
    str
        Réponse textuelle du coach.
    """
    client = _get_anthropic_client()
    if client is None:
        # Repli sur le mock
        from core.services.coach_mock import generer_reponse_coach
        return generer_reponse_coach(message_utilisateur, extraits_historique)

    model = os.environ.get('LLM_MODEL', 'claude-haiku-4-5-20251001')

    # Construction des messages avec l'historique
    messages: list[dict] = []
    hist = list(extraits_historique or [])

    # Reconstruction des messages alternés depuis l'historique textuel
    for idx, contenu in enumerate(hist[-6:]):  # max 3 échanges précédents
        role = 'user' if idx % 2 == 0 else 'assistant'
        if contenu.strip():
            messages.append({'role': role, 'content': contenu.strip()})

    messages.append({'role': 'user', 'content': message_utilisateur})

    try:
        response = client.messages.create(
            model=model,
            max_tokens=512,
            system=_SYSTEM_PROMPT,
            messages=messages,
        )
        return response.content[0].text
    except Exception as exc:
        logger.warning('Erreur appel LLM (%s) — repli sur mock.', exc)
        from core.services.coach_mock import generer_reponse_coach
        return generer_reponse_coach(message_utilisateur, extraits_historique)


# Alias public — utilisé dans views.py
generer_reponse_coach = generer_reponse_llm
