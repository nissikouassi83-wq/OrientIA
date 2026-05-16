"""
Simulation d'extraction NLP à partir d'un CV uploadé.
Remplacez ultérieurement par PyMuPDF + pipeline d'embedding (ex. sentence-transformers).
"""
import hashlib
import math
import random
from typing import Any

from django.conf import settings


def _vecteur_deterministe(seed: str, dim: int) -> list[float]:
    """Génère un vecteur pseudo-aléatoire mais reproductible (même fichier → même embedding)."""
    h = hashlib.sha256(seed.encode('utf-8')).digest()
    rng = random.Random(int.from_bytes(h[:8], 'big'))
    vec = [rng.uniform(-1.0, 1.0) for _ in range(dim)]
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


def parse_cv_mock(nom_fichier: str, contenu_brut: bytes | None = None) -> dict[str, Any]:
    """
    Mock : simule biographie, score, embedding profil et compétences extraites.

    Parameters
    ----------
    nom_fichier : str
        Nom du fichier (utilisé comme graine pour reproductibilité).
    contenu_brut : bytes | None
        Réservé pour une future lecture PDF ; ignoré pour l’instant.
    """
    dim = settings.EMBEDDING_DIMENSION
    graine = f'{nom_fichier}:{len(contenu_brut or b"")}'

    profile_embedding = _vecteur_deterministe(f'profil:{graine}', dim)

    competences_exemples = [
        'Gestion de projet',
        'Communication interculturelle',
        'Analyse de données',
        'Supply chain & logistique',
        'Marketing digital',
        'Qualité & normes (agro-industrie)',
    ]
    competences = []
    for i, nom in enumerate(competences_exemples[:4]):
        emb = _vecteur_deterministe(f'skill:{graine}:{i}', dim)
        competences.append({'name': nom, 'embedding': emb})

    score_base = 55.0 + (int.from_bytes(hashlib.md5(graine.encode()).digest()[:2], 'big') % 4000) / 100.0
    score = min(98.0, max(42.0, score_base))

    bio = (
        f'[Extrait simulé — fichier « {nom_fichier} »] Profil polyvalent orienté '
        'marché ivoirien : expériences en entreprise ou associative, intérêt pour '
        'les secteurs porteurs (agrobusiness, services, industrie).'
    )

    return {
        'biography': bio,
        'preparation_score': round(score, 1),
        'profile_embedding': profile_embedding,
        'skills': competences,
    }
