"""
Script de seed : 30 questions psychométriques RIASEC (5 par dimension).
Lancer avec : python seed_questions.py
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
os.environ.setdefault('USE_SQLITE', '1')
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')
django.setup()

from core.psychometric_models import PsychometricQuestion

QUESTIONS = [
    # ── REALISTE (R) ──────────────────────────────────────────────────────────
    ('R', "Vous preferez travailler avec vos mains plutot qu'avec des idees abstraites.", 1),
    ('R', "Reparer ou assembler des objets mecaniques vous procure de la satisfaction.", 1),
    ('R', "Vous vous sentez a l'aise dans des environnements physiques et en plein air.", 2),
    ('R', "Vous preferez des taches concretes avec des resultats visibles et mesurables.", 2),
    ('R', "Vous aimez utiliser des outils, machines ou equipements dans votre travail.", 3),

    # ── INVESTIGATIF (I) ──────────────────────────────────────────────────────
    ('I', "Vous aimez analyser des problemes complexes et chercher des explications logiques.", 1),
    ('I', "Lire des articles scientifiques ou techniques vous interesse davantage que la fiction.", 1),
    ('I', "Vous preferez comprendre le 'pourquoi' des choses avant de passer a l'action.", 2),
    ('I', "Mener des recherches independantes vous motive plus que suivre des procedures etablies.", 2),
    ('I', "Vous vous epanouissez dans des environnements qui valorisent l'expertise intellectuelle.", 3),

    # ── ARTISTIQUE (A) ───────────────────────────────────────────────────────
    ('A', "Creer quelque chose d'original (texte, visuel, musique) vous rend heureux(se).", 1),
    ('A', "Vous vous exprimez mieux a travers des moyens createurs que des rapports structures.", 1),
    ('A', "Vous preferez des environnements qui laissent place a l'imagination et a l'innovation.", 2),
    ('A', "Les regles strictes et les procedures rigides vous freinent plutot qu'elles ne vous aident.", 2),
    ('A', "Vous trouvez de l'inspiration dans des domaines varies comme le design, la litterature ou la musique.", 3),

    # ── SOCIAL (S) ───────────────────────────────────────────────────────────
    ('S', "Aider les autres a resoudre leurs problemes vous donne de l'energie.", 1),
    ('S', "Travailler en equipe est pour vous plus stimulant que travailler seul(e).", 1),
    ('S', "Vous avez tendance a jouer le role de mediateur lors de conflits entre collegues.", 2),
    ('S', "Expliquer des concepts complexes de facon simple vous vient naturellement.", 2),
    ('S', "Vous vous souciez profondement du bien-etre et du developpement des personnes autour de vous.", 3),

    # ── ENTREPRENEUR (E) ──────────────────────────────────────────────────────
    ('E', "Convaincre et influencer les autres est une de vos forces naturelles.", 1),
    ('E', "Vous vous voyez bien dans un role de leadership ou de responsabilite.", 1),
    ('E', "Prendre des risques calcules pour atteindre des objectifs ambitieux vous stimule.", 2),
    ('E', "Vous preferez initier de nouveaux projets plutot que d'executer des taches repetitives.", 2),
    ('E', "Negocier et conclure des accords vous procure une satisfaction particuliere.", 3),

    # ── CONVENTIONNEL (C) ────────────────────────────────────────────────────
    ('C', "Vous preferez travailler dans des structures claires avec des procedures bien definies.", 1),
    ('C', "L'organisation, la precision et l'attention aux details sont vos points forts.", 1),
    ('C', "Gerer des donnees, des fichiers ou des systemes d'information vous convient parfaitement.", 2),
    ('C', "Vous vous sentez efficace quand vous suivez un plan etabli plutot que d'improviser.", 2),
    ('C', "Respecter les regles et les normes vous semble essentiel pour un bon fonctionnement.", 3),
]

def seed():
    created = 0
    skipped = 0
    for dim, text, diff in QUESTIONS:
        _, is_new = PsychometricQuestion.objects.get_or_create(
            question_text=text,
            defaults={
                'dimension': dim,
                'difficulty_level': diff,
                'adaptive_weight': 1.0,
                'response_time_avg': 20.0,
                'is_active': True,
            }
        )
        if is_new:
            created += 1
        else:
            skipped += 1

    print(f"[OK] {created} questions creees, {skipped} deja existantes.")
    print(f"[OK] Total en base : {PsychometricQuestion.objects.count()} questions.")

if __name__ == '__main__':
    seed()
