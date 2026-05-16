"""
Réponses du coach IA (mock) — à remplacer par un appel LLM (OpenAI, Mistral, etc.).
Contexte : entretiens et orientation en Côte d’Ivoire, secteurs variés.
"""
from __future__ import annotations


def generer_reponse_coach(message_utilisateur: str, extraits_historique: list[str] | None = None) -> str:
    """
    Génère une réponse textuelle en fonction du message et d’un court historique.

    Parameters
    ----------
    message_utilisateur : str
        Dernier message de l’utilisateur.
    extraits_historique : list[str] | None
        Quelques derniers contenus (user + assistant) pour garder un minimum de cohérence.
    """
    m = message_utilisateur.lower().strip()
    hist = ' '.join((extraits_historique or [])[-4:]).lower()

    # Entretien / présentation
    if any(k in m for k in ('entretien', 'interview', 'recrut', 'embauch', 'présent', 'pitch')):
        return (
            'Pour un entretien en Côte d’Ivoire, structurez votre réponse en trois temps : '
            'parcours et formation, une réalisation concrète (chiffres ou résultat), et ce que '
            'vous cherchez dans le poste. Exemple : « J’ai contribué à optimiser le stock chez '
            'un partenaire logistique, ce qui a réduit les ruptures de 15 % ». '
            'Anticipez aussi une question sur votre connaissance du secteur (agro, finance, BTP…). '
            'Voulez-vous qu’on fasse un jeu de rôle : je suis le recruteur et vous vous présentez ?'
        )

    if 'stress' in m or 'peur' in m or 'angoiss' in m:
        return (
            'Le stress avant un entretien est normal. Respirez 4 secondes, retenez 4, expirez 6 — '
            'répétez trois fois. Ensuite, listez trois arguments que vous voulez absolument faire '
            'passer. En salle d’attente, relisez votre fiche entreprise plutôt que votre CV au '
            'complet. Souhaitez-vous qu’on travaille une question qui vous bloque en particulier ?'
        )

    # Secteurs nationaux
    if any(k in m or k in hist for k in ('agro', 'cacao', 'anacarde', 'transformation', 'agrobusiness')):
        return (
            'Dans l’agrobusiness ivoirien, les recruteurs valorisent souvent la qualité (normes, '
            'traçabilité), la supply chain locale et la capacité à travailler avec des coopératives. '
            'Mettez en avant une expérience terrain ou un projet lié à la transformation ou à '
            'l’export. Souhaitez-vous un exemple de réponse à « Pourquoi notre filière ? » ?'
        )

    if any(k in m or k in hist for k in ('logistique', 'supply', 'port', 'transport', 'stock')):
        return (
            'En logistique, démontrez votre rigueur sur les indicateurs (délais, taux de service, '
            'coûts), votre sens de la coordination avec les transitaires et la douane, et votre '
            'aisance avec les outils (WMS, tableurs, ERP). Je peux vous poser une question type '
            '« Comment géreriez-vous un retard critique sur un conteneur ? » pour vous entraîner.'
        )

    if any(k in m or k in hist for k in ('marketing', 'commercial', 'communication', 'digital')):
        return (
            'Côté marketing / communication, préparez 1–2 campagnes ou actions dont vous êtes fier '
            '(même associative) : objectif, cible, canal, résultat mesurable. En entretien, '
            'montrez que vous comprenez le contexte local (mobile money, réseaux sociaux, '
            'partenariats). Voulez-vous reformuler ensemble votre « plus-value » en une phrase ?'
        )

    if any(k in m or k in hist for k in ('gestion', 'finance', 'compta', 'contrôle', 'audit')):
        return (
            'Pour la finance ou le contrôle de gestion, soyez prêt à parler tableaux de bord, '
            'budgets, écarts et conformité. Une réponse solide cite un indicateur que vous avez '
            'suivi et une décision aidée par vos chiffres. Souhaitez-vous simuler une question '
            'sur l’analyse d’écarts ou sur la trésorerie ?'
        )

    if 'salaire' in m or 'rémunération' in m or 'prétention' in m:
        return (
            'Pour le salaire en Côte d’Ivoire, renseignez-vous sur les grilles du secteur et '
            'exprimez une fourchette réaliste après le premier échange, en liant votre demande '
            'à votre expérience et aux responsabilités du poste. En entretien, vous pouvez dire : '
            '« Je suis ouvert à la discussion en fonction du package complet et des objectifs ». '
            'Voulez-vous préparer une formulation précise pour votre profil ?'
        )

    if any(k in m for k in ('merci', 'ok', 'super', 'parfait')):
        return (
            'Avec plaisir ! Quand vous voulez, envoyez une question d’entretien que vous redoutez '
            'ou le type de poste visé (métier + secteur), et je vous propose une réponse cadrée.'
        )

    return (
        'Je suis votre coach OrientIA : posez-moi une question sur un entretien, une lettre de '
        'motivation, ou un secteur (agro-industrie, logistique, finance, BTP, marketing, RH…). '
        'Par exemple : « Comment me présenter en 2 minutes pour un poste de chargé des opérations ? » '
        'ou « Quelles questions poser au recruteur à la fin ? »'
    )
