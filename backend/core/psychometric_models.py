"""
Modèles psychométriques OrientIA - RIASEC+ avec IA adaptative.
Évaluation de personnalité professionnelle avec questions dynamiques.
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


class RIASECDimension(models.TextChoices):
    """Dimensions du modèle Holland (RIASEC) avec scores adaptatifs."""
    REALISTIC = 'R', _('Réaliste')
    INVESTIGATIVE = 'I', _('Investigatif')
    ARTISTIC = 'A', _('Artistique')
    SOCIAL = 'S', _('Social')
    ENTERPRISING = 'E', _('Entrepreneur')
    CONVENTIONAL = 'C', _('Conventionnel')


class PsychometricQuestion(models.Model):
    """
    Question psychométrique avec IA adaptative.
    Questions dynamiques basées sur le profil RIASEC.
    """
    
    dimension = models.CharField(
        _('dimension RIASEC'),
        max_length=1,
        choices=RIASECDimension.choices,
        help_text=_('Dimension principale mesurée')
    )
    
    question_text = models.TextField(
        _('texte de la question'),
        help_text=_('Question présentée à l\'utilisateur')
    )
    
    difficulty_level = models.IntegerField(
        _('niveau de difficulté'),
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text=_('1: Très simple, 5: Très complexe')
    )
    
    adaptive_weight = models.FloatField(
        _('poids adaptatif'),
        default=1.0,
        help_text=_('P utilisé par l\'IA pour adapter la séquence')
    )
    
    response_time_avg = models.FloatField(
        _('temps de réponse moyen'),
        default=30.0,
        help_text=_('Temps moyen de réponse en secondes')
    )
    
    is_active = models.BooleanField(
        _('question active'),
        default=True,
        help_text=_('Question utilisée dans les évaluations')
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
        verbose_name = _('question psychométrique')
        verbose_name_plural = _('questions psychométriques')
        ordering = ['dimension', 'difficulty_level']

    def __str__(self):
        return f"{self.get_dimension_display()} - {self.question_text[:50]}..."


class PsychometricResponse(models.Model):
    """
    Réponse utilisateur avec tracking adaptatif.
    Stocke les réponses pour l'IA adaptative.
    """
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('utilisateur'),
        related_name='psychometric_responses'
    )
    
    question = models.ForeignKey(
        PsychometricQuestion,
        on_delete=models.CASCADE,
        verbose_name=_('question')
    )
    
    response_value = models.IntegerField(
        _('valeur de réponse'),
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text=_('1: Pas du tout d\'accord, 5: Totalement d\'accord')
    )
    
    response_time = models.FloatField(
        _('temps de réponse'),
        help_text=_('Temps de réponse en secondes')
    )
    
    confidence_score = models.FloatField(
        _('score de confiance'),
        default=0.5,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text=_('Confiance de l\'IA dans cette réponse')
    )
    
    session_id = models.CharField(
        _('identifiant de session'),
        max_length=64,
        help_text=_('Session d\'évaluation unique')
    )
    
    created_at = models.DateTimeField(
        _('réponse le'),
        auto_now_add=True
    )

    class Meta:
        verbose_name = _('réponse psychométrique')
        verbose_name_plural = _('réponses psychométriques')
        unique_together = ['user', 'question', 'session_id']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.question.dimension}"


class PsychometricProfile(models.Model):
    """
    Profil RIASEC+ avec IA adaptative.
    Résultat final de l'évaluation psychométrique.
    """
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('utilisateur'),
        related_name='psychometric_profile'
    )
    
    realistic_score = models.FloatField(
        _('score Réaliste'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    
    investigative_score = models.FloatField(
        _('score Investigatif'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    
    artistic_score = models.FloatField(
        _('score Artistique'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    
    social_score = models.FloatField(
        _('score Social'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    
    enterprising_score = models.FloatField(
        _('score Entrepreneur'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    
    conventional_score = models.FloatField(
        _('score Conventionnel'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    
    primary_dimension = models.CharField(
        _('dimension primaire'),
        max_length=1,
        choices=RIASECDimension.choices,
        help_text=_('Dimension dominante du profil')
    )
    
    secondary_dimension = models.CharField(
        _('dimension secondaire'),
        max_length=1,
        choices=RIASECDimension.choices,
        blank=True,
        help_text=_('Deuxième dimension dominante')
    )
    
    completion_time = models.FloatField(
        _('temps de complétion'),
        help_text=_('Temps total de l\'évaluation en minutes')
    )
    
    adaptive_efficiency = models.FloatField(
        _('efficacité adaptative'),
        default=1.0,
        help_text=_('Ratio temps/réponses optimisé par l\'IA')
    )
    
    confidence_rating = models.FloatField(
        _('note de confiance globale'),
        default=0.9,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text=_('Confidence de l\'IA dans le profil généré')
    )
    
    embedding = EmbeddingField(
        _('embedding du profil'),
        dimensions=settings.EMBEDDING_DIMENSION,
        null=True,
        blank=True,
        help_text=_('Vectorisation du profil pour matching sémantique')
    )
    
    created_at = models.DateTimeField(
        _('profil créé le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('profil mis à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('profil psychométrique')
        verbose_name_plural = _('profils psychométriques')

    def __str__(self):
        return f"Profil RIASEC+ de {self.user.email}"
    
    def get_top_dimensions(self, limit=2):
        """Retourne les dimensions dominantes avec scores."""
        dimensions = [
            ('R', self.realistic_score, _('Réaliste')),
            ('I', self.investigative_score, _('Investigatif')),
            ('A', self.artistic_score, _('Artistique')),
            ('S', self.social_score, _('Social')),
            ('E', self.enterprising_score, _('Entrepreneur')),
            ('C', self.conventional_score, _('Conventionnel')),
        ]
        return sorted(dimensions, key=lambda x: x[1], reverse=True)[:limit]
    
    def calculate_career_match_score(self, job_embedding):
        """Calcule le score de matching avec un métier."""
        if not self.embedding or not job_embedding:
            return 0.0
        
        # Similarité cosinus simplifiée
        dot_product = sum(a * b for a, b in zip(self.embedding, job_embedding))
        norm_a = sum(a * a for a in self.embedding) ** 0.5
        norm_b = sum(b * b for b in job_embedding) ** 0.5
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return dot_product / (norm_a * norm_b)


class AdaptiveSession(models.Model):
    """
    Session d'évaluation adaptative.
    Suit l'évolution et l'efficacité de l'IA.
    """
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('utilisateur'),
        related_name='adaptive_sessions'
    )
    
    session_id = models.CharField(
        _('identifiant de session'),
        max_length=64,
        unique=True,
        help_text=_('UUID unique pour la session')
    )
    
    start_time = models.DateTimeField(
        _('heure de début'),
        auto_now_add=True
    )
    
    end_time = models.DateTimeField(
        _('heure de fin'),
        null=True,
        blank=True
    )
    
    questions_asked = models.IntegerField(
        _('questions posées'),
        default=0,
        help_text=_('Nombre total de questions posées')
    )
    
    adaptive_adjustments = models.IntegerField(
        _('ajustements adaptatifs'),
        default=0,
        help_text=_('Nombre de fois où l\'IA a adapté les questions')
    )
    
    efficiency_score = models.FloatField(
        _('score d\'efficacité'),
        default=1.0,
        help_text=_('Efficacité de l\'adaptation (temps/questions)')
    )
    
    is_completed = models.BooleanField(
        _('session complétée'),
        default=False
    )
    
    final_confidence = models.FloatField(
        _('confiance finale'),
        null=True,
        blank=True,
        help_text=_('Confiance finale dans le profil généré')
    )

    class Meta:
        verbose_name = _('session adaptative')
        verbose_name_plural = _('sessions adaptatives')
        ordering = ['-start_time']

    def __str__(self):
        return f"Session {self.session_id[:8]}... - {self.user.email}"
    
    def duration_minutes(self):
        """Calcule la durée en minutes."""
        if self.end_time and self.start_time:
            delta = self.end_time - self.start_time
            return delta.total_seconds() / 60
        return None
