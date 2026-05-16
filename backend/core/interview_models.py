"""
Modèles de simulation d'entretien OrientIA - Phase 3.
Transcription vocale temps réel avec feedback IA prédictif.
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


class InterviewType(models.TextChoices):
    """Types d'entretiens simulés."""
    TECHNICAL = 'TECHNICAL', _('Technique')
    BEHAVIORAL = 'BEHAVIORAL', _('Comportemental')
    SITUATIONAL = 'SITUATIONAL', _('Situational')
    CASE_STUDY = 'CASE_STUDY', _('Étude de cas')
    CULTURAL_FIT = 'CULTURAL_FIT', _('Adéquation culturelle')


class InterviewTemplate(models.Model):
    """
    Template d'entretien avec questions pré-définies.
    Base pour les simulations adaptatives.
    """
    
    job_title = models.CharField(
        _('titre du poste'),
        max_length=200,
        help_text=_('Poste cible pour cet entretien')
    )
    
    job_category = models.CharField(
        _('catégorie du poste'),
        max_length=100,
        help_text=_('Secteur d\'activité')
    )
    
    difficulty_level = models.IntegerField(
        _('niveau de difficulté'),
        default=3,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text=_('1: Junior, 5: Expert')
    )
    
    interview_type = models.CharField(
        _('type d\'entretien'),
        max_length=20,
        choices=InterviewType.choices,
        default=InterviewType.TECHNICAL,
        help_text=_('Type principal d\'entretien')
    )
    
    estimated_duration = models.IntegerField(
        _('durée estimée'),
        default=30,
        help_text=_('Durée en minutes')
    )
    
    description = models.TextField(
        _('description'),
        help_text=_('Description du poste et des attentes')
    )
    
    required_skills = models.JSONField(
        _('compétences requises'),
        default=dict,
        help_text=_('Compétences techniques et comportementales requises')
    )
    
    evaluation_criteria = models.JSONField(
        _('critères d\'évaluation'),
        default=dict,
        help_text=_('Critères spécifiques pour évaluer les réponses')
    )
    
    is_active = models.BooleanField(
        _('template actif'),
        default=True,
        help_text=_('Template disponible pour les simulations')
    )
    
    created_at = models.DateTimeField(
        _('créé le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('mis à jour le'),
        auto_now=True
    )

    class Meta:
        verbose_name = _('template d\'entretien')
        verbose_name_plural = _('templates d\'entretiens')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.job_title} - {self.get_interview_type_display()}"


class InterviewQuestion(models.Model):
    """
    Question d'entretien avec feedback IA.
    Questions adaptatives basées sur les performances.
    """
    
    template = models.ForeignKey(
        InterviewTemplate,
        on_delete=models.CASCADE,
        verbose_name=_('template'),
        related_name='questions'
    )
    
    question_text = models.TextField(
        _('texte de la question'),
        help_text=_('Question posée au candidat')
    )
    
    question_type = models.CharField(
        _('type de question'),
        max_length=20,
        choices=[
            ('OPEN', _('Ouverte')),
            ('MULTIPLE', _('À choix multiples')),
            ('CODE', _('Code/Technique')),
            ('SCENARIO', _('Scénario'))
        ],
        default='OPEN',
        help_text=_('Format de la question')
    )
    
    expected_keywords = models.JSONField(
        _('mots-clés attendus'),
        default=list,
        help_text=_('Mots-clés que l\'IA doit détecter dans la réponse')
    )
    
    ideal_answer = models.TextField(
        _('réponse idéale'),
        blank=True,
        help_text=_('Exemple de réponse excellente')
    )
    
    max_response_time = models.IntegerField(
        _('temps de réponse max'),
        default=120,
        help_text=_('Temps maximum en secondes')
    )
    
    difficulty_score = models.FloatField(
        _('score de difficulté'),
        default=3.0,
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text=_('Difficulté de la question pour l\'IA')
    )
    
    follow_up_questions = models.JSONField(
        _('questions de suivi'),
        default=list,
        help_text=_('Questions possibles si réponse insuffisante')
    )
    
    is_adaptive = models.BooleanField(
        _('question adaptative'),
        default=True,
        help_text=_('La question s\'adapte selon les réponses précédentes')
    )
    
    order_index = models.IntegerField(
        _('ordre'),
        default=0,
        help_text=_('Ordre dans l\'entretien')
    )
    
    created_at = models.DateTimeField(
        _('créée le'),
        auto_now_add=True
    )

    class Meta:
        verbose_name = _('question d\'entretien')
        verbose_name_plural = _('questions d\'entretien')
        ordering = ['order_index', 'id']
        unique_together = ['template', 'order_index']

    def __str__(self):
        return f"Q{self.order_index}: {self.question_text[:50]}..."


