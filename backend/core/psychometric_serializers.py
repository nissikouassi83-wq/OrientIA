"""
Serializers psychométriques OrientIA - RIASEC+ avec IA adaptative.
Sérialisation pour évaluation de personnalité professionnelle.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    PsychometricQuestion,
    PsychometricResponse,
    PsychometricProfile,
    AdaptiveSession,
    RIASECDimension
)

User = get_user_model()


class PsychometricQuestionSerializer(serializers.ModelSerializer):
    """
    Serializer pour les questions psychométriques adaptatives.
    """
    dimension_display = serializers.CharField(
        source='get_dimension_display',
        read_only=True
    )
    
    class Meta:
        model = PsychometricQuestion
        fields = [
            'id',
            'dimension',
            'dimension_display',
            'question_text',
            'difficulty_level',
            'adaptive_weight',
            'response_time_avg',
            'is_active',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'adaptive_weight',
            'response_time_avg',
            'is_active',
            'created_at',
            'updated_at'
        ]


class PsychometricResponseSerializer(serializers.ModelSerializer):
    """
    Serializer pour les réponses psychométriques avec tracking.
    """
    question_text = serializers.CharField(
        source='question.question_text',
        read_only=True
    )
    
    question_dimension = serializers.CharField(
        source='question.dimension',
        read_only=True
    )
    
    dimension_display = serializers.CharField(
        source='question.get_dimension_display',
        read_only=True
    )
    
    class Meta:
        model = PsychometricResponse
        fields = [
            'id',
            'user',
            'question',
            'question_text',
            'question_dimension',
            'dimension_display',
            'response_value',
            'response_time',
            'confidence_score',
            'session_id',
            'created_at'
        ]
        read_only_fields = [
            'user',
            'confidence_score',
            'created_at'
        ]
    
    def validate_response_value(self, value):
        """Validation de la valeur de réponse (1-5)."""
        if not 1 <= value <= 5:
            raise serializers.ValidationError(
                "La réponse doit être entre 1 et 5."
            )
        return value
    
    def validate_response_time(self, value):
        """Validation du temps de réponse."""
        if value <= 0:
            raise serializers.ValidationError(
                "Le temps de réponse doit être positif."
            )
        if value > 300:  # 5 minutes maximum
            raise serializers.ValidationError(
                "Le temps de réponse ne peut pas dépasser 5 minutes."
            )
        return value
    
    def validate_session_id(self, value):
        """Validation de l'identifiant de session."""
        if not value or len(value) < 8:
            raise serializers.ValidationError(
                "L'identifiant de session est invalide."
            )
        return value


class PsychometricProfileSerializer(serializers.ModelSerializer):
    """
    Serializer pour les profils psychométriques RIASEC+.
    """
    primary_dimension_display = serializers.CharField(
        source='get_primary_dimension_display',
        read_only=True
    )
    
    secondary_dimension_display = serializers.CharField(
        source='get_secondary_dimension_display',
        read_only=True
    )
    
    top_dimensions = serializers.SerializerMethodField()
    
    class Meta:
        model = PsychometricProfile
        fields = [
            'id',
            'user',
            'realistic_score',
            'investigative_score',
            'artistic_score',
            'social_score',
            'enterprising_score',
            'conventional_score',
            'primary_dimension',
            'primary_dimension_display',
            'secondary_dimension',
            'secondary_dimension_display',
            'completion_time',
            'adaptive_efficiency',
            'confidence_rating',
            'embedding',
            'top_dimensions',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'user',
            'embedding',
            'created_at',
            'updated_at'
        ]
    
    def get_top_dimensions(self, obj):
        """Retourne les dimensions dominantes avec scores."""
        return [
            {
                'dimension': dim[0],
                'name': dim[2],
                'score': round(dim[1], 1)
            }
            for dim in obj.get_top_dimensions(3)
        ]
    
    def validate_realistic_score(self, value):
        """Validation du score réaliste."""
        if not 0 <= value <= 100:
            raise serializers.ValidationError(
                "Le score doit être entre 0 et 100."
            )
        return value
    
    def validate_investigative_score(self, value):
        """Validation du score investigatif."""
        if not 0 <= value <= 100:
            raise serializers.ValidationError(
                "Le score doit être entre 0 et 100."
            )
        return value
    
    def validate_artistic_score(self, value):
        """Validation du score artistique."""
        if not 0 <= value <= 100:
            raise serializers.ValidationError(
                "Le score doit être entre 0 et 100."
            )
        return value
    
    def validate_social_score(self, value):
        """Validation du score social."""
        if not 0 <= value <= 100:
            raise serializers.ValidationError(
                "Le score doit être entre 0 et 100."
            )
        return value
    
    def validate_enterprising_score(self, value):
        """Validation du score entrepreneur."""
        if not 0 <= value <= 100:
            raise serializers.ValidationError(
                "Le score doit être entre 0 et 100."
            )
        return value
    
    def validate_conventional_score(self, value):
        """Validation du score conventionnel."""
        if not 0 <= value <= 100:
            raise serializers.ValidationError(
                "Le score doit être entre 0 et 100."
            )
        return value
    
    def validate_confidence_rating(self, value):
        """Validation de la note de confiance."""
        if not 0 <= value <= 1:
            raise serializers.ValidationError(
                "La note de confiance doit être entre 0 et 1."
            )
        return value


