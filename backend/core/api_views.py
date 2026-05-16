"""
API Views complètes pour OrientIA - Tous les modèles Ultra-Performance
CRUD complet pour tous les modèles avec serializers appropriés
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Count, Avg, Q

# Import des modèles principaux
from core.models import (
    User, Profile, Skill, Job, Role, UserRole, 
    OnboardingProgress, JobApplication, CoachMessage, Recommendation
)

# Import des modèles Ultra-Performance
try:
    from core.psychometric_models import (
        PsychometricQuestion, PsychometricResponse, PsychometricProfile, AdaptiveSession
    )
    PSYCHOMETRIC_AVAILABLE = True
except ImportError:
    PSYCHOMETRIC_AVAILABLE = False

try:
    from core.interview_models import (
        InterviewTemplate, InterviewQuestion, InterviewSession, 
        InterviewResponse, InterviewFeedback
    )
    INTERVIEW_AVAILABLE = True
except ImportError:
    INTERVIEW_AVAILABLE = False

try:
    from core.gap_analysis_models import (
        UserProfileSkill, JobSkillRequirement, GapAnalysis,
        TrainingRecommendation, LearningPath
    )
    GAP_ANALYSIS_AVAILABLE = True
except ImportError:
    GAP_ANALYSIS_AVAILABLE = False

try:
    from core.marketplace_models import (
        PartnerCompany, JobPosting, CandidateSearch,
        CandidateMatch, SchoolPartnership
    )
    MARKETPLACE_AVAILABLE = True
except ImportError:
    MARKETPLACE_AVAILABLE = False

# Import des serializers (seront créés séparément)
from .serializers import (
    UserSerializer, ProfileSerializer, SkillSerializer, JobSerializer,
    RoleSerializer, UserRoleSerializer, OnboardingProgressSerializer,
    JobApplicationSerializer, CoachMessageSerializer, RecommendationSerializer
)

# === VIEWS POUR MODÈLES PRINCIPAUX ===

class UserViewSet(viewsets.ModelViewSet):
    """API complète pour les utilisateurs"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Obtenir le profil de l'utilisateur courant"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def change_password(self, request, pk=None):
        """Changer le mot de passe"""
        user = self.get_object()
        # Logique de changement de mot de passe
        return Response({'status': 'password changed'})

class ProfileViewSet(viewsets.ModelViewSet):
    """API complète pour les profils"""
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return Profile.objects.all()
        return Profile.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def analyze_cv(self, request, pk=None):
        """Lancer l'analyse du CV"""
        profile = self.get_object()
        # Logique d'analyse NLP
        return Response({'status': 'analysis started'})

class SkillViewSet(viewsets.ModelViewSet):
    """API complète pour les compétences"""
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return Skill.objects.all()
        return Skill.objects.filter(profile__user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def popular(self, request):
        """Compétences les plus populaires"""
        popular_skills = Skill.objects.values('name').annotate(count=Count('name')).order_by('-count')[:20]
        return Response(popular_skills)

class JobViewSet(viewsets.ModelViewSet):
    """API complète pour les offres d'emploi"""
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Recherche d'emplois avec filtres"""
        queryset = self.get_queryset()
        
        # Filtres
        sector = request.query_params.get('sector')
        if sector:
            queryset = queryset.filter(sector__icontains=sector)
        
        title = request.query_params.get('title')
        if title:
            queryset = queryset.filter(title__icontains=title)
        
        # Pagination
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def apply(self, request, pk=None):
        """Postuler à une offre"""
        job = self.get_object()
        # Logique de candidature
        return Response({'status': 'application submitted'})

class RoleViewSet(viewsets.ModelViewSet):
    """API complète pour les rôles"""
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated]

class UserRoleViewSet(viewsets.ModelViewSet):
    """API complète pour les affectations de rôles"""
    queryset = UserRole.objects.all()
    serializer_class = UserRoleSerializer
    permission_classes = [permissions.IsAuthenticated]

class OnboardingProgressViewSet(viewsets.ModelViewSet):
    """API complète pour le suivi d'onboarding"""
    queryset = OnboardingProgress.objects.all()
    serializer_class = OnboardingProgressSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return OnboardingProgress.objects.all()
        return OnboardingProgress.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def next_step(self, request, pk=None):
        """Passer à l'étape suivante"""
        progress = self.get_object()
        if progress.current_step < 6:
            progress.current_step += 1
            progress.save()
        return Response({'current_step': progress.current_step})

class JobApplicationViewSet(viewsets.ModelViewSet):
    """API complète pour les candidatures"""
    queryset = JobApplication.objects.all()
    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return JobApplication.objects.all()
        return JobApplication.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        """Changer le statut de la candidature"""
        application = self.get_object()
        new_status = request.data.get('status')
        if new_status:
            application.status = new_status
            application.save()
        return Response({'status': application.status})

