"""
Moteur NLP OrientIA — extraction de texte (PDF/DOCX), NER (placeholder + heuristiques),
embeddings via all-MiniLM-L6-v2 (sentence-transformers) avec repli déterministe.
"""
from __future__ import annotations

import io
import logging
import re
from typing import Any

from django.conf import settings

logger = logging.getLogger(__name__)


class CVParseError(Exception):
    """Erreur métier lors du parsing d'un CV (fichier corrompu, format illisible, etc.)."""


class HuggingFaceNERPlaceholder:
    """
    Emplacement pour un modèle Hugging Face (token-classification / NER multilingue).

    En production, brancher par exemple ``transformers.pipeline('ner', model=...)``
    ou un modèle fine-tuné sur des CV francophones / secteurs CI.
    """

    def extract(self, text: str) -> dict[str, Any] | None:
        """
        Extrait compétences, diplômes et années d’expérience via un futur pipeline HF.

        Parameters
        ----------
        text : str
            Texte brut du CV.

        Returns
        -------
        dict | None
            Dictionnaire avec clés optionnelles ``skills``, ``diplomas``, ``years_experience``,
            ou ``None`` pour conserver uniquement les heuristiques locales.
        """
        # Exemple futur :
        # from transformers import pipeline
        # ner = pipeline('ner', model='dslim/bert-base-NER', aggregation_strategy='simple')
        # ...
        del text
        return None


class OpenAIEntityExtractorPlaceholder:
    """
    Emplacement pour un appel API OpenAI (structured output / function calling) pour le NER.
    """

    def extract(self, text: str) -> dict[str, Any] | None:
        """
        Extrait des entités structurées via un futur appel ``chat.completions`` ou Responses API.

        Parameters
        ----------
        text : str
            Texte du CV.

        Returns
        -------
        dict | None
            Même schéma que :class:`HuggingFaceNERPlaceholder` ; ``None`` = pas de fusion.
        """
        del text
        return None


def _fusionner_entites_ner(base: dict[str, Any], extra: dict[str, Any] | None) -> dict[str, Any]:
    """
    Fusionne les résultats d’un extracteur externe (HF / OpenAI) dans le dictionnaire de base.

    Parameters
    ----------
    base : dict
        Résultat heuristique.
    extra : dict | None
        Entités additionnelles (listes étendues, pas d’écrasement brutal).

    Returns
    -------
    dict
    """
    if not extra:
        return base
    for cle in ('skills', 'diplomas'):
        if cle in extra and isinstance(extra[cle], list):
            existants = {str(x).lower() for x in base.get(cle) or []}
            for item in extra[cle]:
                if item and str(item).lower() not in existants:
                    base.setdefault(cle, []).append(str(item))
                    existants.add(str(item).lower())
    if extra.get('years_experience') is not None and base.get('years_experience') is None:
        base['years_experience'] = extra['years_experience']
    return base