class InterviewSession(models.Model):
    """
    Session d'entretien simulé avec transcription vocale.
    Suit la performance en temps réel.
    """
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('utilisateur'),
        related_name='interview_sessions'
    )
    
    template = models.ForeignKey(
        InterviewTemplate,
        on_delete=models.CASCADE,
        verbose_name=_('template'),
        related_name='sessions'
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
    
    current_question_index = models.IntegerField(
        _('index de la question actuelle'),
        default=0,
        help_text=_('Position dans la séquence de questions')
    )
    
    total_questions = models.IntegerField(
        _('nombre total de questions'),
        default=0,
        help_text=_('Nombre de questions dans l\'entretien')
    )
    
    is_completed = models.BooleanField(
        _('entretien complété'),
        default=False,
        help_text=_('L\'entretien a été terminé')
    )
    
    audio_duration = models.FloatField(
        _('durée audio totale'),
        default=0.0,
        help_text=_('Durée totale des enregistrements en secondes')
    )
    
    transcription_text = models.TextField(
        _('transcription complète'),
        blank=True,
        help_text=_('Transcription complète de l\'entretien')
    )
    
    overall_score = models.FloatField(
        _('score global'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Score global de 0 à 100')
    )
    
    confidence_level = models.FloatField(
        _('niveau de confiance'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text=_('Confiance de l\'IA dans l\'évaluation')
    )

    class Meta:
        verbose_name = _('session d\'entretien')
        verbose_name_plural = _('sessions d\'entretien')
        ordering = ['-start_time']

    def __str__(self):
        return f"Session {self.session_id[:8]}... - {self.user.email}"
    
    def duration_minutes(self):
        """Calcule la durée en minutes."""
        if self.end_time and self.start_time:
            delta = self.end_time - self.start_time
            return delta.total_seconds() / 60
        return None
    
    def completion_percentage(self):
        """Calcule le pourcentage de complétion."""
        if self.total_questions == 0:
            return 0.0
        return (self.current_question_index / self.total_questions) * 100


class InterviewResponse(models.Model):
    """
    Réponse d'entretien avec transcription et feedback IA.
    Analyse en temps réel de la performance.
    """
    
    session = models.ForeignKey(
        InterviewSession,
        on_delete=models.CASCADE,
        verbose_name=_('session'),
        related_name='responses'
    )
    
    question = models.ForeignKey(
        InterviewQuestion,
        on_delete=models.CASCADE,
        verbose_name=_('question')
    )
    
    salary_min = models.DecimalField(
        _('salaire minimum'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Salaire annuel minimum')
    )
    
    salary_max = models.DecimalField(
        _('salaire maximum'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Salaire annuel maximum')
    )
    
    audio_file = models.FileField(
        _('fichier audio'),
        upload_to='interview_audio/%Y/%m/',
        null=True,
        blank=True,
        help_text=_('Enregistrement audio de la réponse')
    )
    
    transcription = models.TextField(
        _('transcription'),
        blank=True,
        help_text=_('Transcription automatique via Whisper')
    )
    
    response_time = models.FloatField(
        _('temps de réponse'),
        help_text=_('Temps de réponse en secondes')
    )
    
    confidence_score = models.FloatField(
        _('score de confiance'),
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text=_('Confiance de Whisper dans la transcription')
    )
    
    importance_weight = models.FloatField(
        _('poids d\'importance'),
        default=1.0,
        validators=[MinValueValidator(0.1), MaxValueValidator(5.0)],
        help_text=_('Importance relative (0.1=mineur, 5.0=critique)')
    )
    
    content_score = models.FloatField(
        _('score de contenu'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Évaluation du contenu par IA')
    )
    
    clarity_score = models.FloatField(
        _('score de clarté'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Évaluation de la clarté de la réponse')
    )
    
    relevance_score = models.FloatField(
        _('score de pertinence'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Pertinence par rapport à la question')
    )
    
    keyword_detection = models.JSONField(
        _('détection de mots-clés'),
        default=dict,
        help_text=_('Mots-clés détectés dans la réponse')
    )
    
    feedback_text = models.TextField(
        _('feedback IA'),
        blank=True,
        help_text=_('Feedback généré par l\'IA')
    )
    
    improvement_suggestions = models.JSONField(
        _('suggestions d\'amélioration'),
        default=list,
        help_text=_('Suggestions concrètes pour améliorer')
    )
    
    is_sufficient = models.BooleanField(
        _('réponse suffisante'),
        default=False,
        help_text=_('La réponse satisfait les critères minimum')
    )
    
    created_at = models.DateTimeField(
        _('réponse le'),
        auto_now_add=True
    )

    class Meta:
        verbose_name = _('réponse d\'entretien')
        verbose_name_plural = _('réponses d\'entretien')
        ordering = ['created_at']
        unique_together = ['session', 'question']

    def __str__(self):
        return f"Réponse {self.question.order_index} - {self.session.session_id[:8]}..."


class InterviewFeedback(models.Model):
    """
    Feedback détaillé de l'entretien avec IA prédictive.
    Analyse complète et recommandations.
    """
    
    session = models.OneToOneField(
        InterviewSession,
        on_delete=models.CASCADE,
        verbose_name=_('session'),
        related_name='detailed_feedback'
    )
    
    communication_score = models.FloatField(
        _('score de communication'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Qualité de la communication orale')
    )
    
    technical_accuracy = models.FloatField(
        _('précision technique'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Exactitude des réponses techniques')
    )
    
    problem_solving_score = models.FloatField(
        _('score de résolution de problèmes'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Capacité à résoudre les problèmes posés')
    )
    
    cultural_fit_score = models.FloatField(
        _('score d\'adéquation culturelle'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Compatibilité avec la culture d\'entreprise')
    )
    
    strength_areas = models.JSONField(
        _('domaines de force'),
        default=list,
        help_text=_('Compétences et domaines où le candidat excelle')
    )
    
    improvement_areas = models.JSONField(
        _('domaines d\'amélioration'),
        default=list,
        help_text=_('Axes d\'amélioration prioritaires')
    )
    
    next_interview_tips = models.JSONField(
        _('conseils prochain entretien'),
        default=list,
        help_text=_('Conseils spécifiques pour le prochain entretien réel')
    )
    
    recommended_preparation = models.JSONField(
        _('préparation recommandée'),
        default=dict,
        help_text=_('Sujets à reviser avant l\'entretien suivant')
    )
    
    interview_difficulty_rating = models.CharField(
        _('notation de difficulté'),
        max_length=20,
        choices=[
            ('VERY_EASY', _('Très facile')),
            ('EASY', _('Facile')),
            ('MODERATE', _('Modérée')),
            ('HARD', _('Difficile')),
            ('VERY_HARD', _('Très difficile'))
        ],
        blank=True,
        help_text=_('Perception de la difficulté par le candidat')
    )
    
    overall_feedback = models.TextField(
        _('feedback global'),
        help_text=_('Synthèse complète de la performance')
    )
    
    created_at = models.DateTimeField(
        _('feedback créé le'),
        auto_now_add=True
    )

    class Meta:
        verbose_name = _('feedback d\'entretien')
        verbose_name_plural = _('feedbacks d\'entretien')

    def __str__(self):
        return f"Feedback - {self.session.session_id[:8]}..."
