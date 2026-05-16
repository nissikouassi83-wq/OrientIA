"""
Modèles Marketplace B2B OrientIA - Reverse matching recruteur.
Recherche sémantique de candidats pour entreprises partenaires.
"""
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()

if getattr(settings, 'USE_PGVECTOR', False):
    from pgvector.django import VectorField as EmbeddingField
else:
    class EmbeddingField(models.JSONField):
        """Fallback local : embeddings stockés en JSON quand pgvector n'est pas disponible."""

        def __init__(self, *args, **kwargs):
            kwargs.pop('dimensions', None)
            super().__init__(*args, **kwargs)


class CompanyType(models.TextChoices):
    """Types d'entreprises partenaires."""
    STARTUP = 'STARTUP', _('Startup')
    SME = 'SME', _('PME')
    LARGE_CORP = 'LARGE_CORP', _('Grande entreprise')
    AGENCY = 'AGENCY', _('Agence de recrutement')
    SCHOOL = 'SCHOOL', _('École/Université')
    CONSULTING = 'CONSULTING', _('Cabinet de conseil')


class PartnerCompany(models.Model):
    """
    Entreprise partenaire pour la marketplace B2B.
    Accès au reverse matching de candidats.
    """
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('utilisateur administrateur'),
        related_name='partner_company'
    )
    
    company_name = models.CharField(
        _('nom de l\'entreprise'),
        max_length=200,
        help_text=_('Nom légal de l\'entreprise')
    )
    
    company_type = models.CharField(
        _('type d\'entreprise'),
        max_length=20,
        choices=CompanyType.choices,
        default=CompanyType.SME,
        help_text=_('Catégorie d\'entreprise')
    )
    
    industry_sector = models.CharField(
        _('secteur d\'activité'),
        max_length=100,
        help_text=_('Secteur principal d\'activité')
    )
    
    description = models.TextField(
        _('description de l\'entreprise'),
        help_text=_('Présentation de l\'entreprise et sa culture')
    )
    
    website_url = models.URLField(
        _('site web'),
        max_length=500,
        blank=True,
        help_text=_('Site web de l\'entreprise')
    )
    
    logo_url = models.URLField(
        _('URL du logo'),
        max_length=500,
        blank=True,
        help_text=_('URL du logo de l\'entreprise')
    )
    
    company_size = models.CharField(
        _('taille de l\'entreprise'),
        max_length=50,
        choices=[
            ('1-10', '1-10 employés'),
            ('11-50', '11-50 employés'),
            ('51-200', '51-200 employés'),
            ('201-500', '201-500 employés'),
            ('500+', '500+ employés')
        ],
        help_text=_('Nombre d\'employés')
    )
    
    headquarters_location = models.CharField(
        _('siège social'),
        max_length=200,
        help_text=_('Ville et pays du siège social')
    )
    
    founded_year = models.IntegerField(
        _('année de création'),
        null=True,
        blank=True,
        validators=[MinValueValidator(1900), MaxValueValidator(2100)],
        help_text=_('Année de création de l\'entreprise')
    )
    
    is_verified = models.BooleanField(
        _('entreprise vérifiée'),
        default=False,
        help_text=_('Vérification par l\'équipe OrientIA')
    )
    
    subscription_plan = models.CharField(
        _('plan d\'abonnement'),
        max_length=20,
        choices=[
            ('BASIC', _('Basic')),
            ('PROFESSIONAL', _('Professionnel')),
            ('ENTERPRISE', _('Entreprise')),
            ('ULTIMATE', _('Ultimate'))
        ],
        default='BASIC',
        help_text=_('Plan d\'abonnement marketplace')
    )
    
    search_credits_remaining = models.IntegerField(
        _('crédits de recherche restants'),
        default=50,
        help_text=_('Nombre de recherches de candidats disponibles')
    )
    
    embedding = EmbeddingField(
        _('embedding de l\'entreprise'),
        dimensions=settings.EMBEDDING_DIMENSION,
        null=True,
        blank=True,
        help_text=_('Vectorisation pour matching sémantique')
    )
    
    created_at = models.DateTimeField(
        _('entreprise créée le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('entreprise mise à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('entreprise partenaire')
        verbose_name_plural = _('entreprises partenaires')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.company_name} ({self.get_company_type_display()})"


class JobPosting(models.Model):
    """
    Offre d'emploi publiée par une entreprise partenaire.
    Intégrée avec le système de matching.
    """
    
    company = models.ForeignKey(
        PartnerCompany,
        on_delete=models.CASCADE,
        verbose_name=_('entreprise'),
        related_name='job_postings'
    )
    
    title = models.CharField(
        _('titre du poste'),
        max_length=200,
        help_text=_('Intitulé exact du poste')
    )
    
    job_reference = models.CharField(
        _('référence du poste'),
        max_length=50,
        unique=True,
        help_text=_('Référence interne unique')
    )
    
    description = models.TextField(
        _('description du poste'),
        help_text=_('Description détaillée des missions et responsabilités')
    )
    
    requirements = models.JSONField(
        _('exigences du poste'),
        default=dict,
        help_text=_('Compétences, expérience et qualifications requises')
    )
    
    salary_min = models.DecimalField(
        _('salaire minimum'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Salaire annuel minimum')
    )
    
    salary_max = models.DecimalField(
        _('salaire maximum'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Salaire annuel maximum')
    )
    
    location = models.CharField(
        _('lieu de travail'),
        max_length=200,
        help_text=_('Ville ou télétravail')
    )
    
    work_type = models.CharField(
        _('type de travail'),
        max_length=20,
        choices=[
            ('FULL_TIME', _('Temps plein')),
            ('PART_TIME', _('Temps partiel')),
            ('CONTRACT', _('Contrat')),
            ('INTERNSHIP', _('Stage')),
            ('REMOTE', _('Télétravail'))
        ],
        default='FULL_TIME',
        help_text=_('Type de contrat')
    )
    
    experience_level = models.CharField(
        _('niveau d\'expérience requis'),
        max_length=20,
        choices=[
            ('ENTRY', _('Débutant')),
            ('JUNIOR', _('Junior')),
            ('MID', _('Intermédiaire')),
            ('SENIOR', _('Senior')),
            ('EXPERT', _('Expert'))
        ],
        default='MID',
        help_text=_('Niveau d\'expérience requis')
    )
    
    skills_required = models.JSONField(
        _('compétences requises'),
        default=list,
        help_text=_('Liste des compétences techniques et comportementales')
    )
    
    embedding = EmbeddingField(
        _('embedding du poste'),
        dimensions=settings.EMBEDDING_DIMENSION,
        null=True,
        blank=True,
        help_text=_('Vectorisation pour matching sémantique')
    )
    
    is_active = models.BooleanField(
        _('offre active'),
        default=True,
        help_text=_('Offre actuellement disponible')
    )
    
    is_urgent = models.BooleanField(
        _('offre urgente'),
        default=False,
        help_text=_('Recrutement prioritaire')
    )
    
    application_deadline = models.DateTimeField(
        _('date limite de candidature'),
        null=True,
        blank=True,
        help_text=_('Date limite pour postuler')
    )
    
    views_count = models.IntegerField(
        _('nombre de vues'),
        default=0,
        help_text=_('Nombre de fois que l\'offre a été vue')
    )
    
    applications_count = models.IntegerField(
        _('nombre de candidatures'),
        default=0,
        help_text=_('Nombre de candidatures reçues')
    )
    
    created_at = models.DateTimeField(
        _('offre créée le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('offre mise à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('offre d\'emploi')
        verbose_name_plural = _('offres d\'emploi')
        ordering = ['-is_urgent', '-created_at']
        unique_together = ['company', 'job_reference']

    def __str__(self):
        return f"{self.title} - {self.company.company_name}"


class CandidateSearch(models.Model):
    """
    Recherche de candidats par une entreprise partenaire.
    Historique et tracking des recherches sémantiques.
    """
    
    company = models.ForeignKey(
        PartnerCompany,
        on_delete=models.CASCADE,
        verbose_name=_('entreprise'),
        related_name='candidate_searches'
    )
    
    search_query = models.TextField(
        _('requête de recherche'),
        help_text=_('Texte de recherche sémantique')
    )
    
    search_embedding = EmbeddingField(
        _('embedding de recherche'),
        dimensions=settings.EMBEDDING_DIMENSION,
        help_text=_('Vectorisation de la requête')
    )
    
    filters = models.JSONField(
        _('filtres appliqués'),
        default=dict,
        help_text=_('Filtres utilisés dans la recherche')
    )
    
    results_count = models.IntegerField(
        _('nombre de résultats'),
        default=0,
        help_text=_('Nombre de candidats trouvés')
    )
    
    credits_used = models.IntegerField(
        _('crédits utilisés'),
        default=1,
        help_text=_('Coût en crédits de cette recherche')
    )
    
    search_duration = models.FloatField(
        _('durée de recherche'),
        help_text=_('Temps d\'exécution en secondes')
    )
    
    created_at = models.DateTimeField(
        _('recherche créée le'),
        auto_now_add=True
    )

    class Meta:
        verbose_name = _('recherche de candidats')
        verbose_name_plural = _('recherches de candidats')
        ordering = ['-created_at']

    def __str__(self):
        return f"Recherche {self.id} - {self.company.company_name}"


class CandidateMatch(models.Model):
    """
    Résultat de matching entre recherche et candidats.
    Score de compatibilité calculé par similarité sémantique.
    """
    
    search = models.ForeignKey(
        CandidateSearch,
        on_delete=models.CASCADE,
        verbose_name=_('recherche'),
        related_name='candidate_matches'
    )
    
    candidate = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('candidat'),
        related_name='candidate_matches'
    )
    
    match_score = models.FloatField(
        _('score de matching'),
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Score de compatibilité 0-100')
    )
    
    similarity_score = models.FloatField(
        _('score de similarité'),
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text=_('Similarité cosinus 0-1')
    )
    
    skill_match_percentage = models.FloatField(
        _('pourcentage de matching compétences'),
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Pourcentage de correspondance des compétences')
    )
    
    experience_match = models.FloatField(
        _('score d\'expérience'),
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Adéquation de l\'expérience')
    )
    
    location_match = models.FloatField(
        _('score de localisation'),
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Compatibilité de localisation')
    )
    
    salary_expectation_match = models.FloatField(
        _('score d\'adéquation salariale'),
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Correspondance avec attentes salariales')
    )
    
    overall_score = models.FloatField(
        _('score global'),
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Score global de compatibilité')
    )
    
    match_factors = models.JSONField(
        _('facteurs de matching'),
        default=dict,
        help_text=_('Détail des facteurs utilisés pour le calcul')
    )
    
    is_shortlisted = models.BooleanField(
        _('présélectionné'),
        default=False,
        help_text=_('Candidat présélectionné pour entretien')
    )
    
    is_contacted = models.BooleanField(
        _('contacté'),
        default=False,
        help_text=_('Candidat déjà contacté par l\'entreprise')
    )
    
    notes = models.TextField(
        _('notes du recruteur'),
        blank=True,
        help_text=_('Notes internes du recruteur')
    )
    
    created_at = models.DateTimeField(
        _('matching créé le'),
        auto_now_add=True
    )

    class Meta:
        verbose_name = _('matching candidat')
        verbose_name_plural = _('matchings candidats')
        ordering = ['-overall_score']
        unique_together = ['search', 'candidate']

    def __str__(self):
        return f"Match {self.candidate.email} → {self.search.company.company_name}"


class SchoolPartnership(models.Model):
    """
    Partenariat avec les écoles pour suivi des taux d'insertion.
    Dashboard pour les institutions éducatives.
    """
    
    company = models.ForeignKey(
        PartnerCompany,
        on_delete=models.CASCADE,
        verbose_name=_('entreprise partenaire'),
        related_name='school_partnerships'
    )
    
    school_name = models.CharField(
        _('nom de l\'école'),
        max_length=200,
        help_text=_('Nom officiel de l\'établissement')
    )
    
    school_type = models.CharField(
        _('type d\'établissement'),
        max_length=50,
        choices=[
            ('UNIVERSITY', _('Université')),
            ('ENGINEERING', _('École d\'ingénieurs')),
            ('BUSINESS', _('École de commerce')),
            ('VOCATIONAL', _('Lycée professionnel')),
            ('ONLINE', _('Formation en ligne'))
        ],
        help_text=_('Type d\'établissement éducatif')
    )
    
    partnership_level = models.CharField(
        _('niveau de partenariat'),
        max_length=20,
        choices=[
            ('BASIC', _('Basic')),
            ('PREMIUM', _('Premium')),
            ('PLATINUM', _('Platine'))
        ],
        default='BASIC',
        help_text=_('Niveau d\'accès aux données')
    )
    
    programs_tracked = models.JSONField(
        _('programmes suivis'),
        default=list,
        help_text=_('Liste des programmes/diplômes suivis')
    )
    
    total_graduates = models.IntegerField(
        _('nombre total de diplômés'),
        default=0,
        help_text=_('Nombre total de diplômés suivis')
    )
    
    employed_graduates = models.IntegerField(
        _('diplômés employés'),
        default=0,
        help_text=_('Nombre de diplômés ayant trouvé un emploi')
    )
    
    average_placement_time = models.FloatField(
        _('temps moyen de placement'),
        null=True,
        blank=True,
        help_text=_('Temps moyen en mois pour trouver un emploi')
    )
    
    average_salary = models.DecimalField(
        _('salaire moyen'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Salaire moyen des diplômés')
    )
    
    top_employers = models.JSONField(
        _('principaux employeurs'),
        default=list,
        help_text=_('Liste des principaux employeurs des diplômés')
    )
    
    is_verified = models.BooleanField(
        _('partenariat vérifié'),
        default=False,
        help_text=_('Vérification par OrientIA')
    )
    
    created_at = models.DateTimeField(
        _('partenariat créé le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('partenariat mis à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('partenariat scolaire')
        verbose_name_plural = _('partenariats scolaires')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.school_name} - {self.company.company_name}"
    
    def get_placement_rate(self):
        """Calcule le taux d'insertion."""
        if self.total_graduates == 0:
            return 0.0
        return (self.employed_graduates / self.total_graduates) * 100