class CVParserService:
    """
    Service de parsing de CV multi-secteurs (agriculture, tech, finance, santé, etc.).

    Attributes
    ----------
    _encoder : object | False | None
        Instance SentenceTransformer mise en cache, False si indisponible, None non initialisé.
    """

    _encoder = None

    def __init__(self) -> None:
        """Initialise le service (le modèle d'embedding est chargé à la demande)."""
        pass

    @classmethod
    def _get_sentence_encoder(cls):
        """
        Charge paresseusement ``sentence-transformers/all-MiniLM-L6-v2`` (384 dimensions).

        Returns
        -------
        SentenceTransformer | None
            ``None`` si la bibliothèque ou le modèle ne peut pas être chargé (repli hash).
        """
        if cls._encoder is False:
            return None
        if cls._encoder is not None:
            return cls._encoder
        try:
            from sentence_transformers import SentenceTransformer

            cls._encoder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
            return cls._encoder
        except Exception as exc:
            logger.warning(
                'SentenceTransformer indisponible (%s) — embeddings de repli utilisés.',
                exc,
            )
            cls._encoder = False
            return None

    def extract_text_from_pdf(self, data: bytes) -> str:
        """
        Extrait le texte brut d'un document PDF via PyMuPDF (fitz).

        Parameters
        ----------
        data : bytes
            Contenu binaire du fichier PDF.

        Returns
        -------
        str
            Texte concaténé de toutes les pages.

        Raises
        ------
        CVParseError
            Si le fichier est corrompu, protégé ou illisible.
        """
        try:
            import fitz
        except ImportError as exc:
            raise CVParseError(
                'PyMuPDF (pymupdf) n’est pas installé. Installez-le avec : pip install pymupdf'
            ) from exc

        if not data or len(data) < 100:
            raise CVParseError('Fichier PDF trop petit ou vide — possible fichier corrompu.')

        try:
            doc = fitz.open(stream=data, filetype='pdf')
        except Exception as exc:
            raise CVParseError(f'Impossible d’ouvrir le PDF (fichier corrompu ou protégé) : {exc}') from exc

        try:
            fragments: list[str] = []
            for page in doc:
                try:
                    fragments.append(page.get_text('text') or '')
                except Exception:
                    continue
            texte = '\n'.join(fragments).strip()
        finally:
            doc.close()

        if len(texte) < 50:
            raise CVParseError(
                'Texte extrait trop court — PDF peut-être scanné sans OCR ou document vide.'
            )
        return texte

    def extract_text_from_docx(self, data: bytes) -> str:
        """
        Extrait le texte d'un fichier DOCX (Word).

        Parameters
        ----------
        data : bytes
            Contenu binaire du fichier .docx.

        Returns
        -------
        str

        Raises
        ------
        CVParseError
            Si la lecture échoue.
        """
        try:
            from docx import Document
        except ImportError as exc:
            raise CVParseError(
                'python-docx n’est pas installé. Installez-le avec : pip install python-docx'
            ) from exc

        try:
            doc = Document(io.BytesIO(data))
            parties = [p.text for p in doc.paragraphs if p.text and p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text and cell.text.strip():
                            parties.append(cell.text.strip())
            texte = '\n'.join(parties).strip()
        except Exception as exc:
            raise CVParseError(f'Lecture DOCX impossible (fichier corrompu ?) : {exc}') from exc

        if len(texte) < 30:
            raise CVParseError('Document Word quasi vide ou illisible.')
        return texte

    def extract_raw_text(self, filename: str, data: bytes) -> str:
        """
        Route vers l’extracteur adapté selon l’extension du fichier.

        Parameters
        ----------
        filename : str
            Nom du fichier (détection .pdf / .docx).
        data : bytes
            Contenu binaire.

        Returns
        -------
        str

        Raises
        ------
        CVParseError
        """
        nom = filename.lower()
        if nom.endswith('.pdf'):
            return self.extract_text_from_pdf(data)
        if nom.endswith('.docx') or nom.endswith('.doc'):
            if nom.endswith('.doc') and not nom.endswith('.docx'):
                raise CVParseError(
                    'Les anciens fichiers .doc binaires ne sont pas pris en charge ; exportez en PDF ou DOCX.'
                )
            return self.extract_text_from_docx(data)
        raise CVParseError(f'Extension non supportée pour l’extraction : {filename}')

    def extract_entities_placeholder(self, text: str) -> dict[str, Any]:
        """
        Extraction d’entités type NER — **placeholder** pour un futur modèle HuggingFace / OpenAI.

        Combine aujourd’hui des heuristiques (regex + lexique métier Côte d’Ivoire / multi-secteurs).

        Parameters
        ----------
        text : str
            Texte du CV normalisé (minuscules ignorées pour matching).

        Returns
        -------
        dict
            Clés : ``skills``, ``diplomas``, ``years_experience``, ``ner_note``.
        """
        t = text.lower()
        skills_lexicon = [
            ('Python', r'\bpython\b'),
            ('SQL', r'\bsql\b'),
            ('Excel', r'\bexcel\b'),
            ('Gestion de projet', r'\b(gestion de projet|project management|pmp)\b'),
            ('Supply chain', r'\b(supply chain|logistique|achats)\b'),
            ('Contrôle de gestion', r'\b(contrôle de gestion|controle de gestion|budget)\b'),
            ('HACCP / qualité', r'\b(haccp|iso\s*22000|qualité)\b'),
            ('Data analyse', r'\b(power\s*bi|tableau|data|analytique)\b'),
            ('Marketing digital', r'\b(seo|google ads|meta ads|marketing digital)\b'),
            ('Santé publique', r'\b(santé publique|infirmier|médecin|pharmacie|epidemio)\b'),
            ('Finance & banque', r'\b(banque|finance|risque crédit|comptabilité|ifrs)\b'),
            ('Agronomie', r'\b(agronomie|cacao|anacarde|agro|irrigation)\b'),
            ('Développement web', r'\b(react|django|api rest|javascript|full-?stack)\b'),
        ]
        skills_trouvees: list[str] = []
        for label, pattern in skills_lexicon:
            if re.search(pattern, t, re.I) and label not in skills_trouvees:
                skills_trouvees.append(label)

        diplomas_patterns = [
            'doctorat',
            'phd',
            'master',
            'msc',
            'mba',
            'ingénieur',
            'ingenieur',
            'licence',
            'bts',
            'dut',
            'cap',
        ]
        diplomas: list[str] = []
        for d in diplomas_patterns:
            if d in t and d.title() not in diplomas and d.upper() not in diplomas:
                diplomas.append(d if d.isupper() else d.title())

        years_exp: float | None = None
        m = re.search(
            r'(\d+)\s*(\+)?\s*(ans|années|years)\s*(d\'?)?expérience',
            t,
            re.I,
        )
        if m:
            years_exp = float(m.group(1))
        else:
            m2 = re.search(r'expérience\s*[:\s]+\s*(\d+)\s*(\+)?\s*(ans|années)?', t, re.I)
            if m2:
                years_exp = float(m2.group(1))

        resultat: dict[str, Any] = {
            'skills': skills_trouvees,
            'diplomas': diplomas[:8],
            'years_experience': years_exp,
            'ner_note': (
                'Extraction heuristique locale — remplacer par un appel '
                'HuggingFace (pipeline NER) ou OpenAI pour la production.'
            ),
        }
        resultat = _fusionner_entites_ner(resultat, HuggingFaceNERPlaceholder().extract(text))
        resultat = _fusionner_entites_ner(resultat, OpenAIEntityExtractorPlaceholder().extract(text))
        return resultat

    def skills_to_embeddings(self, skill_names: list[str]) -> list[list[float]]:
        """
        Encode une liste de compétences en vecteurs (384-D, normalisés L2 si encodeur dispo).

        Parameters
        ----------
        skill_names : list[str]
            Libellés de compétences.

        Returns
        -------
        list[list[float]]
            Un vecteur par compétence (même ordre).
        """
        if not skill_names:
            return []
        enc = self._get_sentence_encoder()
        if enc is not None:
            vecs = enc.encode(
                skill_names,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
            return [v.astype(float).tolist() for v in vecs]

        from core.services.nlp_mock import _vecteur_deterministe

        dim = settings.EMBEDDING_DIMENSION
        return [_vecteur_deterministe(f'skill:{n}', dim) for n in skill_names]

    def embed_text_block(self, text: str) -> list[float]:
        """
        Produit un embedding agrégé pour tout un bloc de texte (résumé de CV / fiche métier).

        Parameters
        ----------
        text : str
            Texte d’entrée (tronqué si très long pour limiter la charge).

        Returns
        -------
        list[float]
            Vecteur de dimension ``settings.EMBEDDING_DIMENSION``.
        """
        enc = self._get_sentence_encoder()
        snippet = (text or '')[:12000]
        if enc is not None:
            v = enc.encode(
                snippet,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
            return v.astype(float).tolist()

        from core.services.nlp_mock import _vecteur_deterministe

        return _vecteur_deterministe(snippet[:2000], settings.EMBEDDING_DIMENSION)

    def compute_preparation_score(
        self,
        text: str,
        entities: dict[str, Any],
    ) -> float:
        """
        Score heuristique 0–100 d’« employabilité / complétude » du CV analysé.

        Parameters
        ----------
        text : str
            Texte complet.
        entities : dict
            Sortie de :meth:`extract_entities_placeholder`.

        Returns
        -------
        float
        """
        score = 45.0
        if len(text) > 800:
            score += 10
        if len(text) > 2000:
            score += 10
        score += min(20, len(entities.get('skills') or []) * 3)
        score += min(10, len(entities.get('diplomas') or []) * 3)
        if entities.get('years_experience'):
            score += 5
        return round(max(35.0, min(98.0, score)), 1)

    def parse_cv_bytes(self, filename: str, data: bytes) -> dict[str, Any]:
        """
        Pipeline complet : extraction texte → NER placeholder → score → embeddings profil + compétences.

        Parameters
        ----------
        filename : str
        data : bytes

        Returns
        -------
        dict
            ``biography``, ``preparation_score``, ``profile_embedding``, ``skills`` (liste de dicts),
            ``nlp_metadata``.

        Raises
        ------
        CVParseError
        """
        texte = self.extract_raw_text(filename, data)
        entities = self.extract_entities_placeholder(texte)
        score = self.compute_preparation_score(texte, entities)

        skill_names = list(entities.get('skills') or [])
        if not skill_names:
            skill_names = ['Communication professionnelle', 'Travail en équipe']

        embeddings = self.skills_to_embeddings(skill_names)
        skills_out = [
            {'name': nom, 'embedding': emb} for nom, emb in zip(skill_names, embeddings, strict=True)
        ]

        resume_bio = texte[:2500].strip()
        if len(texte) > 2500:
            resume_bio += '\n[…]'
        diplomes_str = ', '.join(entities.get('diplomas') or ['non précisés'])
        exp = entities.get('years_experience')
        exp_str = f'{exp} an(s)' if exp is not None else 'non chiffrée'
        biography = (
            f'Résumé extrait du CV ({filename}) :\n{resume_bio}\n\n'
            f'Diplômes détectés : {diplomes_str}. '
            f'Expérience estimée : {exp_str}.'
        )

        profile_embedding = self.embed_text_block(
            f'{texte[:4000]}\nCompétences: {", ".join(skill_names)}'
        )

        return {
            'biography': biography,
            'preparation_score': score,
            'profile_embedding': profile_embedding,
            'skills': skills_out,
            'nlp_metadata': {
                'diplomas': entities.get('diplomas'),
                'years_experience': entities.get('years_experience'),
                'detected_skills': skill_names,
                'ner_note': entities.get('ner_note'),
            },
        }
