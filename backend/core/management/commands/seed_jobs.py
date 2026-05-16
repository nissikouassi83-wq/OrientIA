"""
Charge des fiches métiers variées (Côte d’Ivoire / secteurs nationaux) avec embeddings.
Usage : python manage.py seed_jobs
"""
from django.conf import settings
from django.core.management.base import BaseCommand

from core.models import Job
from core.services.nlp_engine import CVParserService


def _embedding_fallback(texte: str, dim: int) -> list[float]:
    import math
    import random

    rng = random.Random(sum(ord(c) for c in texte) % (2**32))
    vec = [rng.uniform(-1.0, 1.0) for _ in range(dim)]
    n = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / n for x in vec]


METIERS = [
    {
        'title': 'Ingénieur agro-industriel (transformation cacao & anacarde)',
        'description': (
            'Pilotage de lignes de production, qualité HACCP et optimisation des rendements '
            'pour l’export vers l’UE et la sous-région.'
        ),
        'company': 'Coopérative / PME agro (Abidjan)',
        'sector': 'Agrobusiness',
        'required_skills': ['HACCP / qualité', 'Agronomie', 'Gestion de projet', 'Supply chain'],
    },
    {
        'title': 'Responsable supply chain & logistique portuaire',
        'description': (
            'Coordination import/export, entrepôts, flux conteneurs et relation avec les transitaires.'
        ),
        'company': 'Opérateur logistique (Zone portuaire)',
        'sector': 'Logistique',
        'required_skills': ['Supply chain', 'Excel', 'Gestion de projet', 'SQL'],
    },
    {
        'title': 'Analyste risques & conformité bancaire',
        'description': (
            'Évaluation du crédit, LCB-FT, reporting prudentiel et relation avec la Banque Centrale.'
        ),
        'company': 'Institution financière (Plateau)',
        'sector': 'Finance',
        'required_skills': ['Finance & banque', 'SQL', 'Contrôle de gestion', 'Excel'],
    },
    {
        'title': 'Chef de chantier BTP & infrastructures',
        'description': (
            'Planification travaux, sécurité, sous-traitants et suivi de budgets sur grands projets.'
        ),
        'company': 'Entreprise de génie civil',
        'sector': 'BTP',
        'required_skills': ['Gestion de projet', 'Excel', 'Communication professionnelle'],
    },
    {
        'title': 'Chef de produit marketing digital',
        'description': (
            'Stratégie omnicanale, acquisition, analytics et partenariats médias.'
        ),
        'company': 'Agence / e-commerce',
        'sector': 'Marketing',
        'required_skills': ['Marketing digital', 'Data analyse', 'Python'],
    },
    {
        'title': 'Contrôleur de gestion / audit interne',
        'description': (
            'Tableaux de bord, budgets, analyse des écarts et fiabilisation des données SI.'
        ),
        'company': 'Groupe industriel / ONG',
        'sector': 'Gestion',
        'required_skills': ['Contrôle de gestion', 'Excel', 'SQL', 'Data analyse'],
    },
    {
        'title': 'Développeur full-stack & intégration API',
        'description': (
            'Conception d’applications métiers, APIs REST, cloud et bonnes pratiques sécurité.'
        ),
        'company': 'ESN / startup tech',
        'sector': 'Tech',
        'required_skills': ['Développement web', 'Python', 'SQL', 'Gestion de projet'],
    },
    {
        'title': 'Chargé des ressources humaines & formation',
        'description': (
            'Recrutement, GPEC, relations sociales et montée en compétences des équipes.'
        ),
        'company': 'Grand compte / institution',
        'sector': 'Ressources humaines',
        'required_skills': ['Communication professionnelle', 'Excel', 'Gestion de projet'],
    },
    {
        'title': 'Infirmier(ère) coordinateur(trice) — santé communautaire',
        'description': (
            'Supervision d’équipes de soins, liaison avec les centres de santé et programmes ONG.'
        ),
        'company': 'Structure sanitaire / ONG',
        'sector': 'Santé',
        'required_skills': ['Santé publique', 'Communication professionnelle', 'Gestion de projet'],
    },
]


class Command(BaseCommand):
    help = 'Insère des métiers de démonstration (embeddings + skill gap) pour le matching.'

    def handle(self, *args, **options):
        dim = settings.EMBEDDING_DIMENSION
        parser = CVParserService()
        crees = 0
        for m in METIERS:
            skills = m.get('required_skills') or []
            texte = f"{m['title']} {m['description']} {m['sector']} {' '.join(skills)}"
            try:
                emb = parser.embed_text_block(texte)
            except Exception:
                emb = _embedding_fallback(texte, dim)

            _, created = Job.objects.update_or_create(
                title=m['title'],
                company=m['company'],
                defaults={
                    'description': m['description'],
                    'sector': m['sector'],
                    'required_skills': skills,
                    'embedding': emb,
                },
            )
            if created:
                crees += 1
        self.stdout.write(
            self.style.SUCCESS(
                f'OK — {crees} nouvelle(s) fiche(s), total métiers : {Job.objects.count()}.'
            )
        )
