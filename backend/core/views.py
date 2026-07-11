"""
Vues API — inscription, JWT, upload CV (NLP + thread), recommandations, dashboard.
"""
import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from core.models import CoachMessage, Job, JobApplication, OnboardingProgress, Profile, Recommendation, Skill
from core.serializers import (
    CoachMessageSerializer,
    CVUploadSerializer,
    JobApplicationSerializer,
    JobSerializer,
    OnboardingProgressSerializer,
    ProfileSerializer,
    UserRegistrationSerializer,
    UserSerializer,
)
from core.services.coach_llm import generer_reponse_coach
from core.services.cv_async import submit_cv_analysis
from core.services.dashboard_service import build_dashboard_payload
from core.services.recommendation_engine import compute_recommendations_for_profile

User = get_user_model()


def get_recommendations(user_profile: Profile, top_k: int | None = None):
    """
    Retourne les métiers les plus pertinents pour un profil (similarité cosinus + skill gap).

    Parameters
    ----------
    user_profile : Profile
        Profil avec embedding à jour après analyse CV.
    top_k : int | None
        Limite de résultats (défaut : ``settings.RECOMMENDATION_TOP_K``).

    Returns
    -------
    list[dict]
        Voir :func:`core.services.recommendation_engine.compute_recommendations_for_profile`.
    """
    if top_k is None:
        top_k = settings.RECOMMENDATION_TOP_K
    return compute_recommendations_for_profile(user_profile, top_k=top_k)


class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ — création de compte (profil créé par signal)."""

    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = UserRegistrationSerializer


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/me/ — utilisateur connecté."""

    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class ProfileDetailView(generics.RetrieveAPIView):
    """GET /api/profile/ — profil du user connecté."""

    serializer_class = ProfileSerializer

    def get_object(self):
        return self.request.user.profile


class CVUploadView(APIView):
    """
    POST /api/profile/upload-cv/ — enregistre le CV et lance l'analyse NLP dans un thread (non bloquant).
    Réponse **202** : ``analysis_status`` = ``PROCESSING`` jusqu'à fin du traitement.
    """

    permission_classes = (IsAuthenticated,)
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        ser = CVUploadSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        fichier = ser.validated_data['cv']

        profil = request.user.profile
        profil.analysis_status = Profile.AnalysisStatus.PROCESSING
        profil.analysis_error = ''
        fichier.seek(0)
        profil.cv.save(fichier.name, fichier, save=False)
        profil.save(
            update_fields=['cv', 'analysis_status', 'analysis_error', 'updated_at'],
        )

        submit_cv_analysis(request.user.pk, profil.cv.name, fichier.name)

        return Response(
            ProfileSerializer(profil, context={'request': request}).data,
            status=status.HTTP_202_ACCEPTED,
        )