class AdaptiveSessionSerializer(serializers.ModelSerializer):
    """
    Serializer pour les sessions adaptatives.
    """
    duration_minutes = serializers.SerializerMethodField()
    questions_per_minute = serializers.SerializerMethodField()
    
    class Meta:
        model = AdaptiveSession
        fields = [
            'id',
            'user',
            'session_id',
            'start_time',
            'end_time',
            'duration_minutes',
            'questions_asked',
            'adaptive_adjustments',
            'efficiency_score',
            'questions_per_minute',
            'is_completed',
            'final_confidence'
        ]
        read_only_fields = [
            'user',
            'start_time',
            'end_time',
            'duration_minutes',
            'questions_per_minute',
            'efficiency_score',
            'final_confidence'
        ]
    
    def get_duration_minutes(self, obj):
        """Calcule la durée en minutes."""
        return obj.duration_minutes()
    
    def get_questions_per_minute(self, obj):
        """Calcule le nombre de questions par minute."""
        duration = obj.duration_minutes()
        if duration and duration > 0:
            return round(obj.questions_asked / duration, 2)
        return 0


class PsychometricAssessmentSerializer(serializers.Serializer):
    """
    Serializer pour démarrer une évaluation psychométrique.
    """
    session_id = serializers.CharField(
        max_length=64,
        required=False,
        help_text="Identifiant unique de session (généré si non fourni)"
    )
    
    user_preferences = serializers.DictField(
        required=False,
        help_text="Préférences utilisateur pour l'évaluation"
    )
    
    assessment_type = serializers.ChoiceField(
        choices=['full', 'quick', 'focused'],
        default='full',
        help_text="Type d'évaluation: complète (20-25 questions), rapide (10-15 questions), focalisée (5-8 questions)"
    )


class PsychometricResultSerializer(serializers.Serializer):
    """
    Serializer pour les résultats complets d'évaluation.
    """
    profile = PsychometricProfileSerializer(read_only=True)
    session = AdaptiveSessionSerializer(read_only=True)
    recommendations = serializers.ListField(
        child=serializers.CharField(),
        read_only=True,
        help_text="Recommandations de carrière basées sur le profil"
    )
    
    next_steps = serializers.ListField(
        child=serializers.CharField(),
        read_only=True,
        help_text="Prochaines étapes suggérées"
    )
    
    completion_badge = serializers.CharField(
        read_only=True,
        help_text="Badge obtenu après complétion"
    )


class RIASECDimensionSerializer(serializers.Serializer):
    """
    Serializer pour les dimensions RIASEC.
    """
    code = serializers.ChoiceField(choices=RIASECDimension.choices)
    name = serializers.CharField()
    description = serializers.CharField()
    typical_careers = serializers.ListField(child=serializers.CharField())
    
    def validate_code(self, value):
        """Validation du code de dimension."""
        valid_codes = [choice[0] for choice in RIASECDimension.choices]
        if value not in valid_codes:
            raise serializers.ValidationError(
                f"Le code doit être parmi {valid_codes}"
            )
        return value
