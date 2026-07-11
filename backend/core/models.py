"""
Modèles de données OrientIA — utilisateurs, profils, compétences, emplois, recommandations.
Conformité : utilisateur personnalisé, embeddings pgvector pour le matching sémantique.
"""
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

if getattr(settings, 'USE_PGVECTOR', False):
    from pgvector.django import VectorField as EmbeddingField
else:
    class EmbeddingField(models.JSONField):
        """Fallback local : embeddings stockés en JSON quand pgvector n'est pas disponible."""

        def __init__(self, *args, **kwargs):
            kwargs.pop('dimensions', None)
            super().__init__(*args, **kwargs)


class User(AbstractUser):
    """
    Utilisateur applicatif : authentification par e-mail, type Standard ou Premium.
    """

    class UserType(models.TextChoices):
        STANDARD = 'STANDARD', _('Standard')
        PREMIUM = 'PREMIUM', _('Premium')

    email = models.EmailField(_('adresse e-mail'), unique=True)
    user_type = models.CharField(
        _("type d'utilisateur"),
        max_length=20,
        choices=UserType.choices,
        default=UserType.STANDARD,
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = _('utilisateur')
        verbose_name_plural = _('utilisateurs')
        ordering = ['-date_joined']

    def __str__(self):
        return self.email


class Profile(models.Model):
    """
    Profil métier : CV, biographie, score de préparation, embedding agrégé du profil (matching).
    """

    class AnalysisStatus(models.TextChoices):
        NOT_STARTED = 'NOT_STARTED', _('Non démarré')
        PROCESSING = 'PROCESSING', _('Analyse en cours')
        COMPLETED = 'COMPLETED', _('Terminé')
        FAILED = 'FAILED', _('Échec')

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name=_('utilisateur'),
    )
    cv = models.FileField(
        _('curriculum vitae'),
        upload_to='cvs/%Y/%m/',
        blank=True,
        null=True,
    )
    biography = models.TextField(_('biographie / synthèse'), blank=True)
    preparation_score = models.FloatField(
        _('score de préparation'),
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_("Score sur 100, issu de l'analyse NLP du CV."),
    )
    profile_embedding = EmbeddingField(
        dimensions=settings.EMBEDDING_DIMENSION,
        null=True,
        blank=True,
        help_text=_('Vecteur dense du profil pour similarité cosinus avec les fiches métiers.'),
    )
    analysis_status = models.CharField(
        _("statut d'analyse CV"),
        max_length=20,
        choices=AnalysisStatus.choices,
        default=AnalysisStatus.NOT_STARTED,
    )
    analysis_error = models.TextField(_("erreur d'analyse"), blank=True)
    nlp_metadata = models.JSONField(
        _('métadonnées NLP'),
        default=dict,
        blank=True,
        help_text=_('Diplômes, expérience, notes NER, etc.'),
    )
    updated_at = models.DateTimeField(_('mis à jour le'), auto_now=True)

    class Meta:
        verbose_name = _('profil')
        verbose_name_plural = _('profils')

    def __str__(self):
        return f'Profil de {self.user.email}'


class Skill(models.Model):
    """
    Compétence référencée ou extraite du CV : nom + niveau + embedding pour recherche / filtrage avancé.
    """

    LEVEL_CHOICES = [
        (1, 'Débutant'),
        (2, 'Basique'),
        (3, 'Intermédiaire'),
        (4, 'Avancé'),
        (5, 'Expert'),
    ]

    profile = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='skills',
        verbose_name=_('profil'),
        null=True,
        blank=True,
        help_text=_("Renseigne pour les competences extraites d'un CV ; vide pour le referentiel global."),
    )
    name = models.CharField(_('nom de la compétence'), max_length=255)
    level = models.IntegerField(
        _('niveau (1-5)'),
        default=3,
        choices=LEVEL_CHOICES,
        help_text=_('Auto-évaluation : 1=Débutant, 3=Intermédiaire, 5=Expert'),
    )
    embedding = EmbeddingField(
        dimensions=settings.EMBEDDING_DIMENSION,
        null=True,
        blank=True,
        help_text=_('Représentation vectorielle (pgvector).'),
    )

    class Meta:
        verbose_name = _('compétence')
        verbose_name_plural = _('compétences')
        ordering = ['name']

    def __str__(self):
        return self.name


class Job(models.Model):
    """
    Fiche métier / offre type : texte descriptif + embedding pour similarité avec le profil.
    Couverture sectorielle nationale (CI) : agrobusiness, logistique, finance, etc.
    """

    title = models.CharField(_('intitulé'), max_length=255)
    description = models.TextField(_('description'))
    company = models.CharField(_('entreprise / structure'), max_length=255)
    sector = models.CharField(
        _('secteur'),
        max_length=120,
        blank=True,
        help_text=_('Ex. : Agrobusiness, Logistique, Finance, BTP, Marketing numérique…'),
    )
    embedding = EmbeddingField(
        dimensions=settings.EMBEDDING_DIMENSION,
        null=True,
        blank=True,
        help_text=_('Vecteur du poste pour distance cosinus avec profile_embedding.'),
    )
    required_skills = models.JSONField(
        _('compétences attendues'),
        default=list,
        blank=True,
        help_text=_("Liste de libelles pour l'analyse d'ecart (skill gap) et le marche."),
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('métier / offre')
        verbose_name_plural = _('métiers / offres')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} — {self.company}'