class RecommendationListView(APIView):
    """
    GET /api/recommendations/ — métiers les plus proches (similarité cosinus via pgvector).
    Recalcule et synchronise la table Recommendation pour l'utilisateur.
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        try:
            profil = request.user.profile
        except Profile.DoesNotExist:
            return Response(
                {'detail': 'Profil introuvable.', 'results': []},
                status=status.HTTP_200_OK,
            )

        lignes = get_recommendations(profil)
        recs_a_creer = [
            Recommendation(
                user=request.user,
                job=row['job'],
                matching_score=row['matching_score'],
            )
            for row in lignes
        ]

        with transaction.atomic():
            Recommendation.objects.filter(user=request.user).delete()
            if recs_a_creer:
                Recommendation.objects.bulk_create(recs_a_creer)

        ecarts_par_job = {row['job'].pk: row['skill_gap'] for row in lignes}
        stockes = Recommendation.objects.filter(user=request.user).select_related('job').order_by(
            '-matching_score',
        )
        resultats = []
        for rec in stockes:
            resultats.append(
                {
                    'id': rec.id,
                    'matching_score': rec.matching_score,
                    'created_at': rec.created_at,
                    'job': JobSerializer(rec.job, context={'request': request}).data,
                    'skill_gap': ecarts_par_job.get(
                        rec.job_id,
                        {'missing_skills': [], 'formation_suggestions': []},
                    ),
                }
            )

        return Response({'count': len(resultats), 'results': resultats})


class CoachChatView(APIView):
    """
    GET /api/coach/messages/ — historique des échanges.
    POST /api/coach/messages/ — envoi d'un message ; réponse générée par le mock coach (puis LLM).
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        messages = CoachMessage.objects.filter(user=request.user).order_by('created_at')[:300]
        return Response(CoachMessageSerializer(messages, many=True).data)

    def post(self, request, *args, **kwargs):
        contenu = (request.data.get('content') or '').strip()
        if not contenu:
            return Response(
                {'detail': 'Le message ne peut pas être vide.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user_msg = CoachMessage.objects.create(
            user=request.user,
            role=CoachMessage.Role.USER,
            content=contenu,
        )

        historique = list(
            CoachMessage.objects.filter(user=request.user)
            .order_by('-created_at')[:8]
            .values_list('content', flat=True)
        )
        historique.reverse()

        reponse_texte = generer_reponse_coach(contenu, historique[:-1])
        assistant_msg = CoachMessage.objects.create(
            user=request.user,
            role=CoachMessage.Role.ASSISTANT,
            content=reponse_texte,
        )

        return Response(
            {
                'user_message': CoachMessageSerializer(user_msg).data,
                'assistant_message': CoachMessageSerializer(assistant_msg).data,
            },
            status=status.HTTP_201_CREATED,
        )


class JobListView(generics.ListAPIView):
    """GET /api/jobs/ — catalogue des métiers (lecture, authentifié)."""

    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = (IsAuthenticated,)


class OnboardingProgressView(APIView):
    """
    GET/PATCH /api/onboarding/ — wizard 6 étapes (identité, académique, soft skills, RIASEC…).
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        ob, _ = OnboardingProgress.objects.get_or_create(user=request.user)
        return Response(OnboardingProgressSerializer(ob).data)

    def patch(self, request, *args, **kwargs):
        ob, _ = OnboardingProgress.objects.get_or_create(user=request.user)
        serializer = OnboardingProgressSerializer(ob, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        was_completed = ob.completed
        serializer.save()
        ob.refresh_from_db()
        if serializer.validated_data.get('completed') and not was_completed:
            ob.completed_at = timezone.now()
            ob.save(update_fields=['completed_at'])
        return Response(OnboardingProgressSerializer(ob).data)


class JobApplicationListCreateView(generics.ListCreateAPIView):
    """GET/POST /api/applications/ — candidatures Kanban."""

    serializer_class = JobApplicationSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return JobApplication.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        job = serializer.validated_data.get('job')
        title = serializer.validated_data.get('title') or (job.title if job else 'Candidature')
        company = serializer.validated_data.get('company_name') or (job.company if job else '')
        serializer.save(user=self.request.user, title=title, company_name=company)


class JobApplicationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /api/applications/<id>/ — détail candidature."""

    serializer_class = JobApplicationSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return JobApplication.objects.filter(user=self.request.user)


class MarketSalaryBarometerView(APIView):
    """GET /api/market/salary-barometer/ — baromètre salarial (agrégations, placeholder)."""

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        return Response(
            {
                'currency': 'XOF',
                'sectors': [
                    {'code': 'TECH', 'label': 'Tech & numérique', 'median_monthly_xof': 450_000},
                    {'code': 'AGRO', 'label': 'Agro-industrie', 'median_monthly_xof': 320_000},
                    {'code': 'LOG', 'label': 'Logistique', 'median_monthly_xof': 380_000},
                ],
                'note': 'Données illustratives — brancher enquêtes / partenaires RH.',
            }
        )


class MarketOpportunityHeatmapView(APIView):
    """GET /api/market/opportunity-heatmap/ — heatmap géographique (placeholder)."""

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        return Response(
            {
                'regions': [
                    {'name': 'Abidjan', 'districts': ['Plateau', 'Cocody'], 'opportunity_index': 0.82},
                    {'name': 'Bouaké', 'districts': [], 'opportunity_index': 0.45},
                    {'name': 'San-Pédro', 'districts': ['Port'], 'opportunity_index': 0.58},
                ],
                'note': 'Indice 0–1 — à alimenter par offres agrégées et partenaires.',
            }
        )


class DashboardStatsView(APIView):
    """GET /api/dashboard/stats/ — score d'employabilité, secteurs compatibles, compétences marché."""

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        return Response(build_dashboard_payload(request.user))


class CareerPlanView(APIView):
    """GET /api/career-plan/ — plan de carrière personnalisé (timeline + objectif)."""

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        user = request.user
        try:
            profil = user.profile
            score = float(profil.preparation_score or 45)
        except Exception:
            score = 45.0

        recs = list(
            Recommendation.objects.filter(user=user)
            .select_related('job').order_by('-matching_score')[:1]
        )
        objectif_metier = recs[0].job.title if recs else 'Data Analyst Senior'
        objectif_entreprise = recs[0].job.company if recs else 'Orange CI'

        etapes = [
            {
                'id': 1, 'label': 'Analyser mon profil initial',
                'status': 'done', 'detail': 'Complétée · 15 janv. 2026',
                'progress': 1.0, 'icon': 'check',
            },
            {
                'id': 2, 'label': 'Formation SQL Avancé',
                'status': 'current', 'detail': 'En cours · 2/4 semaines',
                'progress': 0.5, 'badge': 'EN COURS', 'icon': 'school',
            },
            {
                'id': 3, 'label': 'Certification Power BI Microsoft',
                'status': 'upcoming', 'detail': 'À venir · Durée estimée : 1 mois',
                'progress': 0.0, 'icon': 'pending',
            },
            {
                'id': 4, 'label': 'Stage ou projet Data',
                'status': 'upcoming', 'detail': 'À planifier · 2–3 mois',
                'progress': 0.0, 'icon': 'pending',
            },
            {
                'id': 5, 'label': f'Candidature {objectif_metier}',
                'status': 'goal', 'detail': 'Objectif final · Janvier 2027',
                'progress': 0.0, 'badge': 'OBJECTIF', 'icon': 'flag',
            },
        ]

        return Response({
            'objectif_principal': {
                'titre': f'{objectif_metier} — {objectif_entreprise}',
                'mois_restants': 18,
                'score_actuel': round(score, 1),
                'score_objectif': 90.0,
                'progression': round(score / 90 * 100, 1),
            },
            'etapes': etapes,
            'last_updated': timezone.now().isoformat(),
        })


class GapAnalysisByJobView(APIView):
    """GET /api/gap-analysis/<job_id>/ — analyse d'écart pour un métier donné."""

    permission_classes = (IsAuthenticated,)

    def get(self, request, job_id, *args, **kwargs):
        try:
            job = Job.objects.get(pk=job_id)
        except Job.DoesNotExist:
            return Response({'detail': 'Métier non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            profil = request.user.profile
            skills_user = {s.name.lower(): s.level for s in profil.skills.all()}
        except Exception:
            skills_user = {}

        requises = job.required_skills or []
        gaps = []
        matching = []
        for skill in requises:
            skill_lower = skill.lower()
            level_user = skills_user.get(skill_lower, 0)
            level_req = 4
            if level_user >= level_req:
                matching.append({'skill': skill, 'level_user': level_user, 'level_required': level_req, 'status': 'ok'})
            elif level_user > 0 and level_req - level_user == 1:
                gaps.append({'skill': skill, 'level_user': level_user, 'level_required': level_req, 'type': 'moderate', 'status': 'gap_modere'})
            else:
                gaps.append({'skill': skill, 'level_user': level_user, 'level_required': level_req, 'type': 'critical', 'status': 'gap_critique'})

        score = round(len(matching) / max(len(requises), 1) * 100, 1) if requises else 65.0

        return Response({
            'job_id': job.id,
            'job_title': job.title,
            'sector': job.sector,
            'overall_match_score': score,
            'gaps': gaps,
            'matching_skills': matching,
            'estimated_completion_months': max(1, len(gaps) * 1),
            'training_recommendations': [
                {
                    'skill': g['skill'],
                    'platform': 'Coursera',
                    'course': f'{g["skill"]} — Formation complète',
                    'duration': '4 semaines',
                    'price': '25 000 FCFA',
                    'is_free': False,
                }
                for g in gaps[:3]
            ],
        })


class RecommandationsDetailView(APIView):
    """GET /api/recommendations/<job_id>/ — détail d'une recommandation."""

    permission_classes = (IsAuthenticated,)

    def get(self, request, job_id, *args, **kwargs):
        try:
            rec = Recommendation.objects.select_related('job').get(
                user=request.user, job_id=job_id
            )
            return Response({
                'job': JobSerializer(rec.job, context={'request': request}).data,
                'matching_score': rec.matching_score,
            })
        except Recommendation.DoesNotExist:
            try:
                job = Job.objects.get(pk=job_id)
                return Response({
                    'job': JobSerializer(job, context={'request': request}).data,
                    'matching_score': 75.0,
                })
            except Job.DoesNotExist:
                return Response({'detail': 'Non trouvé.'}, status=status.HTTP_404_NOT_FOUND)


class SkillAssessmentView(APIView):
    """
    POST /api/skills/assessment/ — auto-évaluation des compétences (niveau 1-5).
    Body: [{"name": "Python", "level": 4}, {"name": "SQL", "level": 3}, ...]
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        try:
            skills = request.user.profile.skills.all().values('name', 'level')
            return Response(list(skills))
        except Exception:
            return Response([])

    def post(self, request, *args, **kwargs):
        data = request.data
        if not isinstance(data, list):
            return Response({'detail': 'Envoyer une liste de {name, level}.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            profil = request.user.profile
        except Exception:
            return Response({'detail': 'Profil introuvable.'}, status=status.HTTP_404_NOT_FOUND)

        updated = []
        for item in data:
            name = (item.get('name') or '').strip()
            level = int(item.get('level', 3))
            if not name or not (1 <= level <= 5):
                continue
            skill, _ = Skill.objects.update_or_create(
                profile=profil,
                name__iexact=name,
                defaults={'name': name, 'level': level},
            )
            updated.append({'name': skill.name, 'level': skill.level})

        return Response({'updated': len(updated), 'skills': updated}, status=status.HTTP_200_OK)


class GoogleAuthView(APIView):
    """POST /api/auth/google/ — vérifie le token Google et retourne des JWT OrientIA."""

    permission_classes = (AllowAny,)

    def post(self, request, *args, **kwargs):
        id_token = request.data.get('id_token')
        if not id_token:
            return Response({'detail': 'id_token manquant.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            r = requests.get(
                'https://oauth2.googleapis.com/tokeninfo',
                params={'id_token': id_token},
                timeout=10,
            )
            if r.status_code != 200:
                return Response({'detail': 'Token Google invalide.'}, status=status.HTTP_401_UNAUTHORIZED)

            info = r.json()
            email = info.get('email')
            if not email:
                return Response({'detail': 'Email introuvable dans le token.'}, status=status.HTTP_400_BAD_REQUEST)

            User = get_user_model()
            name = info.get('name', email.split('@')[0])
            username_base = email.split('@')[0]

            user, created = User.objects.get_or_create(
                email=email,
                defaults={'username': username_base, 'first_name': name},
            )
            if created:
                user.set_unusable_password()
                user.save()

            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'email': email,
                'username': user.username,
                'created': created,
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': f'Erreur: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
