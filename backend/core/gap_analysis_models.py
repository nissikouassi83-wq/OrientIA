"""
Modèles de Gap Analysis OrientIA - Analyse interactive.
Comparaison compétences utilisateur vs métiers cibles avec affiliations.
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


class SkillLevel(models.TextChoices):
    """Niveaux de compétence standardisés."""
    BEGINNER = 'BEGINNER', _('Débutant')
    INTERMEDIATE = 'INTERMEDIATE', _('Intermédiaire')
    ADVANCED = 'ADVANCED', _('Avancé')
    EXPERT = 'EXPERT', _('Expert')
    MASTER = 'MASTER', _('Maître')


class SkillCategory(models.TextChoices):
    """Catégories de compétences pour l'analyse."""
    TECHNICAL = 'TECHNICAL', _('Compétences techniques')
    SOFT_SKILLS = 'SOFT_SKILLS', _('Compétences comportementales')
    LEADERSHIP = 'LEADERSHIP', _('Leadership')
    COMMUNICATION = 'COMMUNICATION', _('Communication')
    ANALYTICAL = 'ANALYTICAL', _('Analytique')
    CREATIVE = 'CREATIVE', _('Créativité')
    BUSINESS = 'BUSINESS', _('Business')


class UserProfileSkill(models.Model):
    """
    Compétence détaillée du profil utilisateur.
    Stocke les niveaux actuels et objectifs.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('utilisateur'),
        related_name='profile_skills'
    )
    
    skill_name = models.CharField(
        _('nom de la compétence'),
        max_length=100,
        help_text=_('Nom standardisé de la compétence')
    )
    
    category = models.CharField(
        _('catégorie'),
        max_length=20,
        choices=SkillCategory.choices,
        default=SkillCategory.TECHNICAL,
        help_text=_('Catégorie de la compétence')
    )
    
    current_level = models.CharField(
        _('niveau actuel'),
        max_length=20,
        choices=SkillLevel.choices,
        default=SkillLevel.BEGINNER,
        help_text=_('Niveau actuel de la compétence')
    )
    
    target_level = models.CharField(
        _('niveau cible'),
        max_length=20,
        choices=SkillLevel.choices,
        blank=True,
        help_text=_('Niveau visé pour cette compétence')
    )
    
    years_experience = models.FloatField(
        _('années d\'expérience'),
        default=0.0,
        validators=[MinValueValidator(0.0)],
        help_text=_('Nombre d\'années d\'expérience pratique')
    )
    
    last_used = models.DateField(
        _('dernière utilisation'),
        null=True,
        blank=True,
        help_text=_('Dernière fois que cette compétence a été utilisée')
    )
    
    confidence_score = models.FloatField(
        _('score de confiance'),
        default=0.5,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text=_('Confiance dans l\'auto-évaluation (0-1)')
    )
    
    is_verified = models.BooleanField(
        _('compétence vérifiée'),
        default=False,
        help_text=_('Compétence validée par certificat ou expérience')
    )
    
    embedding = EmbeddingField(
        _('embedding de la compétence'),
        dimensions=settings.EMBEDDING_DIMENSION,
        null=True,
        blank=True,
        help_text=_('Vectorisation de la compétence pour matching')
    )
    
    created_at = models.DateTimeField(
        _('créée le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('mise à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('compétence de profil')
        verbose_name_plural = _('compétences de profil')
        unique_together = ['user', 'skill_name']
        ordering = ['category', '-years_experience']

    def __str__(self):
        return f"{self.skill_name} ({self.get_current_level_display()})"
    
    def get_level_score(self):
        """Convertit le niveau en score numérique (0-100)."""
        level_scores = {
            'BEGINNER': 20,
            'INTERMEDIATE': 40,
            'ADVANCED': 70,
            'EXPERT': 85,
            'MASTER': 100
        }
        return level_scores.get(self.current_level, 0)
    
    def get_target_score(self):
        """Convertit le niveau cible en score numérique."""
        if not self.target_level:
            return self.get_level_score()
        
        level_scores = {
            'BEGINNER': 20,
            'INTERMEDIATE': 40,
            'ADVANCED': 70,
            'EXPERT': 85,
            'MASTER': 100
        }
        return level_scores.get(self.target_level, 0)


class JobSkillRequirement(models.Model):
    """
    Exigence de compétence pour un métier.
    Définit les niveaux requis par métier.
    """
    job_title = models.CharField(
        _('titre du métier'),
        max_length=200,
        help_text=_('Nom du métier ou poste')
    )
    
    job_category = models.CharField(
        _('catégorie du métier'),
        max_length=100,
        help_text=_('Secteur d\'activité')
    )
    
    skill_name = models.CharField(
        _('nom de la compétence'),
        max_length=100,
        help_text=_('Compétence requise')
    )
    
    category = models.CharField(
        _('catégorie'),
        max_length=20,
        choices=SkillCategory.choices,
        default=SkillCategory.TECHNICAL,
        help_text=_('Catégorie de la compétence')
    )
    
    required_level = models.CharField(
        _('niveau requis'),
        max_length=20,
        choices=SkillLevel.choices,
        default=SkillLevel.INTERMEDIATE,
        help_text=_('Niveau minimum requis')
    )
    
    importance_weight = models.FloatField(
        _('poids d\'importance'),
        default=1.0,
        validators=[MinValueValidator(0.1), MaxValueValidator(5.0)],
        help_text=_('Importance relative (0.1=mineur, 5.0=critique)')
    )
    
    is_mandatory = models.BooleanField(
        _('compétence obligatoire'),
        default=False,
        help_text=_('Compétence indispensable pour le poste')
    )
    
    description = models.TextField(
        _('description'),
        blank=True,
        help_text=_('Description de l\'exigence')
    )
    
    embedding = EmbeddingField(
        _('embedding de la compétence'),
        dimensions=settings.EMBEDDING_DIMENSION,
        null=True,
        blank=True,
        help_text=_('Vectorisation pour matching sémantique')
    )
    
    created_at = models.DateTimeField(
        _('créée le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('mise à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('exigence de compétence')
        verbose_name_plural = _('exigences de compétences')
        unique_together = ['job_title', 'skill_name']
        ordering = ['-importance_weight', 'category']

    def __str__(self):
        return f"{self.job_title} - {self.skill_name} ({self.get_required_level_display()})"
    
    def get_required_score(self):
        """Convertit le niveau requis en score numérique."""
        level_scores = {
            'BEGINNER': 20,
            'INTERMEDIATE': 40,
            'ADVANCED': 70,
            'EXPERT': 85,
            'MASTER': 100
        }
        return level_scores.get(self.required_level, 0)


class GapAnalysis(models.Model):
    """
    Analyse d'écart entre profil utilisateur et métier cible.
    Calcul automatique des gaps et recommandations.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('utilisateur'),
        related_name='gap_analyses'
    )
    
    target_job = models.ForeignKey(
        JobSkillRequirement,
        on_delete=models.CASCADE,
        verbose_name=_('métier cible'),
        related_name='gap_analyses'
    )
    
    overall_match_score = models.FloatField(
        _('score de matching global'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Pourcentage de correspondance global')
    )
    
    skill_match_score = models.FloatField(
        _('score de matching compétences'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Pourcentage de correspondance des compétences')
    )
    
    experience_gap_score = models.FloatField(
        _('score d\'écart d\'expérience'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Écart basé sur l\'expérience')
    )
    
    total_skills_analyzed = models.IntegerField(
        _('nombre de compétences analysées'),
        default=0,
        help_text=_('Nombre total de compétences comparées')
    )
    
    matching_skills_count = models.IntegerField(
        _('compétences correspondantes'),
        default=0,
        help_text=_('Nombre de compétences qui correspondent')
    )
    
    critical_gaps_count = models.IntegerField(
        _('gaps critiques'),
        default=0,
        help_text=_('Nombre d\'écarts critiques à combler')
    )
    
    estimated_completion_time = models.FloatField(
        _('temps de complétion estimé'),
        null=True,
        blank=True,
        help_text=_('Estimation en mois pour atteindre le niveau requis')
    )
    
    analysis_data = models.JSONField(
        _('données d\'analyse détaillées'),
        default=dict,
        help_text=_('Données structurées de l\'analyse')
    )
    
    created_at = models.DateTimeField(
        _('analyse créée le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('analyse mise à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('analyse d\'écart')
        verbose_name_plural = _('analyses d\'écart')
        unique_together = ['user', 'target_job']
        ordering = ['-created_at']

    def __str__(self):
        return f"Gap Analysis - {self.user.email} → {self.target_job.job_title}"


class TrainingRecommendation(models.Model):
    """
    Recommandation de formation pour combler un écart.
    Liens d'affiliation vers plateformes d'apprentissage.
    """
    gap_analysis = models.ForeignKey(
        GapAnalysis,
        on_delete=models.CASCADE,
        verbose_name=_('analyse d\'écart'),
        related_name='training_recommendations'
    )
    
    skill_name = models.CharField(
        _('nom de la compétence'),
        max_length=100,
        help_text=_('Compétence à développer')
    )
    
    platform = models.CharField(
        _('plateforme'),
        max_length=50,
        choices=[
            ('COURSERA', 'Coursera'),
            ('LINKEDIN', 'LinkedIn Learning'),
            ('UDEMY', 'Udemy'),
            ('EDX', 'edX'),
            ('PLURALSIGHT', 'Pluralsight'),
            ('SKILLSHARE', 'Skillshare'),
            ('KHAN', 'Khan Academy'),
            ('OTHER', 'Autre')
        ],
        default='COURSERA',
        help_text=_('Plateforme de formation')
    )
    
    course_title = models.CharField(
        _('titre du cours'),
        max_length=200,
        help_text=_('Nom du cours recommandé')
    )
    
    course_url = models.URLField(
        _('URL du cours'),
        max_length=500,
        help_text=_('Lien direct vers la formation')
    )
    
    affiliate_code = models.CharField(
        _('code d\'affiliation'),
        max_length=50,
        blank=True,
        help_text=_('Code d\'affiliation pour tracking')
    )
    
    difficulty_level = models.CharField(
        _('niveau de difficulté'),
        max_length=20,
        choices=SkillLevel.choices,
        default=SkillLevel.INTERMEDIATE,
        help_text=_('Niveau du cours')
    )
    
    duration_hours = models.FloatField(
        _('durée en heures'),
        default=0.0,
        help_text=_('Durée estimée en heures')
    )
    
    rating = models.FloatField(
        _('note moyenne'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)],
        help_text=_('Note moyenne des utilisateurs (0-5)')
    )
    
    price = models.DecimalField(
        _('prix'),
        max_digits=8,
        decimal_places=2,
        default=0.00,
        help_text=_('Prix de la formation')
    )
    
    is_free = models.BooleanField(
        _('formation gratuite'),
        default=False,
        help_text=_('La formation est accessible gratuitement')
    )
    
    certificate_offered = models.BooleanField(
        _('certificat offert'),
        default=False,
        help_text=_('Certificat de complétion disponible')
    )
    
    match_score = models.FloatField(
        _('score de correspondance'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Pourcentage de correspondance avec le besoin')
    )
    
    priority_score = models.FloatField(
        _('score de priorité'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text=_('Priorité de cette recommandation')
    )
    
    is_recommended = models.BooleanField(
        _('recommandé'),
        default=True,
        help_text=_('Marqué comme recommandation prioritaire')
    )
    
    created_at = models.DateTimeField(
        _('recommandation créée le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('recommandation mise à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('recommandation de formation')
        verbose_name_plural = _('recommandations de formation')
        ordering = ['-priority_score', '-match_score']
        unique_together = ['gap_analysis', 'skill_name', 'platform', 'course_url']

    def __str__(self):
        return f"{self.course_title} - {self.platform}"
    
    def get_affiliate_url(self):
        """Génère l'URL d'affiliation complète."""
        if self.affiliate_code:
            separator = '&' if '?' in self.course_url else '?'
            return f"{self.course_url}{separator}ref={self.affiliate_code}"
        return self.course_url


class LearningPath(models.Model):
    """
    Parcours d'apprentissage personnalisé.
    Séquence de formations pour atteindre un objectif.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('utilisateur'),
        related_name='learning_paths'
    )
    
    gap_analysis = models.ForeignKey(
        GapAnalysis,
        on_delete=models.CASCADE,
        verbose_name=_('analyse d\'écart'),
        related_name='learning_paths'
    )
    
    path_name = models.CharField(
        _('nom du parcours'),
        max_length=200,
        help_text=_('Nom descriptif du parcours d\'apprentissage')
    )
    
    description = models.TextField(
        _('description'),
        help_text=_('Description détaillée du parcours')
    )
    
    total_duration_hours = models.FloatField(
        _('durée totale'),
        default=0.0,
        help_text=_('Durée totale estimée en heures')
    )
    
    estimated_completion_months = models.FloatField(
        _('temps de complétion estimé'),
        default=0.0,
        help_text=_('Temps en mois pour complétion à rythme normal')
    )
    
    difficulty_progression = models.JSONField(
        _('progression de difficulté'),
        default=list,
        help_text=_('Évolution des niveaux de difficulté')
    )
    
    prerequisites = models.JSONField(
        _('prérequis'),
        default=list,
        help_text=_('Compétences requises avant de commencer')
    )
    
    learning_objectives = models.JSONField(
        _('objectifs d\'apprentissage'),
        default=list,
        help_text=_('Objectifs spécifiques du parcours')
    )
    
    is_active = models.BooleanField(
        _('parcours actif'),
        default=True,
        help_text=_('Parcours actuellement suivi par l\'utilisateur')
    )
    
    progress_percentage = models.FloatField(
        _('pourcentage de progression'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Progression actuelle dans le parcours')
    )
    
    created_at = models.DateTimeField(
        _('parcours créé le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('parcours mis à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('parcours d\'apprentissage')
        verbose_name_plural = _('parcours d\'apprentissage')
        ordering = ['-created_at']

    def __str__(self):
        return f"Path: {self.path_name} - {self.user.email}"
