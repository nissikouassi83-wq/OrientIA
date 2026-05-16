"""
API — Métiers prometteurs & reconversion intelligente (Phase 1).
"""
from __future__ import annotations

from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.services.reconversion_engine import (
    analyze_reconversion,
    build_action_plan_3_months,
    list_reconversion_tracks,
)
from core.services.trending_careers import build_trending_response


class ReconversionRequestSerializer(serializers.Serializer):
    """Corps POST /api/reconversion/analyze/."""

    current_field = serializers.CharField(max_length=300)
    skills = serializers.CharField(max_length=4000, allow_blank=True)


class CoachActionPlanSerializer(serializers.Serializer):
    """Corps POST /api/coach/action-plan/."""

    current_field = serializers.CharField(max_length=300)
    skills = serializers.CharField(max_length=4000, allow_blank=True)
    target_field = serializers.CharField(max_length=300)


class TrendingCareersView(APIView):
    """
    GET /api/careers/trending/

    Query params : `country`, `education_level`, `remote` (true/false), `q` (recherche texte).
    """

    permission_classes = (AllowAny,)

    def get(self, request, *args, **kwargs):
        country = request.query_params.get('country')
        education_level = request.query_params.get('education_level')
        remote = request.query_params.get('remote')
        q = request.query_params.get('q')
        payload = build_trending_response(
            country=country,
            education_level=education_level,
            remote=remote,
            q=q,
        )
        return Response(payload)


class ReconversionAnalyzeView(APIView):
    """POST /api/reconversion/analyze/ — formulaire 2 champs (filière + compétences)."""

    permission_classes = (AllowAny,)

    def post(self, request, *args, **kwargs):
        ser = ReconversionRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = analyze_reconversion(
            ser.validated_data['current_field'],
            ser.validated_data.get('skills') or '',
        )
        return Response(data, status=status.HTTP_200_OK)


class ReconversionOptionsView(APIView):
    """GET /api/reconversion/options/ — options et périmètre moteur (MVP)."""

    permission_classes = (AllowAny,)

    def get(self, request, *args, **kwargs):
        return Response(
            {
                'supported_tracks': list_reconversion_tracks(),
                'max_fast_reconversion_months': 6,
                'input_contract': {
                    'current_field': 'string (obligatoire)',
                    'skills': 'string (optionnel)',
                },
                'note': (
                    'MVP fondé sur des règles métier. Roadmap : base +200 diplômes et matching '
                    'sémantique multi-secteurs.'
                ),
            }
        )


class CoachProgramView(APIView):
    """
    GET /api/coach/program/ — jalons produit Coach (Meta Coach, humain, plan, WhatsApp).
    Accessible connecté ; contenu statique pour roadmap UI.
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        return Response(
            {
                'meta_coach': {
                    'name': 'Meta Coach',
                    'available': True,
                    'endpoint': '/api/coach/messages/',
                    'description': 'Chat 24/7 — analyse CV et plan de reconversion (étendre avec LLM).',
                },
                'human_coach': {
                    'available': False,
                    'description': 'Prise de RDV visio 30 min — calendrier type Calendly (Phase 3).',
                    'first_session_free': True,
                },
                'action_plan': {
                    'available': False,
                    'description': 'Feuille de route 3 mois : formations, contacts, entreprises cibles.',
                },
                'whatsapp_reminders': {
                    'available': False,
                    'description': 'Rappels et suivi de progression (à brancher).',
                },
            }
        )


class CoachActionPlanView(APIView):
    """GET/POST /api/coach/action-plan/ — plan d'action 3 mois personnalisé."""

    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        """Retourne un plan générique basé sur le profil existant de l'utilisateur."""
        try:
            profile = request.user.profile
            current_field = profile.biography[:100] if profile.biography else 'Profil généraliste'
            skills_qs = profile.skills.values_list('name', flat=True)[:10]
            skills_str = ', '.join(skills_qs) if skills_qs else ''
            target_field = 'Evolution professionnelle'
        except Exception:
            current_field = 'Profil généraliste'
            skills_str = ''
            target_field = 'Evolution professionnelle'

        payload = build_action_plan_3_months(
            current_field=current_field,
            skills=skills_str,
            target_field=target_field,
        )
        return Response(payload, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        ser = CoachActionPlanSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        payload = build_action_plan_3_months(
            current_field=ser.validated_data['current_field'],
            skills=ser.validated_data.get('skills') or '',
            target_field=ser.validated_data['target_field'],
        )
        return Response(payload, status=status.HTTP_200_OK)
