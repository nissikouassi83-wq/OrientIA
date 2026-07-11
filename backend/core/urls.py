"""
URLs OrientIA - Modules Ultra-Performance.
Configuration des endpoints pour tous les nouveaux modules.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    RegisterView, MeView, CVUploadView, RecommendationListView,
    CoachChatView, DashboardStatsView, MarketSalaryBarometerView,
    MarketOpportunityHeatmapView, JobApplicationListCreateView,
    JobApplicationDetailView, CareerPlanView, GapAnalysisByJobView,
    RecommandationsDetailView, GoogleAuthView, SkillAssessmentView,
)
from .career_views import (
    TrendingCareersView, ReconversionAnalyzeView, ReconversionOptionsView,
    CoachProgramView, CoachActionPlanView,
)

# Import des ViewSets principaux
from .api_views import (
    UserViewSet, ProfileViewSet, SkillViewSet, JobViewSet,
    RoleViewSet, UserRoleViewSet, OnboardingProgressViewSet,
    JobApplicationViewSet, CoachMessageViewSet, RecommendationViewSet
)

# Import conditionnel des ViewSets Ultra-Performance
PSYCHOMETRIC_AVAILABLE = False
INTERVIEW_AVAILABLE = False
GAP_ANALYSIS_AVAILABLE = False
MARKETPLACE_AVAILABLE = False

try:
    from .psychometric_views import (
        PsychometricQuestionViewSet, PsychometricResponseViewSet,
        PsychometricProfileViewSet, AdaptiveSessionViewSet
    )
    PSYCHOMETRIC_AVAILABLE = True
except ImportError:
    pass

try:
    from .api_views import (
        InterviewTemplateViewSet, InterviewQuestionViewSet,
        InterviewSessionViewSet, InterviewResponseViewSet,
        InterviewFeedbackViewSet
    )
    INTERVIEW_AVAILABLE = True
except ImportError:
    pass

try:
    from .gap_analysis_views import (
        UserProfileSkillViewSet, GapAnalysisViewSet,
        TrainingRecommendationViewSet, LearningPathViewSet
    )
    from .api_views import JobSkillRequirementViewSet
    GAP_ANALYSIS_AVAILABLE = True
except ImportError:
    pass

try:
    from .api_views import (
        PartnerCompanyViewSet, JobPostingViewSet,
        CandidateSearchViewSet, CandidateMatchViewSet,
        SchoolPartnershipViewSet
    )
    MARKETPLACE_AVAILABLE = True
except ImportError:
    pass

# Router principal pour toutes les APIs
router = DefaultRouter()

# === ViewSets principaux ===
router.register(r'users', UserViewSet, basename='users')
router.register(r'profiles', ProfileViewSet, basename='profiles')
router.register(r'skills', SkillViewSet, basename='skills')
router.register(r'jobs', JobViewSet, basename='jobs')
router.register(r'roles', RoleViewSet, basename='roles')
router.register(r'user-roles', UserRoleViewSet, basename='user-roles')
router.register(r'onboarding', OnboardingProgressViewSet, basename='onboarding')
router.register(r'job-applications', JobApplicationViewSet, basename='job-applications')
router.register(r'coach-messages', CoachMessageViewSet, basename='coach-messages')
router.register(r'recommendations', RecommendationViewSet, basename='recommendations')

# === ViewSets Ultra-Performance ===
if PSYCHOMETRIC_AVAILABLE:
    router.register(r'psychometric/questions', PsychometricQuestionViewSet, basename='psychometric-questions')
    router.register(r'psychometric/responses', PsychometricResponseViewSet, basename='psychometric-responses')
    router.register(r'psychometric/profiles', PsychometricProfileViewSet, basename='psychometric-profiles')
    router.register(r'psychometric/sessions', AdaptiveSessionViewSet, basename='psychometric-sessions')

if INTERVIEW_AVAILABLE:
    router.register(r'interview/templates', InterviewTemplateViewSet, basename='interview-templates')
    router.register(r'interview/questions', InterviewQuestionViewSet, basename='interview-questions')
    router.register(r'interview/sessions', InterviewSessionViewSet, basename='interview-sessions')
    router.register(r'interview/responses', InterviewResponseViewSet, basename='interview-responses')
    router.register(r'interview/feedback', InterviewFeedbackViewSet, basename='interview-feedback')

if GAP_ANALYSIS_AVAILABLE:
    # Les routes spécifiques AVANT la route générique pour éviter que
    # gap-analysis/{pk}/ n'intercepte gap-analysis/training-recommendations/
    router.register(r'gap-analysis/user-skills', UserProfileSkillViewSet, basename='gap-analysis-user-skills')
    router.register(r'gap-analysis/training-recommendations', TrainingRecommendationViewSet, basename='gap-analysis-training')
    router.register(r'gap-analysis/learning-paths', LearningPathViewSet, basename='gap-analysis-learning')
    router.register(r'gap-analysis', GapAnalysisViewSet, basename='gap-analysis')

if MARKETPLACE_AVAILABLE:
    router.register(r'marketplace/partner-companies', PartnerCompanyViewSet, basename='marketplace-partner-companies')
    router.register(r'marketplace/job-postings', JobPostingViewSet, basename='marketplace-job-postings')
    router.register(r'marketplace/candidate-searches', CandidateSearchViewSet, basename='marketplace-candidate-searches')
    router.register(r'marketplace/candidate-matches', CandidateMatchViewSet, basename='marketplace-candidate-matches')
    router.register(r'marketplace/school-partnerships', SchoolPartnershipViewSet, basename='marketplace-school-partnerships')

app_name = 'core'

urlpatterns = [
    # Auth (SimpleJWT + custom register + Google)
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/google/', GoogleAuthView.as_view(), name='google_auth'),
    path('skills/assessment/', SkillAssessmentView.as_view(), name='skill_assessment'),

    # Utilisateur & profil
    path('me/', MeView.as_view(), name='me'),

    # Dashboard
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),

    # CV
    path('cv/upload/', CVUploadView.as_view(), name='cv-upload'),

    # Recommandations
    path('recommendations/', RecommendationListView.as_view(), name='recommendations'),

    # Coach IA
    path('coach/messages/', CoachChatView.as_view(), name='coach-messages'),
    path('coach/program/', CoachProgramView.as_view(), name='coach-program'),
    path('coach/action-plan/', CoachActionPlanView.as_view(), name='coach-action-plan'),

    # Métiers & reconversion
    path('careers/trending/', TrendingCareersView.as_view(), name='careers-trending'),
    path('reconversion/analyze/', ReconversionAnalyzeView.as_view(), name='reconversion-analyze'),
    path('reconversion/options/', ReconversionOptionsView.as_view(), name='reconversion-options'),

    # Candidatures
    path('applications/', JobApplicationListCreateView.as_view(), name='applications'),
    path('applications/<int:pk>/', JobApplicationDetailView.as_view(), name='application-detail'),

    # Marché
    path('market/salary-barometer/', MarketSalaryBarometerView.as_view(), name='market-salary'),
    path('market/opportunity-heatmap/', MarketOpportunityHeatmapView.as_view(), name='market-heatmap'),

    # Alias CV upload
    path('profile/upload-cv/', CVUploadView.as_view(), name='cv-upload-alias'),

    # Plan de carrière
    path('career-plan/', CareerPlanView.as_view(), name='career-plan'),
    path('roadmap/', CareerPlanView.as_view(), name='roadmap'),

    # Gap Analysis par job_id (appelé par l'app mobile)
    path('gap-analysis/<int:job_id>/', GapAnalysisByJobView.as_view(), name='gap-analysis-by-job'),

    # Détail recommandation par job
    path('recommendations/<int:job_id>/', RecommandationsDetailView.as_view(), name='recommendation-detail'),

    # DRF Router (ViewSets)
    path('', include(router.urls)),
]
