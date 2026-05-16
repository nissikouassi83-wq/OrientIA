"""
Vues psychométriques OrientIA - RIASEC+ avec IA adaptative.
API endpoints pour évaluation de personnalité professionnelle.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Avg, Count, Q
from .psychometric_models import (
    PsychometricQuestion, 
    PsychometricResponse, 
    PsychometricProfile, 
    AdaptiveSession
)
from .serializers import (
    PsychometricQuestionSerializer,
    PsychometricResponseSerializer,
    PsychometricProfileSerializer,
    AdaptiveSessionSerializer
)
import uuid
import random
import numpy as np


class PsychometricQuestionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Endpoint pour les questions psychométriques adaptatives.
    Fournit des questions basées sur le profil utilisateur.
    """
    queryset = PsychometricQuestion.objects.filter(is_active=True)
    serializer_class = PsychometricQuestionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def adaptive_next(self, request):
        """
        Retourne la question suivante adaptée au profil.
        Utilise l'IA pour optimiser la séquence.
        """
        user = request.user
        session_id = request.query_params.get('session_id')
        
        if not session_id:
            session_id = str(uuid.uuid4())
            AdaptiveSession.objects.create(
                user=user,
                session_id=session_id
            )
        
        session = get_object_or_404(AdaptiveSession, 
                                    user=user, 
                                    session_id=session_id)
        
        # Récupérer les réponses précédentes
        previous_responses = PsychometricResponse.objects.filter(
            user=user,
            session_id=session_id
        ).select_related('question')
        
        # Logique adaptative simple (à améliorer avec ML)
        next_question = self._get_adaptive_question(user, previous_responses)
        
        if not next_question:
            # Compléter la session et générer le profil
            profile = self._generate_psychometric_profile(user, session_id, session)
            session.is_completed = True
            session.end_time = timezone.now()
            session.final_confidence = profile.confidence_rating
            session.save()
            
            return Response({
                'completed': True,
                'profile': PsychometricProfileSerializer(profile).data,
                'session_id': session_id
            })
        
        # Mettre à jour la session
        session.questions_asked += 1
        session.save()
        
        return Response({
            'question': PsychometricQuestionSerializer(next_question).data,
            'session_id': session_id,
            'question_number': session.questions_asked,
            'estimated_remaining': max(1, self._estimate_remaining_questions(session))
        })
    
    def _get_adaptive_question(self, user, previous_responses):
        """
        Logique adaptative pour sélectionner la question suivante.
        Basée sur les réponses précédentes et le temps de réponse.
        """
        answered_questions = [r.question.id for r in previous_responses]
        
        # Analyser les tendances des réponses
        dimension_scores = {}
        for response in previous_responses:
            dim = response.question.dimension
            if dim not in dimension_scores:
                dimension_scores[dim] = []
            dimension_scores[dim].append(response.response_value)
        
        # Calculer les moyennes par dimension
        avg_scores = {}
        for dim, scores in dimension_scores.items():
            avg_scores[dim] = np.mean(scores)
        
        # Stratégie adaptative :
        # 1. Si une dimension est faible, poser plus de questions
        # 2. Adapter la difficulté selon la vitesse de réponse
        # 3. Équilibrer les dimensions
        
        available_questions = PsychometricQuestion.objects.filter(
            is_active=True
        ).exclude(id__in=answered_questions)
        
        if not available_questions.exists():
            return None
        
        # Prioriser les dimensions faibles
        if avg_scores:
            min_score_dim = min(avg_scores, key=avg_scores.get)
            available_questions = available_questions.filter(
                dimension=min_score_dim
            )
        
        # Si toujours des questions, choisir selon le poids adaptatif
        if available_questions.exists():
            # Pondération par poids adaptatif et difficulté
            questions = list(available_questions)
            weights = []
            
            for q in questions:
                # Facteur de poids adaptatif
                weight = q.adaptive_weight
                
                # Ajuster selon les réponses précédentes
                if q.dimension in avg_scores:
                    # Réduire le poids si le score est déjà élevé
                    weight *= (1 - avg_scores[q.dimension] / 5.0)
                
                # Ajuster selon le temps de réponse moyen
                avg_response_time = np.mean([
                    r.response_time for r in previous_responses
                ]) if previous_responses else 30.0
                
                if avg_response_time < 20:  # Réponses rapides
                    weight *= 1.2  # Augmenter la difficulté
                elif avg_response_time > 40:  # Réponses lentes
                    weight *= 0.8  # Réduire la difficulté
                
                weights.append(weight)
            
            # Sélection pondérée aléatoire
            total_weight = sum(weights)
            if total_weight > 0:
                probabilities = [w/total_weight for w in weights]
                return np.random.choice(questions, p=probabilities)
        
        # Fallback : question aléatoire
        return random.choice(available_questions)
    
    def _estimate_remaining_questions(self, session):
        """Estime le nombre de questions restantes."""
        # Basé sur l'efficacité actuelle
        if session.questions_asked == 0:
            return 20  # Estimation initiale
        
        # Adapter selon l'efficacité de la session
        efficiency_factor = session.efficiency_score
        base_remaining = max(5, 25 - session.questions_asked)
        
        return max(1, int(base_remaining * efficiency_factor))
    
    def _generate_psychometric_profile(self, user, session_id, session=None):
        """
        Génère le profil RIASEC+ à partir des réponses.
        Utilise l'IA pour optimiser les scores.
        """
        responses = PsychometricResponse.objects.filter(
            user=user,
            session_id=session_id
        ).select_related('question')
        
        # Calculer les scores par dimension
        dimension_scores = {}
        dimension_counts = {}
        
        for response in responses:
            dim = response.question.dimension
            if dim not in dimension_scores:
                dimension_scores[dim] = []
                dimension_counts[dim] = 0
            
            # Pondérer par la confiance de la réponse
            weighted_score = response.response_value * response.confidence_score
            dimension_scores[dim].append(weighted_score)
            dimension_counts[dim] += 1
        
        # Normaliser les scores sur 100
        normalized_scores = {}
        for dim in ['R', 'I', 'A', 'S', 'E', 'C']:
            if dim in dimension_scores and dimension_counts[dim] > 0:
                avg_score = np.mean(dimension_scores[dim])
                # Normaliser en tenant compte du nombre de réponses
                count_factor = min(1.0, dimension_counts[dim] / 3.0)  # 3 réponses minimum
                normalized_scores[dim] = (avg_score / 5.0) * 100 * count_factor
            else:
                normalized_scores[dim] = 0.0
        
        # Créer ou mettre à jour le profil
        profile, created = PsychometricProfile.objects.update_or_create(
            user=user,
            defaults={
                'realistic_score': normalized_scores.get('R', 0.0),
                'investigative_score': normalized_scores.get('I', 0.0),
                'artistic_score': normalized_scores.get('A', 0.0),
                'social_score': normalized_scores.get('S', 0.0),
                'enterprising_score': normalized_scores.get('E', 0.0),
                'conventional_score': normalized_scores.get('C', 0.0),
                'completion_time': (timezone.now() - session.start_time).total_seconds() / 60 if session else 0,
                'adaptive_efficiency': session.efficiency_score if session else 1.0,
                'confidence_rating': min(0.95, 0.7 + (session.questions_asked / 30.0)) if session else 0.7
            }
        )

        if not created:
            # Mettre à jour les scores
            profile.realistic_score = normalized_scores.get('R', 0.0)
            profile.investigative_score = normalized_scores.get('I', 0.0)
            profile.artistic_score = normalized_scores.get('A', 0.0)
            profile.social_score = normalized_scores.get('S', 0.0)
            profile.enterprising_score = normalized_scores.get('E', 0.0)
            profile.conventional_score = normalized_scores.get('C', 0.0)
            profile.completion_time = (timezone.now() - session.start_time).total_seconds() / 60 if session else 0
            profile.adaptive_efficiency = session.efficiency_score if session else 1.0
            profile.confidence_rating = min(0.95, 0.7 + (session.questions_asked / 30.0)) if session else 0.7
            profile.save()
        
        # Déterminer les dimensions primaires et secondaires
        top_dimensions = profile.get_top_dimensions(3)
        if top_dimensions:
            profile.primary_dimension = top_dimensions[0][0]
            if len(top_dimensions) > 1:
                profile.secondary_dimension = top_dimensions[1][0]
            profile.save()
        
        return profile


class PsychometricResponseViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour soumettre les réponses psychométriques.
    Valide et stocke les réponses avec tracking adaptatif.
    """
    queryset = PsychometricResponse.objects.all()
    serializer_class = PsychometricResponseSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        """
        Crée une réponse psychométrique avec tracking adaptatif.
        Calcule la confiance et met à jour la session.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        session_id = request.data.get('session_id')
        question_id = request.data.get('question')
        response_value = request.data.get('response_value')
        response_time = request.data.get('response_time', 30.0)
        
        # Validation de la session
        try:
            session = AdaptiveSession.objects.get(
                user=user,
                session_id=session_id
            )
        except AdaptiveSession.DoesNotExist:
            return Response(
                {'error': 'Session invalide'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validation de la question
        try:
            question = PsychometricQuestion.objects.get(id=question_id)
        except PsychometricQuestion.DoesNotExist:
            return Response(
                {'error': 'Question invalide'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calculer la confiance de la réponse
        confidence = self._calculate_response_confidence(
            user, question, response_value, response_time, session
        )
        
        # Créer la réponse
        response = serializer.save(
            user=user,
            confidence_score=confidence,
            response_time=response_time
        )
        
        # Mettre à jour l'efficacité de la session
        self._update_session_efficiency(session, response_time)
        
        return Response(
            PsychometricResponseSerializer(response).data,
            status=status.HTTP_201_CREATED
        )
    
    def _calculate_response_confidence(self, user, question, response_value, response_time, session):
        """
        Calcule la confiance de la réponse basée sur plusieurs facteurs.
        """
        confidence = 0.5  # Base
        
        # Facteur 1: Temps de réponse
        expected_time = question.response_time_avg
        if response_time <= expected_time * 0.5:
            confidence += 0.2  # Très rapide
        elif response_time <= expected_time:
            confidence += 0.1  # Normal
        elif response_time <= expected_time * 2:
            confidence -= 0.1  # Lent
        else:
            confidence -= 0.2  # Très lent
        
        # Facteur 2: Consistance avec les réponses précédentes
        previous_responses = PsychometricResponse.objects.filter(
            user=user,
            question__dimension=question.dimension,
            session_id=session.session_id
        ).exclude(id__in=[question.id])
        
        if previous_responses.exists():
            avg_previous = previous_responses.aggregate(
                avg=Avg('response_value')
            )['avg'] or 3.0
            
            # Plus la réponse est consistante, plus la confiance augmente
            consistency = 1 - abs(response_value - avg_previous) / 4.0
            confidence += consistency * 0.2
        
        # Facteur 3: Difficulté de la question
        if question.difficulty_level <= 2:
            confidence += 0.1  # Question facile = plus de confiance
        elif question.difficulty_level >= 4:
            confidence -= 0.1  # Question difficile = moins de confiance
        
        return max(0.1, min(1.0, confidence))
    
    def _update_session_efficiency(self, session, response_time):
        """
        Met à jour l'efficacité de la session adaptative.
        """
        # Calculer le temps moyen de réponse
        all_responses = PsychometricResponse.objects.filter(
            session_id=session.session_id
        )
        
        if all_responses.exists():
            avg_time = all_responses.aggregate(
                avg=Avg('response_time')
            )['avg'] or 30.0
            
            # Efficacité basée sur le temps de réponse
            # Moins de 20 secondes = très efficace, plus de 60 secondes = peu efficace
            if avg_time <= 20:
                efficiency = 1.2
            elif avg_time <= 30:
                efficiency = 1.0
            elif avg_time <= 45:
                efficiency = 0.8
            else:
                efficiency = 0.6
            
            session.efficiency_score = efficiency
            session.save()


class PsychometricProfileViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Endpoint pour consulter les profils psychométriques.
    Fournit les résultats RIASEC+ avec analyses.
    """
    serializer_class = PsychometricProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return PsychometricProfile.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_profile(self, request):
        """
        Retourne le profil psychométrique de l'utilisateur courant.
        """
        profile = get_object_or_404(
            PsychometricProfile,
            user=request.user
        )
        serializer = self.get_serializer(profile)
        
        # Ajouter des analyses supplémentaires
        data = serializer.data
        data['analysis'] = self._get_profile_analysis(profile)
        data['career_suggestions'] = self._get_career_suggestions(profile)
        
        return Response(data)
    
    def _get_profile_analysis(self, profile):
        """
        Analyse détaillée du profil RIASEC+.
        """
        top_dims = profile.get_top_dimensions(3)
        
        analysis = {
            'dominant_traits': [
                {
                    'dimension': dim[0],
                    'name': dim[2],
                    'score': round(dim[1], 1),
                    'description': self._get_dimension_description(dim[0])
                }
                for dim in top_dims
            ],
            'personality_type': self._determine_personality_type(profile),
            'work_preferences': self._get_work_preferences(profile),
            'strengths': self._get_strengths(profile),
            'development_areas': self._get_development_areas(profile)
        }
        
        return analysis
    
    def _get_dimension_description(self, dimension):
        """Description textuelle des dimensions RIASEC."""
        descriptions = {
            'R': 'Préfère les activités pratiques, concrètes et manuelles',
            'I': 'Aime l\'observation, l\'investigation et la résolution de problèmes',
            'A': 'Créatif, imaginatif et attiré par l\'expression artistique',
            'S': 'Orienté vers les relations humaines et l\'aide aux autres',
            'E': 'Leadership, persuasion et orientation vers les résultats',
            'C': 'Organisé, méthodique et préfère les structures claires'
        }
        return descriptions.get(dimension, '')
    
    def _determine_personality_type(self, profile):
        """Détermine le type de personnalité combiné."""
        primary = profile.primary_dimension
        secondary = profile.secondary_dimension
        
        if primary and secondary:
            return f"{primary}{secondary}"
        elif primary:
            return f"{primary}XX"
        else:
            return "XXXX"
    
    def _get_work_preferences(self, profile):
        """Préférences de travail basées sur le profil."""
        preferences = []
        
        if profile.realistic_score > 60:
            preferences.append("Environnement pratique et concret")
        if profile.investigative_score > 60:
            preferences.append("Recherche et analyse")
        if profile.artistic_score > 60:
            preferences.append("Créativité et innovation")
        if profile.social_score > 60:
            preferences.append("Travail d'équipe et contact humain")
        if profile.enterprising_score > 60:
            preferences.append("Leadership et prise d'initiative")
        if profile.conventional_score > 60:
            preferences.append("Structure et organisation")
        
        return preferences
    
    def _get_strengths(self, profile):
        """Forces principales basées sur les scores élevés."""
        strengths = []
        top_dims = profile.get_top_dimensions(2)
        
        for dim in top_dims:
            if dim[1] > 70:
                strengths.append(self._get_dimension_strength(dim[0]))
        
        return strengths
    
    def _get_dimension_strength(self, dimension):
        """Force spécifique par dimension."""
        strengths = {
            'R': 'Excellente capacité à travailler avec des outils et équipements',
            'I': 'Forte capacité d\'analyse et de résolution de problèmes complexes',
            'A': 'Grande créativité et pensée innovante',
            'S': 'Compétences interpersonnelles développées et empathie',
            'E': 'Leadership naturel et capacité à motiver les autres',
            'C': 'Fiabilité, organisation et respect des procédures'
        }
        return strengths.get(dimension, '')
    
    def _get_development_areas(self, profile):
        """Axes d'amélioration basés sur les scores faibles."""
        areas = []
        bottom_dims = sorted([
            ('R', profile.realistic_score),
            ('I', profile.investigative_score),
            ('A', profile.artistic_score),
            ('S', profile.social_score),
            ('E', profile.enterprising_score),
            ('C', profile.conventional_score)
        ], key=lambda x: x[1])[:2]
        
        for dim in bottom_dims:
            if dim[1] < 40:
                areas.append(self._get_dimension_development(dim[0]))
        
        return areas
    
    def _get_dimension_development(self, dimension):
        """Suggestion de développement par dimension."""
        developments = {
            'R': 'Développer les compétences pratiques et manuelles',
            'I': 'Améliorer les capacités d\'analyse critique',
            'A': 'Explorer la créativité et l\'expression artistique',
            'S': 'Travailler sur les compétences de communication',
            'E': 'Développer le leadership et la prise de risque',
            'C': 'Renforcer l\'organisation et la planification'
        }
        return developments.get(dimension, '')
    
    def _get_career_suggestions(self, profile):
        """Suggestions de carrière basées sur le profil RIASEC+."""
        # Logique de matching simplifiée (à améliorer avec embeddings)
        suggestions = []
        
        primary = profile.primary_dimension
        secondary = profile.secondary_dimension
        
        # Mapping RIASEC vers familles de métiers
        career_families = {
            'R': ['Ingénieur', 'Technicien', 'Mécanicien', 'Architecte'],
            'I': ['Chercheur', 'Analyste', 'Scientifique', 'Médecin'],
            'A': ['Designer', 'Artiste', 'Écrivain', 'Photographe'],
            'S': ['Enseignant', 'Conseiller', 'Infirmier', 'Assistant social'],
            'E': ['Manager', 'Commercial', 'Entrepreneur', 'Consultant'],
            'C': ['Comptable', 'Administrateur', 'Analyste financier', 'Secrétaire']
        }
        
        # Ajouter les suggestions basées sur la dimension primaire
        if primary in career_families:
            suggestions.extend(career_families[primary][:2])
        
        # Ajouter les suggestions basées sur la dimension secondaire
        if secondary and secondary in career_families:
            suggestions.extend(career_families[secondary][:1])
        
        return list(set(suggestions))[:5]  # Maximum 5 suggestions uniques


class AdaptiveSessionViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour gérer les sessions adaptatives.
    Crée et suit les sessions d'évaluation personnalisées.
    """
    queryset = AdaptiveSession.objects.all()
    serializer_class = AdaptiveSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filtrer par utilisateur connecté."""
        return AdaptiveSession.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        import uuid
        session = AdaptiveSession.objects.create(
            user=request.user,
            session_id=str(uuid.uuid4()),
        )
        return Response(
            self.get_serializer(session).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Marquer la session comme terminée."""
        session = self.get_object()
        session.is_completed = True
        session.end_time = timezone.now()
        session.save()
        
        return Response({
            'message': 'Session terminée avec succès',
            'session_id': session.session_id
        })
    
    @action(detail=True, methods=['get'])
    def next_question(self, request, pk=None):
        """Obtenir la prochaine question adaptative."""
        session = self.get_object()
        
        # Logique adaptative simple (à améliorer avec IA)
        next_question = self.get_next_adaptive_question(session)
        
        if next_question:
            serializer = PsychometricQuestionSerializer(next_question)
            return Response(serializer.data)
        else:
            return Response({
                'message': 'Aucune question disponible',
                'session_complete': True
            })
    
    def get_next_adaptive_question(self, session):
        """Logique pour sélectionner la prochaine question."""
        # Implémentation simple - à améliorer avec IA
        answered_questions = session.responses.values_list('question_id', flat=True)
        
        next_question = PsychometricQuestion.objects.filter(
            is_active=True
        ).exclude(
            id__in=answered_questions
        ).order_by('difficulty_level').first()
        
        return next_question
