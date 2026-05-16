"""
Serializers complets pour OrientIA - Tous les modèles Ultra-Performance
Serializers pour les APIs REST Framework
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Profile, Skill, Job, Role, UserRole, 
    OnboardingProgress, JobApplication, CoachMessage, Recommendation
)

User = get_user_model()

# === SERIALIZERS POUR MODÈLES PRINCIPAUX ===

class UserSerializer(serializers.ModelSerializer):
    """Serializer pour les utilisateurs"""
    password = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'user_type', 'is_staff', 'is_active', 'date_joined',
            'last_login', 'password'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'date_joined': {'read_only': True},
            'last_login': {'read_only': True},
        }
    
    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User.objects.create_user(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

class ProfileSerializer(serializers.ModelSerializer):
    """Serializer pour les profils"""
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Profile
        fields = [
            'id', 'user', 'user_email', 'user_username',
            'cv', 'biography', 'preparation_score',
            'analysis_status', 'analysis_error', 'nlp_metadata',
            'updated_at'
        ]
        extra_kwargs = {
            'user': {'read_only': True},
            'updated_at': {'read_only': True},
        }

class SkillSerializer(serializers.ModelSerializer):
    """Serializer pour les compétences"""
    profile_username = serializers.CharField(source='profile.user.username', read_only=True)
    
    class Meta:
        model = Skill
        fields = [
            'id', 'name', 'profile', 'profile_username',
            'embedding'
        ]
        extra_kwargs = {
            'embedding': {'read_only': True},
        }

class JobSerializer(serializers.ModelSerializer):
    """Serializer pour les offres d'emploi"""
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'description', 'company', 'sector',
            'required_skills', 'embedding', 'created_at'
        ]
        extra_kwargs = {
            'embedding': {'read_only': True},
            'created_at': {'read_only': True},
        }

class RoleSerializer(serializers.ModelSerializer):
    """Serializer pour les rôles"""
    
    class Meta:
        model = Role
        fields = ['id', 'code', 'label']

class UserRoleSerializer(serializers.ModelSerializer):
    """Serializer pour les affectations de rôles"""
    user_email = serializers.CharField(source='user.email', read_only=True)
    role_label = serializers.CharField(source='role.label', read_only=True)
    
    class Meta:
        model = UserRole
        fields = [
            'id', 'user', 'role', 'user_email', 'role_label',
            'assigned_at'
        ]
        extra_kwargs = {
            'assigned_at': {'read_only': True},
        }

class OnboardingProgressSerializer(serializers.ModelSerializer):
    """Serializer pour le suivi d'onboarding"""
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = OnboardingProgress
        fields = [
            'id', 'user', 'user_email', 'current_step', 'completed',
            'identity', 'academic', 'soft_skills', 'riasec',
            'summary', 'completed_at', 'updated_at'
        ]
        extra_kwargs = {
            'user': {'read_only': True},
            'completed_at': {'read_only': True},
            'updated_at': {'read_only': True},
        }