class Recommendation(models.Model):
    """
    Lien utilisateur ↔ métier avec score de matching (persisté après calcul de similarité).
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recommendations',
        verbose_name=_('utilisateur'),
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='recommendations',
        verbose_name=_('métier'),
    )
    matching_score = models.FloatField(
        _('score de matching'),
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text=_('Score 0–100 (similarité cosinus transformée).'),
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('recommandation')
        verbose_name_plural = _('recommandations')
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'job'],
                name='uniq_recommendation_user_job',
            ),
        ]
        ordering = ['-matching_score', '-created_at']

    def __str__(self):
        return f'{self.user.email} → {self.job.title} ({self.matching_score:.1f})'


class CoachMessage(models.Model):
    """
    Message du fil de discussion avec le coach IA (simulation d'entretien / conseils carrière).
    """

    class Role(models.TextChoices):
        USER = 'user', _('Utilisateur')
        ASSISTANT = 'assistant', _('Coach IA')

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='coach_messages',
        verbose_name=_('utilisateur'),
    )
    role = models.CharField(_('rôle'), max_length=20, choices=Role.choices)
    content = models.TextField(_('contenu'))
    created_at = models.DateTimeField(_('créé le'), auto_now_add=True)

    class Meta:
        verbose_name = _('message coach')
        verbose_name_plural = _('messages coach')
        ordering = ['created_at']

    def __str__(self):
        return f'{self.role} ({self.user.email}) : {self.content[:40]}…'


class Role(models.Model):
    """
    Rôle RBAC applicatif (complémentaire aux groupes Django).
    Codes typiques : candidate, recruiter, admin.
    """

    code = models.SlugField(_('code'), max_length=32, unique=True)
    label = models.CharField(_('libellé'), max_length=64)

    class Meta:
        verbose_name = _('rôle')
        verbose_name_plural = _('rôles')

    def __str__(self):
        return self.label


class UserRole(models.Model):
    """Attribution d'un rôle RBAC à un utilisateur."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='user_roles',
        verbose_name=_('utilisateur'),
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='user_roles',
        verbose_name=_('rôle'),
    )
    assigned_at = models.DateTimeField(_('assigné le'), auto_now_add=True)

    class Meta:
        verbose_name = _('attribution de rôle')
        verbose_name_plural = _('attributions de rôles')
        constraints = [
            models.UniqueConstraint(fields=['user', 'role'], name='uniq_user_rbac_role'),
        ]

    def __str__(self):
        return f'{self.user.email} → {self.role.code}'


class OnboardingProgress(models.Model):
    """
    Wizard d'onboarding (6 étapes) : identité, académique, CV/NLP, soft skills (20Q), RIASEC, synthèse.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='onboarding',
        verbose_name=_('utilisateur'),
    )
    current_step = models.PositiveSmallIntegerField(_('étape courante'), default=1)
    completed = models.BooleanField(_('terminé'), default=False)
    identity = models.JSONField(_('identité & démographie'), default=dict, blank=True)
    academic = models.JSONField(_('parcours académique'), default=dict, blank=True)
    soft_skills = models.JSONField(_('soft skills (20 questions)'), default=dict, blank=True)
    riasec = models.JSONField(_('scores RIASEC'), default=dict, blank=True)
    summary = models.JSONField(_('synthèse finale'), default=dict, blank=True)
    completed_at = models.DateTimeField(_('complété le'), null=True, blank=True)
    updated_at = models.DateTimeField(_('mis à jour le'), auto_now=True)

    class Meta:
        verbose_name = _('progression onboarding')
        verbose_name_plural = _('progressions onboarding')

    def __str__(self):
        return f'Onboarding {self.user.email} (étape {self.current_step})'


class JobApplication(models.Model):
    """
    Suivi type Kanban des candidatures (offre liée ou candidature spontanée).
    """

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', _('Brouillon')
        APPLIED = 'APPLIED', _('Candidature envoyée')
        SCREENING = 'SCREENING', _('Présélection')
        INTERVIEW = 'INTERVIEW', _('Entretien')
        OFFER = 'OFFER', _('Offre / accord')
        REJECTED = 'REJECTED', _('Refus')
        WITHDRAWN = 'WITHDRAWN', _('Retirée')

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='job_applications',
        verbose_name=_('utilisateur'),
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications',
        null=True,
        blank=True,
        verbose_name=_('offre'),
        help_text=_('Vide si candidature spontanée.'),
    )
    title = models.CharField(_('intitulé du poste'), max_length=255)
    company_name = models.CharField(_('entreprise'), max_length=255)
    status = models.CharField(
        _('statut Kanban'),
        max_length=20,
        choices=Status.choices,
        default=Status.APPLIED,
    )
    kanban_order = models.PositiveIntegerField(_('ordre dans la colonne'), default=0)
    notes = models.TextField(_('notes'), blank=True)
    source_url = models.URLField(_('lien source'), blank=True)
    applied_at = models.DateTimeField(_('date de candidature'), null=True, blank=True)
    updated_at = models.DateTimeField(_('mis à jour le'), auto_now=True)

    class Meta:
        verbose_name = _('candidature')
        verbose_name_plural = _('candidatures')
        ordering = ['status', 'kanban_order', '-updated_at']

    def __str__(self):
        return f'{self.title} @ {self.company_name} ({self.get_status_display()})'