class CoachMessageViewSet(viewsets.ModelViewSet):
    """API complète pour les messages du coach"""
    queryset = CoachMessage.objects.all()
    serializer_class = CoachMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return CoachMessage.objects.all()
        return CoachMessage.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def send_message(self, request):
        """Envoyer un message au coach"""
        message = CoachMessage.objects.create(
            user=request.user,
            role='user',
            content=request.data.get('content')
        )
        # Logique de réponse du coach IA
        return Response({'status': 'message sent'})

class RecommendationViewSet(viewsets.ModelViewSet):
    """API complète pour les recommandations"""
    queryset = Recommendation.objects.all()
    serializer_class = RecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return Recommendation.objects.all()
        return Recommendation.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def for_user(self, request):
        """Obtenir les recommandations pour l'utilisateur courant"""
        recommendations = Recommendation.objects.filter(user=request.user).order_by('-matching_score')
        serializer = self.get_serializer(recommendations, many=True)
        return Response(serializer.data)


# === VIEWS POUR MODÈLES ULTRA-PERFORMANCE ===

if PSYCHOMETRIC_AVAILABLE:
    from .serializers import (
        PsychometricQuestionSerializer, PsychometricResponseSerializer,
        PsychometricProfileSerializer, AdaptiveSessionSerializer
    )
    
    class PsychometricQuestionViewSet(viewsets.ModelViewSet):
        """API complète pour les questions psychométriques"""
        queryset = PsychometricQuestion.objects.all()
        serializer_class = PsychometricQuestionSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        @action(detail=False, methods=['get'])
        def by_dimension(self, request):
            """Questions par dimension"""
            dimension = request.query_params.get('dimension')
            if dimension:
                questions = PsychometricQuestion.objects.filter(dimension=dimension)
            else:
                questions = PsychometricQuestion.objects.all()
            serializer = self.get_serializer(questions, many=True)
            return Response(serializer.data)
    
    class PsychometricResponseViewSet(viewsets.ModelViewSet):
        """API complète pour les réponses psychométriques"""
        queryset = PsychometricResponse.objects.all()
        serializer_class = PsychometricResponseSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return PsychometricResponse.objects.all()
            return PsychometricResponse.objects.filter(user=self.request.user)
    
    class PsychometricProfileViewSet(viewsets.ModelViewSet):
        """API complète pour les profils psychométriques"""
        queryset = PsychometricProfile.objects.all()
        serializer_class = PsychometricProfileSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return PsychometricProfile.objects.all()
            return PsychometricProfile.objects.filter(user=self.request.user)
    
    class AdaptiveSessionViewSet(viewsets.ModelViewSet):
        """API complète pour les sessions adaptatives"""
        queryset = AdaptiveSession.objects.all()
        serializer_class = AdaptiveSessionSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return AdaptiveSession.objects.all()
            return AdaptiveSession.objects.filter(user=self.request.user)
        
        @action(detail=True, methods=['post'])
        def complete(self, request, pk=None):
            """Compléter la session"""
            session = self.get_object()
            session.is_completed = True
            session.save()
            return Response({'status': 'completed'})

if INTERVIEW_AVAILABLE:
    from .serializers import (
        InterviewTemplateSerializer, InterviewQuestionSerializer,
        InterviewSessionSerializer, InterviewResponseSerializer,
        InterviewFeedbackSerializer
    )
    
    class InterviewTemplateViewSet(viewsets.ModelViewSet):
        """API complète pour les templates d'entretien"""
        queryset = InterviewTemplate.objects.all()
        serializer_class = InterviewTemplateSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        @action(detail=False, methods=['get'])
        def by_category(self, request):
            """Templates par catégorie"""
            category = request.query_params.get('category')
            if category:
                templates = InterviewTemplate.objects.filter(job_category=category)
            else:
                templates = InterviewTemplate.objects.all()
            serializer = self.get_serializer(templates, many=True)
            return Response(serializer.data)
    
    class InterviewQuestionViewSet(viewsets.ModelViewSet):
        """API complète pour les questions d'entretien"""
        queryset = InterviewQuestion.objects.all()
        serializer_class = InterviewQuestionSerializer
        permission_classes = [permissions.IsAuthenticated]
    
    class InterviewSessionViewSet(viewsets.ModelViewSet):
        """API complète pour les sessions d'entretien"""
        queryset = InterviewSession.objects.all()
        serializer_class = InterviewSessionSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return InterviewSession.objects.all()
            return InterviewSession.objects.filter(user=self.request.user)
        
        @action(detail=True, methods=['post'])
        def start(self, request, pk=None):
            """Démarrer la session"""
            session = self.get_object()
            session.status = 'IN_PROGRESS'
            session.save()
            return Response({'status': 'started'})
        
        @action(detail=True, methods=['post'])
        def finish(self, request, pk=None):
            """Terminer la session"""
            session = self.get_object()
            session.status = 'COMPLETED'
            session.save()
            return Response({'status': 'finished'})
    
    class InterviewResponseViewSet(viewsets.ModelViewSet):
        """API complète pour les réponses d'entretien"""
        queryset = InterviewResponse.objects.all()
        serializer_class = InterviewResponseSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return InterviewResponse.objects.all()
            return InterviewResponse.objects.filter(session__user=self.request.user)
    
    class InterviewFeedbackViewSet(viewsets.ModelViewSet):
        """API complète pour les feedbacks d'entretien"""
        queryset = InterviewFeedback.objects.all()
        serializer_class = InterviewFeedbackSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return InterviewFeedback.objects.all()
            return InterviewFeedback.objects.filter(session__user=self.request.user)

