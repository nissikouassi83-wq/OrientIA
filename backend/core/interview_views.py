"""
Vues de simulation d'entretien OrientIA - Phase 3.
API endpoints pour transcription vocale et feedback IA prédictif.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.files.base import ContentFile
from django.db.models import Avg, Count, Q
import json
import uuid
import numpy as np
from .interview_models import (
    InterviewTemplate,
    InterviewQuestion,
    InterviewSession,
    InterviewResponse,
    InterviewFeedback
)
from .serializers import (
    InterviewTemplateSerializer,
    InterviewQuestionSerializer,
    InterviewSessionSerializer,
    InterviewResponseSerializer,
    InterviewFeedbackSerializer
)


class InterviewTemplateViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Endpoint pour les templates d'entretiens.
    Fournit les bases pour les simulations.
    """
    queryset = InterviewTemplate.objects.filter(is_active=True)
    serializer_class = InterviewTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def recommended(self, request):
        """
        Retourne les templates recommandés basés sur le profil utilisateur.
        Utilise les embeddings pour matching sémantique.
        """
        user = request.user
        
        # Récupérer le profil psychométrique si disponible
        try:
            from .psychometric_models import PsychometricProfile
            profile = PsychometricProfile.objects.get(user=user)
            user_embedding = profile.embedding
        except:
            user_embedding = None
        
        # Filtrer par catégorie si spécifiée
        category = request.query_params.get('category')
        difficulty = request.query_params.get('difficulty')
        
        queryset = self.queryset
        
        if category:
            queryset = queryset.filter(job_category__icontains=category)
        
        if difficulty:
            queryset = queryset.filter(difficulty_level=difficulty)
        
        # TODO: Implémenter matching vectoriel quand disponible
        # Pour l'instant, retourner les plus récents
        templates = queryset.order_by('-created_at')[:10]
        
        serializer = self.get_serializer(templates, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def start_interview(self, request, pk=None):
        """
        Démarre une nouvelle session d'entretien.
        Crée la session et retourne la première question.
        """
        user = request.user
        template = get_object_or_404(InterviewTemplate, pk=pk)
        
        # Créer la session
        session_id = str(uuid.uuid4())
        session = InterviewSession.objects.create(
            user=user,
            template=template,
            session_id=session_id,
            total_questions=template.questions.count()
        )
        
        # Récupérer la première question
        first_question = template.questions.first()
        
        return Response({
            'session_id': session_id,
            'session': InterviewSessionSerializer(session).data,
            'question': InterviewQuestionSerializer(first_question).data if first_question else None,
            'total_questions': session.total_questions,
            'estimated_duration': template.estimated_duration
        })


class InterviewSessionViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour gérer les sessions d'entretien.
    Suivi de progression et transcription.
    """
    queryset = InterviewSession.objects.all()
    serializer_class = InterviewSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return InterviewSession.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def active_session(self, request):
        """
        Retourne la session active de l'utilisateur.
        """
        active_session = InterviewSession.objects.filter(
            user=request.user,
            is_completed=False
        ).first()
        
        if not active_session:
            return Response({'active': False})
        
        serializer = self.get_serializer(active_session)
        return Response({
            'active': True,
            'session': serializer.data
        })
    
    @action(detail=True, methods=['get'])
    def next_question(self, request, pk=None):
        """
        Retourne la question suivante dans la séquence.
        Logique adaptative basée sur les performances.
        """
        session = get_object_or_404(InterviewSession, pk=pk, user=request.user)
        
        if session.is_completed:
            return Response(
                {'error': 'Session déjà complétée'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier si on peut passer à la question suivante
        current_response = InterviewResponse.objects.filter(
            session=session,
            question__order_index=session.current_question_index
        ).first()
        
        if not current_response and session.current_question_index > 0:
            return Response(
                {'error': 'Réponse actuelle manquante'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Passer à la question suivante
        next_index = session.current_question_index + 1
        next_question = InterviewQuestion.objects.filter(
            template=session.template,
            order_index=next_index
        ).first()
        
        if not next_question:
            # Compléter la session
            return self._complete_session(session)
        
        # Mettre à jour l'index
        session.current_question_index = next_index
        session.save()
        
        return Response({
            'question': InterviewQuestionSerializer(next_question).data,
            'question_number': next_index + 1,
            'total_questions': session.total_questions,
            'progress_percentage': ((next_index + 1) / session.total_questions) * 100
        })
    
    def _complete_session(self, session):
        """
        Compléte la session et génère le feedback final.
        """
        # Calculer le score global
        responses = InterviewResponse.objects.filter(session=session)
        
        if responses.exists():
            # Moyenne des scores de contenu
            content_scores = [r.content_score for r in responses if r.content_score is not None]
            overall_score = np.mean(content_scores) if content_scores else 0.0
            
            # Calculer la confiance moyenne
            confidence_scores = [r.confidence_score for r in responses]
            avg_confidence = np.mean(confidence_scores) if confidence_scores else 0.5
            
            session.overall_score = overall_score
            session.confidence_level = avg_confidence
            session.is_completed = True
            session.end_time = timezone.now()
            session.save()
            
            # Générer le feedback détaillé
            feedback = self._generate_detailed_feedback(session, responses)
            
            return Response({
                'completed': True,
                'session': InterviewSessionSerializer(session).data,
                'feedback': InterviewFeedbackSerializer(feedback).data,
                'overall_score': overall_score,
                'confidence_level': avg_confidence
            })
        
        return Response(
            {'error': 'Aucune réponse trouvée'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    def _generate_detailed_feedback(self, session, responses):
        """
        Génère le feedback détaillé avec IA prédictive.
        Analyse les performances et donne des recommandations.
        """
        # Calculer les scores par catégorie
        technical_questions = responses.filter(
            question__question_type__in=['CODE', 'TECHNICAL']
        )
        behavioral_questions = responses.filter(
            question__question_type__in=['OPEN', 'SCENARIO']
        )
        
        # Scores techniques
        tech_scores = [r.content_score for r in technical_questions if r.content_score is not None]
        technical_accuracy = np.mean(tech_scores) if tech_scores else 0.0
        
        # Scores comportementaux
        behavior_scores = [r.content_score for r in behavioral_questions if r.content_score is not None]
        communication_score = np.mean(behavior_scores) if behavior_scores else 0.0
        
        # Score de résolution de problèmes (basé sur les questions scénario)
        scenario_questions = responses.filter(question__question_type='SCENARIO')
        scenario_scores = [r.content_score for r in scenario_questions if r.content_score is not None]
        problem_solving_score = np.mean(scenario_scores) if scenario_scores else 0.0
        
        # Score d'adéquation culturelle (basé sur les mots-clés)
        cultural_keywords = ['équipe', 'collaboration', 'communication', 'respect', 'valeurs']
        cultural_matches = 0
        total_keywords = 0
        
        for response in responses:
            if response.keyword_detection:
                detected = response.keyword_detection.get('detected_keywords', [])
                total_keywords += len(cultural_keywords)
                cultural_matches += len(set(detected) & set(cultural_keywords))
        
        cultural_fit_score = (cultural_matches / total_keywords * 100) if total_keywords > 0 else 0.0
        
        # Identifier les forces et améliorations
        strength_areas = []
        improvement_areas = []
        
        all_scores = [technical_accuracy, communication_score, problem_solving_score, cultural_fit_score]
        score_names = ['Technique', 'Communication', 'Résolution de problèmes', 'Adéquation culturelle']
        
        for i, score in enumerate(all_scores):
            if score >= 80:
                strength_areas.append(f"Excellente performance en {score_names[i]}")
            elif score >= 60:
                strength_areas.append(f"Bonne performance en {score_names[i]}")
            elif score < 40:
                improvement_areas.append(f"À améliorer en {score_names[i]}")
        
        # Générer les conseils pour le prochain entretien
        next_interview_tips = []
        
        if technical_accuracy < 70:
            next_interview_tips.append("Réviser les concepts techniques fondamentaux")
        
        if communication_score < 70:
            next_interview_tips.append("Pratiquer la structuration des réponses (méthode STAR)")
        
        if problem_solving_score < 70:
            next_interview_tips.append("Travailler sur des cas pratiques et algorithmes")
        
        if cultural_fit_score < 70:
            next_interview_tips.append("Renseigner-vous sur la culture de l'entreprise")
        
        # Créer le feedback
        feedback, created = InterviewFeedback.objects.update_or_create(
            session=session,
            defaults={
                'communication_score': communication_score,
                'technical_accuracy': technical_accuracy,
                'problem_solving_score': problem_solving_score,
                'cultural_fit_score': cultural_fit_score,
                'strength_areas': strength_areas,
                'improvement_areas': improvement_areas,
                'next_interview_tips': next_interview_tips,
                'recommended_preparation': {
                    'technical_topics': self._get_technical_topics(session.template),
                    'behavioral_questions': self._get_behavioral_preparation(session.template),
                    'company_research': 'Valeurs, produits, actualités'
                },
                'overall_feedback': self._generate_overall_feedback(session.overall_score)
            }
        )
        
        return feedback
    
    def _get_technical_topics(self, template):
        """Sujets techniques à réviser."""
        topics = []
        
        if 'développeur' in template.job_title.lower():
            topics.extend(['Algorithmes', 'Structures de données', 'Design patterns'])
        
        if 'data' in template.job_title.lower():
            topics.extend(['SQL', 'Python/R', 'Statistiques', 'Machine Learning'])
        
        if 'manager' in template.job_title.lower():
            topics.extend(['Gestion de projet', 'KPIs', 'Leadership'])
        
        return topics
    
    def _get_behavioral_preparation(self, template):
        """Questions comportementales à préparer."""
        questions = [
            "Parlez-moi d'un défi que vous avez surmonté",
            "Comment gérez-vous les conflits d'équipe ?",
            "Décrivez un projet dont vous êtes particulièrement fier"
        ]
        
        if template.interview_type == 'BEHAVIORAL':
            questions.extend([
                "Quelle est votre plus grande force ?",
                "Quelle est votre plus grande faiblesse ?",
                "Pourquoi voulez-vous travailler ici ?"
            ])
        
        return questions
    
    def _generate_overall_feedback(self, overall_score):
        """Génère le feedback global basé sur le score."""
        if overall_score >= 85:
            return "Performance exceptionnelle ! Vous êtes prêt pour des entretiens de haut niveau."
        elif overall_score >= 70:
            return "Très bonne performance. Quelques ajustements mineurs vous mettront au niveau supérieur."
        elif overall_score >= 55:
            return "Performance correcte. La pratique régulière vous aidera à vous améliorer."
        else:
            return "Performance en dessous de la moyenne. Je vous recommande une préparation intensive."


class InterviewResponseViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour soumettre les réponses d'entretien.
    Gère l'audio, transcription et feedback IA.
    """
    queryset = InterviewResponse.objects.all()
    serializer_class = InterviewResponseSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        """
        Crée une réponse d'entretien avec transcription audio.
        Appelle Whisper pour la transcription et l'IA pour le feedback.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        session_id = request.data.get('session_id')
        question_id = request.data.get('question')
        audio_file = request.FILES.get('audio_file')
        response_time = request.data.get('response_time', 0)
        
        # Validation de la session
        try:
            session = InterviewSession.objects.get(
                session_id=session_id,
                user=request.user
            )
        except InterviewSession.DoesNotExist:
            return Response(
                {'error': 'Session invalide'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validation de la question
        try:
            question = InterviewQuestion.objects.get(id=question_id)
        except InterviewQuestion.DoesNotExist:
            return Response(
                {'error': 'Question invalide'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Transcription audio avec Whisper (simulation)
        transcription = ""
        confidence_score = 0.8
        
        if audio_file:
            transcription, confidence_score = self._transcribe_audio(audio_file)
        
        # Analyse du contenu avec IA
        content_analysis = self._analyze_response_content(
            transcription, question, response_time
        )
        
        # Créer la réponse
        response = serializer.save(
            session=session,
            question=question,
            transcription=transcription,
            confidence_score=confidence_score,
            response_time=response_time,
            **content_analysis
        )
        
        return Response(
            InterviewResponseSerializer(response).data,
            status=status.HTTP_201_CREATED
        )
    
    def _transcribe_audio(self, audio_file):
        """
        Transcrit l'audio avec Whisper (simulation).
        En production, appeler le vrai service Whisper.
        """
        # Simulation de transcription Whisper
        # En production: 
        # import whisper
        # model = whisper.load_model("base")
        # result = model.transcribe(audio_file.temporary_file_path())
        # return result["text"], result.get("avg_logprob", 0.5)
        
        # Pour l'instant, simulation basique
        file_size = audio_file.size
        duration_estimate = file_size / 16000  # Estimation très basique
        
        mock_transcription = "Ceci est une transcription simulée de l'audio. En production, Whisper transcrira le véritable contenu audio du candidat."
        
        confidence = min(0.95, 0.7 + (duration_estimate / 60))
        
        return mock_transcription, confidence
    
    def _analyze_response_content(self, transcription, question, response_time):
        """
        Analyse le contenu de la réponse avec IA.
        Évalue la pertinence, la clarté et les mots-clés.
        """
        analysis = {}
        
        # Score de contenu (basé sur la longueur et la pertinence)
        word_count = len(transcription.split())
        
        if word_count < 10:
            content_score = 30.0  # Trop court
        elif word_count < 30:
            content_score = 60.0  # Court mais acceptable
        elif word_count < 100:
            content_score = 85.0  # Bonne longueur
        else:
            content_score = 75.0  # Trop long, risque de bavardage
        
        # Ajuster selon le temps de réponse
        if response_time > question.max_response_time:
            content_score *= 0.8  # Pénalité pour temps dépassé
        elif response_time < question.max_response_time * 0.3:
            content_score *= 0.9  # Trop rapide, peut être imprécis
        
        # Score de clarté (basé sur la structure)
        clarity_indicators = ['parce que', 'donc', 'ainsi', 'premièrement', 'deuxièmement']
        clarity_score = min(100.0, sum(10 for indicator in clarity_indicators if indicator in transcription.lower()))
        
        # Score de pertinence (basé sur les mots-clés attendus)
        expected_keywords = question.expected_keywords or []
        detected_keywords = []
        
        for keyword in expected_keywords:
            if keyword.lower() in transcription.lower():
                detected_keywords.append(keyword)
        
        if expected_keywords:
            relevance_score = (len(detected_keywords) / len(expected_keywords)) * 100
        else:
            relevance_score = 70.0  # Valeur par défaut si pas de mots-clés
        
        # Générer le feedback textuel
        feedback_parts = []
        
        if content_score >= 80:
            feedback_parts.append("Réponse complète et bien structurée")
        elif content_score >= 60:
            feedback_parts.append("Réponse correcte mais pourrait être plus détaillée")
        else:
            feedback_parts.append("Réponse trop brève, développez davantage")
        
        if clarity_score >= 70:
            feedback_parts.append("Expression claire et structurée")
        else:
            feedback_parts.append("Travaillez la structure de vos réponses")
        
        if relevance_score >= 80:
            feedback_parts.append("Excellente pertinence par rapport à la question")
        elif relevance_score >= 60:
            feedback_parts.append("Pertinence correcte")
        else:
            feedback_parts.append("Réponse pourrait être plus ciblée")
        
        # Suggestions d'amélioration
        improvement_suggestions = []
        
        if content_score < 70:
            improvement_suggestions.append("Donnez plus de détails et exemples concrets")
        
        if clarity_score < 60:
            improvement_suggestions.append("Utilisez la méthode STAR (Situation, Tâche, Action, Résultat)")
        
        if relevance_score < 70:
            improvement_suggestions.append("Concentrez-vous sur les mots-clés de la question")
        
        analysis.update({
            'content_score': round(content_score, 1),
            'clarity_score': round(clarity_score, 1),
            'relevance_score': round(relevance_score, 1),
            'keyword_detection': {
                'expected_keywords': expected_keywords,
                'detected_keywords': detected_keywords,
                'match_percentage': relevance_score
            },
            'feedback_text': ' | '.join(feedback_parts),
            'improvement_suggestions': improvement_suggestions,
            'is_sufficient': content_score >= 60 and relevance_score >= 60
        })
        
        return analysis
