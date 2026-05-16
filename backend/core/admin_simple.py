"""
Admin Django simplifié et corrigé pour OrientIA
Contient uniquement les modèles qui fonctionnent correctement
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

# Import des modèles principaux (qui existent)
from core.models import (
    CoachMessage,
    Job,
    JobApplication,
    OnboardingProgress,
    Profile,
    Recommendation,
    Role,
    Skill,
    User,
    UserRole,
)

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


# === MODULES ULTRA-PERFORMANCE (uniquement si les modèles existent et fonctionnent) ===

# Test d'importation des modèles Ultra-Performance
ULTRA_PERFORMANCE_MODELS = {}

try:
    from core.psychometric_models import PsychometricQuestion
    ULTRA_PERFORMANCE_MODELS['PsychometricQuestion'] = PsychometricQuestion
except ImportError:
    pass

try:
    from core.interview_models import InterviewTemplate
    ULTRA_PERFORMANCE_MODELS['InterviewTemplate'] = InterviewTemplate
except ImportError:
    pass

try:
    from core.gap_analysis_models import UserProfileSkill
    ULTRA_PERFORMANCE_MODELS['UserProfileSkill'] = UserProfileSkill
except ImportError:
    pass

try:
    from core.marketplace_models import PartnerCompany
    ULTRA_PERFORMANCE_MODELS['PartnerCompany'] = PartnerCompany
except ImportError:
    pass

# Enregistrer uniquement les modèles qui existent
if 'PsychometricQuestion' in ULTRA_PERFORMANCE_MODELS:
    @admin.register(ULTRA_PERFORMANCE_MODELS['PsychometricQuestion'])
    class PsychometricQuestionAdmin(admin.ModelAdmin):
        list_display = ('id', 'question_text', 'dimension', 'difficulty_level', 'is_active')
        list_filter = ('dimension', 'difficulty_level', 'is_active')
        search_fields = ('question_text', 'dimension')

if 'InterviewTemplate' in ULTRA_PERFORMANCE_MODELS:
    @admin.register(ULTRA_PERFORMANCE_MODELS['InterviewTemplate'])
    class InterviewTemplateAdmin(admin.ModelAdmin):
        list_display = ('id', 'title', 'job_category', 'difficulty_level', 'is_active')
        list_filter = ('job_category', 'difficulty_level', 'is_active')
        search_fields = ('title', 'job_category', 'description')

if 'UserProfileSkill' in ULTRA_PERFORMANCE_MODELS:
    @admin.register(ULTRA_PERFORMANCE_MODELS['UserProfileSkill'])
    class UserProfileSkillAdmin(admin.ModelAdmin):
        list_display = ('id', 'user', 'skill_name', 'current_level', 'target_level')
        list_filter = ('current_level', 'target_level')
        raw_id_fields = ('user',)
        search_fields = ('skill_name', 'user__email')

if 'PartnerCompany' in ULTRA_PERFORMANCE_MODELS:
    @admin.register(ULTRA_PERFORMANCE_MODELS['PartnerCompany'])
    class PartnerCompanyAdmin(admin.ModelAdmin):
        list_display = ('id', 'name', 'headquarters_location', 'is_verified', 'subscription_plan')
        list_filter = ('is_verified', 'subscription_plan')
        search_fields = ('name', 'headquarters_location')


# Message de confirmation pour l'admin
print("✅ Admin Django OrientIA chargé avec succès!")
print(f"📊 Modèles principaux: 10")
print(f"🚀 Modèles Ultra-Performance: {len(ULTRA_PERFORMANCE_MODELS)}")
print(f"🎯 Total modèles dans l'admin: {10 + len(ULTRA_PERFORMANCE_MODELS)}")
