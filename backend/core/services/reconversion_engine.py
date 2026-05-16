"""
Moteur de reconversion intelligent — correspondances filières / compétences (règles + scoring léger).

Évolution : base +200 diplômes, embeddings, matching avancé.
"""
from __future__ import annotations

import re
from typing import Any


def _tokens(text: str) -> set[str]:
    t = text.lower()
    t = re.sub(r'[^a-zàâäéèêëïîôùûçœæ\s]', ' ', t)
    return {w for w in t.split() if len(w) > 2}


# Règles : mots-clés filière → pistes de reconversion avec score de base et compétences manquantes types
_RULES: list[dict[str, Any]] = [
    {
        'keywords': {
            'sociologie',
            'socio',
            'science',
            'humaines',
            'lettres',
            'rédaction',
            'redaction',
        },
        'suggestions': [
            {
                'target_field': 'Communication & contenus',
                'compatibility_base': 72,
                'missing_skills': ['Outils CMS (WordPress)', 'Stratégie éditoriale'],
                'formation_examples': [
                    {'title': 'Certification communication digitale (3 mois)', 'url': '#'},
                    {'title': 'Atelier rédaction web & SEO', 'url': '#'},
                ],
                'sample_jobs': ['Chargé de communication', 'Rédacteur web', 'Chargé de projet associatif'],
            },
            {
                'target_field': 'Ressources humaines (junior)',
                'compatibility_base': 64,
                'missing_skills': ['SIRH (bases)', 'Droit du travail (notions)'],
                'formation_examples': [
                    {'title': 'MOOC RH recrutement & administration', 'url': '#'},
                ],
                'sample_jobs': ['Assistant RH', 'Gestionnaire de formation junior'],
            },
            {
                'target_field': 'Gestion de projet associatif / solidaire',
                'compatibility_base': 78,
                'missing_skills': ['Gestion budgétaire projet', 'Reporting financeurs'],
                'formation_examples': [
                    {'title': 'Formation courte gestion de projet agile', 'url': '#'},
                ],
                'sample_jobs': ['Coordinateur de projet', 'Chargé de levée de fonds junior'],
            },
        ],
    },
    {
        'keywords': {'informatique', 'développeur', 'developpeur', 'code', 'tech', 'numérique'},
        'suggestions': [
            {
                'target_field': 'Développement web full-stack',
                'compatibility_base': 80,
                'missing_skills': ['Framework front (React)', 'API REST sécurisées'],
                'formation_examples': [{'title': 'Bootcamp web 4–6 mois', 'url': '#'}],
                'sample_jobs': ['Développeur junior', 'Intégrateur web'],
            },
            {
                'target_field': 'Data & analytics',
                'compatibility_base': 68,
                'missing_skills': ['SQL avancé', 'Power BI ou équivalent'],
                'formation_examples': [{'title': 'Parcours analyste data (Cours en ligne)', 'url': '#'}],
                'sample_jobs': ['Data analyst junior', 'BI developer junior'],
            },
        ],
    },
    {
        'keywords': {'économie', 'economie', 'gestion', 'commerce', 'finance'},
        'suggestions': [
            {
                'target_field': 'Contrôle de gestion',
                'compatibility_base': 70,
                'missing_skills': ['Tableaux de bord', 'Connexion ERP'],
                'formation_examples': [{'title': 'Certificat contrôle de gestion', 'url': '#'}],
                'sample_jobs': ['Contrôleur de gestion junior', 'FP&A analyst'],
            },
            {
                'target_field': 'Audit & conformité (junior)',
                'compatibility_base': 62,
                'missing_skills': ['Normes comptables IFRS (bases)', 'Outils d’audit'],
                'formation_examples': [{'title': 'Préparation DEC / équivalent', 'url': '#'}],
                'sample_jobs': ['Auditeur junior', 'Consultant risques'],
            },
        ],
    },
]


def _score_adjustment(skills_text: str, suggestion: dict[str, Any]) -> int:
    """Ajuste le % selon recouvrement lexical avec compétences saisies."""
    st = _tokens(skills_text)
    if not st:
        return 0
    bonus = 0
    for ms in suggestion.get('missing_skills', []):
        for w in _tokens(ms):
            if w in st:
                bonus += 3
    return min(12, bonus)