class JobApplicationSerializer(serializers.ModelSerializer):
    """Serializer pour les candidatures"""
    user_email = serializers.CharField(source='user.email', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    
    class Meta:
        model = JobApplication
        fields = [
            'id', 'user', 'job', 'user_email', 'job_title',
            'title', 'company_name', 'status', 'kanban_order',
            'notes', 'source_url', 'applied_at', 'updated_at'
        ]
        extra_kwargs = {
            'user': {'read_only': True},
            'updated_at': {'read_only': True},
        }

class CoachMessageSerializer(serializers.ModelSerializer):
    """Serializer pour les messages du coach"""
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = CoachMessage
        fields = [
            'id', 'user', 'user_email', 'role', 'content',
            'created_at'
        ]
        extra_kwargs = {
            'user': {'read_only': True},
            'created_at': {'read_only': True},
        }

class CVUploadSerializer(serializers.Serializer):
    cv = serializers.FileField()


class UserRegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        base = validated_data['email'].split('@')[0]
        username = base
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f'{base}{counter}'
            counter += 1
        validated_data['username'] = username
        return User.objects.create_user(**validated_data)


class RecommendationSerializer(serializers.ModelSerializer):
    """Serializer pour les recommandations"""
    user_email = serializers.CharField(source='user.email', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    job_company = serializers.CharField(source='job.company', read_only=True)
    
    class Meta:
        model = Recommendation
        fields = [
            'id', 'user', 'job', 'user_email', 'job_title',
            'job_company', 'matching_score', 'created_at'
        ]
        extra_kwargs = {
            'user': {'read_only': True},
            'created_at': {'read_only': True},
        }


# === SERIALIZERS POUR MODÈLES ULTRA-PERFORMANCE ===

# Import conditionnel des modèles Ultra-Performance
PSYCHOMETRIC_AVAILABLE = False
INTERVIEW_AVAILABLE = False
GAP_ANALYSIS_AVAILABLE = False
MARKETPLACE_AVAILABLE = False

try:
    from .psychometric_models import (
        PsychometricQuestion, PsychometricResponse, 
        PsychometricProfile, AdaptiveSession
    )
    PSYCHOMETRIC_AVAILABLE = True
except ImportError:
    pass

try:
    from .interview_models import (
        InterviewTemplate, InterviewQuestion, InterviewSession,
        InterviewResponse, InterviewFeedback
    )
    INTERVIEW_AVAILABLE = True
except ImportError:
    pass

try:
    from .gap_analysis_models import (
        UserProfileSkill, JobSkillRequirement, GapAnalysis,
        TrainingRecommendation, LearningPath
    )
    GAP_ANALYSIS_AVAILABLE = True
except ImportError:
    pass

try:
    from .marketplace_models import (
        PartnerCompany, JobPosting, CandidateSearch,
        CandidateMatch, SchoolPartnership
    )
    MARKETPLACE_AVAILABLE = True
except ImportError:
    pass

# Serializers Psychometric
if PSYCHOMETRIC_AVAILABLE:
    class PsychometricQuestionSerializer(serializers.ModelSerializer):
        """Serializer pour les questions psychométriques"""
        
        class Meta:
            model = PsychometricQuestion
            fields = [
                'id', 'question_text', 'dimension', 'difficulty_level',
                'adaptive_weight', 'response_time_avg', 'is_active', 'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
    
    class PsychometricResponseSerializer(serializers.ModelSerializer):
        """Serializer pour les réponses psychométriques"""
        user_email = serializers.CharField(source='user.email', read_only=True)
        question_text = serializers.CharField(source='question.question_text', read_only=True)

        class Meta:
            model = PsychometricResponse
            fields = [
                'id', 'user', 'user_email', 'question', 'question_text',
                'response_value', 'response_time', 'session_id', 'created_at'
            ]
            extra_kwargs = {
                'user': {'read_only': True},
                'created_at': {'read_only': True},
            }
    
    class PsychometricProfileSerializer(serializers.ModelSerializer):
        """Serializer pour les profils psychométriques"""
        user_email = serializers.CharField(source='user.email', read_only=True)
        top_dimensions = serializers.SerializerMethodField()

        class Meta:
            model = PsychometricProfile
            fields = [
                'id', 'user', 'user_email',
                'realistic_score', 'investigative_score', 'artistic_score',
                'social_score', 'enterprising_score', 'conventional_score',
                'primary_dimension', 'secondary_dimension',
                'confidence_rating', 'completion_time', 'adaptive_efficiency',
                'top_dimensions', 'created_at', 'updated_at',
            ]
            extra_kwargs = {
                'user': {'read_only': True},
                'created_at': {'read_only': True},
                'updated_at': {'read_only': True},
            }

        def get_top_dimensions(self, obj):
            dims = [
                {'dimension': 'R', 'name': 'Réaliste', 'score': obj.realistic_score},
                {'dimension': 'I', 'name': 'Investigatif', 'score': obj.investigative_score},
                {'dimension': 'A', 'name': 'Artistique', 'score': obj.artistic_score},
                {'dimension': 'S', 'name': 'Social', 'score': obj.social_score},
                {'dimension': 'E', 'name': 'Entrepreneur', 'score': obj.enterprising_score},
                {'dimension': 'C', 'name': 'Conventionnel', 'score': obj.conventional_score},
            ]
            return sorted(dims, key=lambda x: x['score'], reverse=True)
    
    class AdaptiveSessionSerializer(serializers.ModelSerializer):
        """Serializer pour les sessions adaptatives"""
        user_email = serializers.CharField(source='user.email', read_only=True)

        class Meta:
            model = AdaptiveSession
            fields = [
                'id', 'session_id', 'user', 'user_email',
                'is_completed', 'questions_asked', 'adaptive_adjustments',
                'efficiency_score', 'final_confidence', 'start_time', 'end_time',
            ]
            extra_kwargs = {
                'user': {'read_only': True},
                'start_time': {'read_only': True},
            }

# Serializers Interview
if INTERVIEW_AVAILABLE:
    class InterviewTemplateSerializer(serializers.ModelSerializer):
        """Serializer pour les templates d'entretien"""
        
        class Meta:
            model = InterviewTemplate
            fields = [
                'id', 'job_category', 'difficulty_level',
                'duration_minutes', 'description', 'is_active',
                'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
    
    class InterviewQuestionSerializer(serializers.ModelSerializer):
        """Serializer pour les questions d'entretien"""
        template_title = serializers.CharField(source='template.job_category', read_only=True)
        
        class Meta:
            model = InterviewQuestion
            fields = [
                'id', 'template', 'template_title', 'question_text',
                'question_type', 'difficulty_level', 'max_response_time',
                'is_active', 'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
    
    class InterviewSessionSerializer(serializers.ModelSerializer):
        """Serializer pour les sessions d'entretien"""
        user_email = serializers.CharField(source='user.email', read_only=True)
        template_category = serializers.CharField(source='template.job_category', read_only=True)
        
        class Meta:
            model = InterviewSession
            fields = [
                'id', 'session_id', 'user', 'user_email',
                'template', 'template_category', 'status',
                'start_time', 'end_time', 'created_at'
            ]
            extra_kwargs = {
                'user': {'read_only': True},
                'created_at': {'read_only': True},
            }
    
    class InterviewResponseSerializer(serializers.ModelSerializer):
        """Serializer pour les réponses d'entretien"""
        user_email = serializers.CharField(source='session.user.email', read_only=True)
        question_text = serializers.CharField(source='question.question_text', read_only=True)
        
        class Meta:
            model = InterviewResponse
            fields = [
                'id', 'session', 'user_email', 'question', 'question_text',
                'response_type', 'response_content', 'response_time_ms',
                'is_correct', 'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
    
    class InterviewFeedbackSerializer(serializers.ModelSerializer):
        """Serializer pour les feedbacks d'entretien"""
        user_email = serializers.CharField(source='session.user.email', read_only=True)
        
        class Meta:
            model = InterviewFeedback
            fields = [
                'id', 'session', 'user_email', 'overall_score',
                'confidence_level', 'strengths', 'areas_for_improvement',
                'detailed_feedback', 'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }

# Serializers Gap Analysis
if GAP_ANALYSIS_AVAILABLE:
    class UserProfileSkillSerializer(serializers.ModelSerializer):
        """Serializer pour les compétences de profil"""
        user_email = serializers.CharField(source='user.email', read_only=True)

        class Meta:
            model = UserProfileSkill
            fields = [
                'id', 'user', 'user_email', 'skill_name', 'category',
                'current_level', 'target_level', 'years_experience',
                'last_used', 'confidence_score', 'is_verified', 'created_at',
            ]
            extra_kwargs = {
                'user': {'read_only': True},
                'created_at': {'read_only': True},
            }
    
    class JobSkillRequirementSerializer(serializers.ModelSerializer):
        """Serializer pour les exigences de compétences"""
        
        class Meta:
            model = JobSkillRequirement
            fields = [
                'id', 'job_title', 'skill_name', 'required_level',
                'importance_weight', 'is_mandatory', 'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
    
    class GapAnalysisSerializer(serializers.ModelSerializer):
        """Serializer pour les analyses de gap"""
        user_email = serializers.CharField(source='user.email', read_only=True)
        job_title = serializers.CharField(source='target_job.job_title', read_only=True)

        class Meta:
            model = GapAnalysis
            fields = [
                'id', 'user', 'user_email', 'target_job', 'job_title',
                'overall_match_score', 'skill_match_score', 'experience_gap_score',
                'total_skills_analyzed', 'matching_skills_count', 'critical_gaps_count',
                'estimated_completion_time', 'analysis_data', 'created_at', 'updated_at',
            ]
            extra_kwargs = {
                'user': {'read_only': True},
                'created_at': {'read_only': True},
                'updated_at': {'read_only': True},
            }
    
    class TrainingRecommendationSerializer(serializers.ModelSerializer):
        """Serializer pour les recommandations de formation"""

        class Meta:
            model = TrainingRecommendation
            fields = [
                'id', 'gap_analysis', 'skill_name', 'platform',
                'course_title', 'course_url', 'difficulty_level',
                'duration_hours', 'rating', 'price', 'is_free',
                'certificate_offered', 'match_score', 'priority_score',
                'is_recommended', 'created_at',
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
    
    class LearningPathSerializer(serializers.ModelSerializer):
        """Serializer pour les parcours d'apprentissage"""
        user_email = serializers.CharField(source='user.email', read_only=True)

        class Meta:
            model = LearningPath
            fields = [
                'id', 'user', 'user_email', 'gap_analysis',
                'path_name', 'description', 'total_duration_hours',
                'estimated_completion_months', 'difficulty_progression',
                'prerequisites', 'learning_objectives',
                'progress_percentage', 'is_active', 'created_at', 'updated_at',
            ]
            extra_kwargs = {
                'user': {'read_only': True},
                'created_at': {'read_only': True},
                'updated_at': {'read_only': True},
            }

# Serializers Marketplace
if MARKETPLACE_AVAILABLE:
    class PartnerCompanySerializer(serializers.ModelSerializer):
        """Serializer pour les entreprises partenaires"""
        
        class Meta:
            model = PartnerCompany
            fields = [
                'id', 'name', 'industry', 'headquarters_location',
                'contact_email', 'website', 'description',
                'is_verified', 'subscription_plan', 'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
    
    class JobPostingSerializer(serializers.ModelSerializer):
        """Serializer pour les offres d'emploi marketplace"""
        company_name = serializers.CharField(source='company.name', read_only=True)
        
        class Meta:
            model = JobPosting
            fields = [
                'id', 'title', 'company', 'company_name', 'location',
                'description', 'requirements', 'salary_range',
                'employment_type', 'is_active', 'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
    
    class CandidateSearchSerializer(serializers.ModelSerializer):
        """Serializer pour les recherches de candidats"""
        company_name = serializers.CharField(source='company.name', read_only=True)
        
        class Meta:
            model = CandidateSearch
            fields = [
                'id', 'company', 'company_name', 'search_criteria',
                'results_count', 'created_at'
            ]
            extra_kwargs = {
                'company': {'read_only': True},
                'created_at': {'read_only': True},
            }
    
    class CandidateMatchSerializer(serializers.ModelSerializer):
        """Serializer pour les matching de candidats"""
        candidate_email = serializers.CharField(source='candidate.email', read_only=True)
        job_title = serializers.CharField(source='job_posting.title', read_only=True)
        
        class Meta:
            model = CandidateMatch
            fields = [
                'id', 'candidate', 'candidate_email', 'job_posting', 'job_title',
                'match_score', 'is_shortlisted', 'created_at'
            ]
            extra_kwargs = {
                'candidate': {'read_only': True},
                'created_at': {'read_only': True},
            }
    
    class SchoolPartnershipSerializer(serializers.ModelSerializer):
        """Serializer pour les partenariats scolaires"""
        
        class Meta:
            model = SchoolPartnership
            fields = [
                'id', 'school_name', 'partnership_type', 'description',
                'benefits', 'contact_person', 'is_active', 'created_at'
            ]
            extra_kwargs = {
                'created_at': {'read_only': True},
            }
