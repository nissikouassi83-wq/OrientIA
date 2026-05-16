"""
Admin Django complet pour OrientIA - Modules Ultra-Performance
Configuration de tous les modèles pour l'interface d'administration
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.db.models import Count

# Import des modèles principaux
from core.models import (
    CoachMessage, Job, JobApplication, OnboardingProgress,
    Profile, Recommendation, Role, Skill, User, UserRole
)

# Import des modèles Ultra-Performance
try:
    from core.psychometric_models import (
        PsychometricQuestion, PsychometricResponse, 
        PsychometricProfile, AdaptiveSession
    )
    PSYCHOMETRIC_MODELS_AVAILABLE = True
except ImportError:
    PSYCHOMETRIC_MODELS_AVAILABLE = False

try:
    from core.interview_models import (
        InterviewTemplate, InterviewQuestion, InterviewSession,
        InterviewResponse, InterviewFeedback
    )
    INTERVIEW_MODELS_AVAILABLE = True
except ImportError:
    INTERVIEW_MODELS_AVAILABLE = False

try:
    from core.gap_analysis_models import (
        UserProfileSkill, JobSkillRequirement, GapAnalysis,
        TrainingRecommendation, LearningPath
    )
    GAP_ANALYSIS_MODELS_AVAILABLE = True
except ImportError:
    GAP_ANALYSIS_MODELS_AVAILABLE = False

try:
    from core.marketplace_models import (
        PartnerCompany, JobPosting, CandidateSearch,
        CandidateMatch, SchoolPartnership
    )
    MARKETPLACE_MODELS_AVAILABLE = True
except ImportError:
    MARKETPLACE_MODELS_AVAILABLE = False


# Configuration de l'interface admin
admin.site.header = 'OrientIA Administration'
admin.site.title = 'OrientIA'
admin.site.index_title = 'Administration OrientIA'


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ('email',)
    list_display = ('email', 'username', 'user_type', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('user_type', 'is_staff', 'is_active', 'date_joined')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        (_('Informations personnelles'), {'fields': ('first_name', 'last_name', 'user_type')}),
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Dates'), {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2', 'user_type'),
        }),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'analysis_status', 'preparation_score', 'updated_at')
    list_filter = ('analysis_status', 'created_at')
    search_fields = ('user__email', 'biography')
    raw_id_fields = ('user',)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'profile', 'level')
    list_filter = ('level', 'profile')
    search_fields = ('name',)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'sector', 'created_at')
    search_fields = ('title', 'company', 'sector')
    list_filter = ('sector', 'created_at')


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('code', 'label')
    search_fields = ('code', 'label')


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'assigned_at')
    raw_id_fields = ('user', 'role')
    list_filter = ('assigned_at',)


@admin.register(OnboardingProgress)
class OnboardingProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'current_step', 'completed', 'updated_at')
    raw_id_fields = ('user',)
    list_filter = ('completed', 'current_step')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('title', 'company_name', 'user', 'status', 'updated_at')
    list_filter = ('status', 'created_at')
    raw_id_fields = ('user', 'job')
    search_fields = ('title', 'company_name', 'user__email')


@admin.register(CoachMessage)
class CoachMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'created_at', 'apercu')
    list_filter = ('role', 'created_at')
    search_fields = ('content', 'user__email')
    raw_id_fields = ('user',)

    @admin.display(description='Aperçu')
    def apercu(self, obj):
        return (obj.content[:60] + '…') if len(obj.content) > 60 else obj.content


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'matching_score', 'created_at')
    list_filter = ('created_at',)
    raw_id_fields = ('user', 'job')


# === MODULES ULTRA-PERFORMANCE ===

# Psychometric Models
if PSYCHOMETRIC_MODELS_AVAILABLE:
    @admin.register(PsychometricQuestion)
    class PsychometricQuestionAdmin(admin.ModelAdmin):
        list_display = ('question_text', 'dimension', 'difficulty_level', 'is_active')
        list_filter = ('dimension', 'difficulty_level', 'is_active')
        search_fields = ('question_text', 'dimension')

    @admin.register(PsychometricResponse)
    class PsychometricResponseAdmin(admin.ModelAdmin):
        list_display = ('user', 'question', 'response_value', 'created_at')
        list_filter = ('created_at', 'question__dimension')
        raw_id_fields = ('user', 'question')
        search_fields = ('user__email', 'question__question_text')

    @admin.register(PsychometricProfile)
    class PsychometricProfileAdmin(admin.ModelAdmin):
        list_display = ('user', 'primary_dimension', 'secondary_dimension', 'confidence_score', 'created_at')
        list_filter = ('primary_dimension', 'secondary_dimension', 'created_at')
        raw_id_fields = ('user',)
        search_fields = ('user__email',)

    @admin.register(AdaptiveSession)
    class AdaptiveSessionAdmin(admin.ModelAdmin):
        list_display = ('session_id', 'user', 'is_completed', 'created_at', 'completed_at')
        list_filter = ('is_completed', 'created_at')
        raw_id_fields = ('user',)
        search_fields = ('session_id', 'user__email')


# Interview Models
if INTERVIEW_MODELS_AVAILABLE:
    @admin.register(InterviewTemplate)
    class InterviewTemplateAdmin(admin.ModelAdmin):
        list_display = ('title', 'job_category', 'difficulty_level', 'duration_minutes', 'is_active')
        list_filter = ('job_category', 'difficulty_level', 'is_active')
        search_fields = ('title', 'job_category', 'description')

    @admin.register(InterviewQuestion)
    class InterviewQuestionAdmin(admin.ModelAdmin):
        list_display = ('question_text', 'template', 'question_type', 'difficulty_level')
        list_filter = ('question_type', 'difficulty_level', 'template__job_category')
        raw_id_fields = ('template',)
        search_fields = ('question_text', 'template__title')

    @admin.register(InterviewSession)
    class InterviewSessionAdmin(admin.ModelAdmin):
        list_display = ('session_id', 'user', 'template', 'status', 'start_time')
        list_filter = ('status', 'start_time', 'template__job_category')
        raw_id_fields = ('user', 'template')
        search_fields = ('session_id', 'user__email')

    @admin.register(InterviewResponse)
    class InterviewResponseAdmin(admin.ModelAdmin):
        list_display = ('session', 'question', 'response_type', 'created_at')
        list_filter = ('response_type', 'created_at')
        raw_id_fields = ('session', 'question')
        search_fields = ('session__session_id', 'question__question_text')

    @admin.register(InterviewFeedback)
    class InterviewFeedbackAdmin(admin.ModelAdmin):
        list_display = ('session', 'overall_score', 'confidence_level', 'created_at')
        list_filter = ('created_at',)
        raw_id_fields = ('session',)
        search_fields = ('session__session_id',)


# Gap Analysis Models
if GAP_ANALYSIS_MODELS_AVAILABLE:
    @admin.register(UserProfileSkill)
    class UserProfileSkillAdmin(admin.ModelAdmin):
        list_display = ('user', 'skill_name', 'current_level', 'target_level', 'years_experience')
        list_filter = ('current_level', 'target_level')
        raw_id_fields = ('user',)
        search_fields = ('skill_name', 'user__email')

    @admin.register(JobSkillRequirement)
    class JobSkillRequirementAdmin(admin.ModelAdmin):
        list_display = ('job_title', 'skill_name', 'required_level', 'importance_weight', 'is_mandatory')
        list_filter = ('required_level', 'is_mandatory')
        search_fields = ('job_title', 'skill_name')

    @admin.register(GapAnalysis)
    class GapAnalysisAdmin(admin.ModelAdmin):
        list_display = ('user', 'target_job', 'overall_match_score', 'created_at')
        list_filter = ('created_at',)
        raw_id_fields = ('user', 'target_job')
        search_fields = ('user__email', 'target_job__job_title')

    @admin.register(TrainingRecommendation)
    class TrainingRecommendationAdmin(admin.ModelAdmin):
        list_display = ('title', 'provider', 'rating', 'price', 'is_recommended')
        list_filter = ('is_recommended', 'provider')
        search_fields = ('title', 'provider')

    @admin.register(LearningPath)
    class LearningPathAdmin(admin.ModelAdmin):
        list_display = ('user', 'title', 'progress_percentage', 'is_active', 'created_at')
        list_filter = ('is_active', 'created_at')
        raw_id_fields = ('user',)
        search_fields = ('title', 'user__email')


# Marketplace Models
if MARKETPLACE_MODELS_AVAILABLE:
    @admin.register(PartnerCompany)
    class PartnerCompanyAdmin(admin.ModelAdmin):
        list_display = ('name', 'industry', 'headquarters_location', 'is_verified', 'subscription_plan')
        list_filter = ('is_verified', 'subscription_plan', 'industry')
        search_fields = ('name', 'industry', 'headquarters_location')

    @admin.register(JobPosting)
    class JobPostingAdmin(admin.ModelAdmin):
        list_display = ('title', 'company', 'location', 'salary_range', 'is_active')
        list_filter = ('is_active', 'location', 'company__industry')
        raw_id_fields = ('company',)
        search_fields = ('title', 'company__name')

    @admin.register(CandidateSearch)
    class CandidateSearchAdmin(admin.ModelAdmin):
        list_display = ('company', 'search_criteria', 'created_at', 'results_count')
        list_filter = ('created_at', 'company__industry')
        raw_id_fields = ('company',)
        search_fields = ('company__name', 'search_criteria')

    @admin.register(CandidateMatch)
    class CandidateMatchAdmin(admin.ModelAdmin):
        list_display = ('candidate', 'job_posting', 'match_score', 'is_shortlisted', 'created_at')
        list_filter = ('is_shortlisted', 'created_at')
        raw_id_fields = ('candidate', 'job_posting')
        search_fields = ('candidate__email', 'job_posting__title')

    @admin.register(SchoolPartnership)
    class SchoolPartnershipAdmin(admin.ModelAdmin):
        list_display = ('school_name', 'partnership_type', 'is_active', 'created_at')
        list_filter = ('partnership_type', 'is_active', 'created_at')
        search_fields = ('school_name', 'partnership_type')


# Configuration du dashboard admin
class OrientIAAdminSite(admin.AdminSite):
    site_header = 'OrientIA Administration'
    site_title = 'OrientIA'
    index_title = 'Administration OrientIA'
    
    def index(self, request, extra_context=None):
        # Ajouter des statistiques personnalisées
        extra_context = extra_context or {}
        
        # Compter les utilisateurs
        user_count = User.objects.count()
        active_users = User.objects.filter(is_active=True).count()
        
        # Compter les modèles Ultra-Performance si disponibles
        stats = {
            'total_users': user_count,
            'active_users': active_users,
        }
        
        if PSYCHOMETRIC_MODELS_AVAILABLE:
            stats['psychometric_profiles'] = PsychometricProfile.objects.count()
        
        if INTERVIEW_MODELS_AVAILABLE:
            stats['interview_sessions'] = InterviewSession.objects.count()
        
        if GAP_ANALYSIS_MODELS_AVAILABLE:
            stats['gap_analyses'] = GapAnalysis.objects.count()
        
        if MARKETPLACE_MODELS_AVAILABLE:
            stats['partner_companies'] = PartnerCompany.objects.count()
        
        extra_context.update(stats)
        return super().index(request, extra_context)


# Utiliser l'admin site personnalisé
# admin_site = OrientIAAdminSite(name='orientia_admin')
# admin_site.register(User, UserAdmin)
# ... (enregistrer les autres modèles)
