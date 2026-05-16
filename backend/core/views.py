"""
Vues API — inscription, JWT, upload CV (NLP + thread), recommandations, dashboard.
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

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
    POST /api/profile/upload-cv/ — enregistre le CV et lance l’analyse NLP dans un thread (non bloquant).
    Réponse **202** : ``analysis_status`` = ``PROCESSING`` jusqu’à fin du traitement.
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
    Recalcule et synchronise la table Recommendation pour l’utilisateur.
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

        if profil.profile_embedding is None:
            return Response(
                {
                    'detail': 'Aucun embedding de profil : importez d’abord un CV et attendez la fin de l’analyse.',
                    'results': [],
                },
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
    POST /api/coach/messages/ — envoi d’un message ; réponse générée par le mock coach (puis LLM).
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
        serializer.save(user=self.request.user)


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
    """
    GET /api/dashboard/stats/ — score d’employabilité, secteurs compatibles, compétences marché.
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        return Response(build_dashboard_payload(request.user))