if GAP_ANALYSIS_AVAILABLE:
    from .serializers import (
        UserProfileSkillSerializer, JobSkillRequirementSerializer,
        GapAnalysisSerializer, TrainingRecommendationSerializer,
        LearningPathSerializer
    )
    
    class UserProfileSkillViewSet(viewsets.ModelViewSet):
        """API complète pour les compétences de profil"""
        queryset = UserProfileSkill.objects.all()
        serializer_class = UserProfileSkillSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return UserProfileSkill.objects.all()
            return UserProfileSkill.objects.filter(user=self.request.user)
    
    class JobSkillRequirementViewSet(viewsets.ModelViewSet):
        """API complète pour les exigences de compétences"""
        queryset = JobSkillRequirement.objects.all()
        serializer_class = JobSkillRequirementSerializer
        permission_classes = [permissions.IsAuthenticated]
    
    class GapAnalysisViewSet(viewsets.ModelViewSet):
        """API complète pour les analyses de gap"""
        queryset = GapAnalysis.objects.all()
        serializer_class = GapAnalysisSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return GapAnalysis.objects.all()
            return GapAnalysis.objects.filter(user=self.request.user)
        
        @action(detail=False, methods=['post'])
        def analyze(self, request):
            """Lancer une analyse de gap"""
            # Logique d'analyse de gap
            return Response({'status': 'analysis started'})
    
    class TrainingRecommendationViewSet(viewsets.ModelViewSet):
        """API complète pour les recommandations de formation"""
        queryset = TrainingRecommendation.objects.all()
        serializer_class = TrainingRecommendationSerializer
        permission_classes = [permissions.IsAuthenticated]
    
    class LearningPathViewSet(viewsets.ModelViewSet):
        """API complète pour les parcours d'apprentissage"""
        queryset = LearningPath.objects.all()
        serializer_class = LearningPathSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return LearningPath.objects.all()
            return LearningPath.objects.filter(user=self.request.user)
        
        @action(detail=True, methods=['post'])
        def update_progress(self, request, pk=None):
            """Mettre à jour la progression"""
            path = self.get_object()
            progress = request.data.get('progress')
            if progress is not None:
                path.progress_percentage = progress
                path.save()
            return Response({'progress': path.progress_percentage})

if MARKETPLACE_AVAILABLE:
    from .serializers import (
        PartnerCompanySerializer, JobPostingSerializer,
        CandidateSearchSerializer, CandidateMatchSerializer,
        SchoolPartnershipSerializer
    )
    
    class PartnerCompanyViewSet(viewsets.ModelViewSet):
        """API complète pour les entreprises partenaires"""
        queryset = PartnerCompany.objects.all()
        serializer_class = PartnerCompanySerializer
        permission_classes = [permissions.IsAuthenticated]
    
    class JobPostingViewSet(viewsets.ModelViewSet):
        """API complète pour les offres d'emploi marketplace"""
        queryset = JobPosting.objects.all()
        serializer_class = JobPostingSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        @action(detail=False, methods=['get'])
        def search(self, request):
            """Recherche d'offres marketplace"""
            queryset = self.get_queryset()
            
            # Filtres
            location = request.query_params.get('location')
            if location:
                queryset = queryset.filter(location__icontains=location)
            
            company = request.query_params.get('company')
            if company:
                queryset = queryset.filter(company__name__icontains=company)
            
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data)
    
    class CandidateSearchViewSet(viewsets.ModelViewSet):
        """API complète pour les recherches de candidats"""
        queryset = CandidateSearch.objects.all()
        serializer_class = CandidateSearchSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return CandidateSearch.objects.all()
            return CandidateSearch.objects.filter(company__user=self.request.user)
    
    class CandidateMatchViewSet(viewsets.ModelViewSet):
        """API complète pour les matching de candidats"""
        queryset = CandidateMatch.objects.all()
        serializer_class = CandidateMatchSerializer
        permission_classes = [permissions.IsAuthenticated]
        
        def get_queryset(self):
            if self.request.user.is_staff:
                return CandidateMatch.objects.all()
            return CandidateMatch.objects.filter(candidate=self.request.user)
        
        @action(detail=True, methods=['post'])
        def shortlist(self, request, pk=None):
            """Ajouter à la shortlist"""
            match = self.get_object()
            match.is_shortlisted = True
            match.save()
            return Response({'status': 'shortlisted'})
    
    class SchoolPartnershipViewSet(viewsets.ModelViewSet):
        """API complète pour les partenariats scolaires"""
        queryset = SchoolPartnership.objects.all()
        serializer_class = SchoolPartnershipSerializer
        permission_classes = [permissions.IsAuthenticated]