def analyze_reconversion(current_field: str, skills: str) -> dict[str, Any]:
    """
    Retourne des pistes de reconversion en < 6 mois avec % de compatibilité indicatif.

    Parameters
    ----------
    current_field : str
        Filière ou diplôme actuel.
    skills : str
        Compétences libres (texte).
    """
    field_lower = current_field.lower()
    combined = f'{current_field} {skills}'
    user_toks = _tokens(combined)

    matched_rules = []
    for rule in _RULES:
        if rule['keywords'] & user_toks or any(k in field_lower for k in rule['keywords']):
            matched_rules.extend(rule['suggestions'])

    if not matched_rules:
        matched_rules = _RULES[0]['suggestions']

    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for sug in matched_rules:
        key = sug['target_field']
        if key in seen:
            continue
        seen.add(key)
        base = int(sug['compatibility_base'])
        adj = _score_adjustment(skills, sug)
        pct = min(95, base + adj)
        out.append(
            {
                'target_field': sug['target_field'],
                'compatibility_pct': pct,
                'horizon_months': '< 6',
                'missing_skills': list(sug['missing_skills']),
                'formation_short': list(sug['formation_examples']),
                'sample_jobs': list(sug['sample_jobs']),
            }
        )

    out.sort(key=lambda x: -x['compatibility_pct'])
    return {
        'suggestions': out[:6],
        'note': (
            'Résultats indicatifs basés sur des règles et mots-clés. Phase suivante : base '
            '+200 diplômes et algorithme de matching compétences (embeddings / graphe).'
        ),
    }


def list_reconversion_tracks() -> list[str]:
    """Retourne la liste triée des filières cibles gérées par le moteur actuel."""
    tracks = {s['target_field'] for rule in _RULES for s in rule['suggestions']}
    return sorted(tracks)


def build_action_plan_3_months(
    current_field: str,
    skills: str,
    target_field: str,
) -> dict[str, Any]:
    """
    Génère une feuille de route de reconversion sur 3 mois.

    Parameters
    ----------
    current_field : str
        Filière actuelle.
    skills : str
        Compétences déclarées.
    target_field : str
        Filière cible visée.
    """
    suggestions = analyze_reconversion(current_field, skills).get('suggestions') or []
    selected = next(
        (s for s in suggestions if s['target_field'].lower() == target_field.lower()),
        suggestions[0] if suggestions else None,
    )
    if selected is None:
        selected = {
            'target_field': target_field,
            'compatibility_pct': 50,
            'missing_skills': ['Connaissance métier de base'],
            'formation_short': [{'title': 'MOOC découverte filière', 'url': '#'}],
            'sample_jobs': ['Poste junior en reconversion'],
        }

    missing = selected.get('missing_skills') or []
    formations = selected.get('formation_short') or []
    jobs = selected.get('sample_jobs') or []

    return {
        'target_field': selected['target_field'],
        'compatibility_pct': selected['compatibility_pct'],
        'timeline': [
            {
                'month': 1,
                'goal': 'Consolider les fondamentaux et combler les 2 premiers écarts clés.',
                'tasks': [
                    f'Suivre 1 formation courte : {formations[0]["title"] if formations else "module découverte"}',
                    f'Pratiquer 2 compétences : {", ".join(missing[:2]) if missing else "compétences de base"}',
                    'Mettre à jour le CV et le profil LinkedIn orientés filière cible.',
                ],
            },
            {
                'month': 2,
                'goal': 'Produire des preuves de compétence et élargir le réseau.',
                'tasks': [
                    'Construire 1 mini-projet / étude de cas lié à la filière.',
                    'Contacter 10 professionnels / alumni du secteur cible.',
                    'Participer à 2 événements (webinaire, meetup, forum emploi).',
                ],
            },
            {
                'month': 3,
                'goal': 'Activer la recherche d’emploi et préparer les entretiens.',
                'tasks': [
                    f'Cibler des postes : {", ".join(jobs[:2]) if jobs else "postes juniors"}',
                    'Postuler chaque semaine à 5 offres pertinentes.',
                    'Simuler 3 entretiens avec le Meta Coach (questions métier).',
                ],
            },
        ],
        'contacts_to_seek': [
            'Recruteur junior du secteur',
            'Manager opérationnel',
            'Ancien étudiant déjà en poste',
        ],
        'companies_to_target': [
            'Startups locales en croissance',
            'Cabinets RH / ESN / Agences spécialisées',
            'Grandes entreprises avec programmes juniors',
        ],
        'whatsapp_reminders': [
            'Lundi 08:00 — Objectif de la semaine',
            'Mercredi 18:00 — Point progression compétences',
            'Vendredi 17:00 — Bilan candidatures et coaching',
        ],
    }
