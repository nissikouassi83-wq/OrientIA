"""
Vues Marketplace B2B OrientIA - Reverse matching recruteur.
API endpoints pour recherche sémantique et dashboard partenaires.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count, Q, F
from django.utils import timezone
import numpy as np
from .marketplace_models import (
    PartnerCompany,
    JobPosting,
    CandidateSearch,
    CandidateMatch,
    SchoolPartnership
)
from .serializers import (
    PartnerCompanySerializer,
    JobPostingSerializer,
    CandidateSearchSerializer,
    CandidateMatchSerializer,
    SchoolPartnershipSerializer
)


class PartnerCompanyViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour les entreprises partenaires.
    Gestion du profil et abonnements.
    """
    serializer_class = PartnerCompanySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return PartnerCompany.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def verify_company(self, request):
        """
        Démarre le processus de vérification d'entreprise.
        Validation par l'équipe OrientIA.
        """
        try:
            company = PartnerCompany.objects.get(user=request.user)
            
            # Mettre à jour les informations de vérification
            company_data = request.data
            
            if company_data.get('website_url'):
                company.website_url = company_data['website_url']
            if company_data.get('headquarters_location'):
                company.headquarters_location = company_data['headquarters_location']
            if company_data.get('founded_year'):
                company.founded_year = company_data['founded_year']
            
            company.save()
            
            # En production: processus de vérification manuelle
            # Pour l'instant: vérification automatique basique
            verification_score = self._calculate_verification_score(company)
            
            if verification_score >= 70:
                company.is_verified = True
                company.save()
            
            return Response({
                'verification_status': 'submitted',
                'verification_score': verification_score,
                'is_verified': company.is_verified,
                'next_steps': self._get_verification_steps(company)
            })
            
        except PartnerCompany.DoesNotExist:
            return Response(
                {'error': 'Aucune entreprise trouvée'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    def _calculate_verification_score(self, company):
        """Calcule un score de vérification basique."""
        score = 0
        
        # Site web présent (+20)
        if company.website_url:
            score += 20
        
        # Localisation complète (+15)
        if company.headquarters_location:
            score += 15
        
        # Année de création raisonnable (+15)
        if company.founded_year and 1900 <= company.founded_year <= timezone.now().year - 1:
            score += 15
        
        # Type d'entreprise valide (+10)
        if company.company_type:
            score += 10
        
        # Secteur d'activité défini (+10)
        if company.industry_sector:
            score += 10
        
        # Logo présent (+10)
        if company.logo_url:
            score += 10
        
        # Description complète (+20)
        if company.description and len(company.description) > 100:
            score += 20
        
        return min(100, score)
    
    def _get_verification_steps(self, company):
        """Retourne les étapes de vérification."""
        steps = []
        
        if not company.is_verified:
            if not company.website_url:
                steps.append("Ajouter l'URL du site web")
            if not company.headquarters_location:
                steps.append("Compléter l'adresse du siège social")
            if not company.founded_year:
                steps.append("Ajouter l'année de création")
            if not company.description:
                steps.append("Ajouter une description détaillée")
            steps.append("Attendez la validation par l'équipe OrientIA (24-48h)")
        else:
            steps.append("Entreprise vérifiée avec succès")
        
        return steps
    
    @action(detail=False, methods=['get'])
    def subscription_status(self, request):
        """
        Retourne le statut d'abonnement et crédits.
        """
        try:
            company = PartnerCompany.objects.get(user=request.user)
            
            subscription_info = {
                'plan': company.subscription_plan,
                'search_credits': company.search_credits_remaining,
                'is_verified': company.is_verified,
                'verification_date': company.updated_at if company.is_verified else None,
                'next_billing_date': self._calculate_next_billing(company)
            }
            
            return Response(subscription_info)
            
        except PartnerCompany.DoesNotExist:
            return Response(
                {'error': 'Aucune entreprise trouvée'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    def _calculate_next_billing(self, company):
        """Calcule la date de facturation suivante."""
        # Simulation basique (à adapter avec vrai système de paiement)
        from datetime import timedelta
        return company.updated_at + timedelta(days=30)


class JobPostingViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour les offres d'emploi des partenaires.
    CRUD avec tracking des performances.
    """
    serializer_class = JobPostingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return JobPosting.objects.filter(
            company__user=self.request.user
        ).select_related('company')
    
    def create(self, request, *args, **kwargs):
        """Crée une nouvelle offre d'emploi."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Vérifier les crédits de l'entreprise
        try:
            company = PartnerCompany.objects.get(user=request.user)
        except PartnerCompany.DoesNotExist:
            return Response(
                {'error': 'Entreprise partenaire requise'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if company.search_credits_remaining < 1:
            return Response(
                {'error': 'Crédits de recherche insuffisants'},
                status=status.HTTP_402_PAYMENT_REQUIRED
            )
        
        # Créer l'offre
        job_posting = serializer.save(company=company)
        
        # Déduire un crédit
        company.search_credits_remaining -= 1
        company.save()
        
        # Générer l'embedding du poste
        self._generate_job_embedding(job_posting)
        
        return Response(
            JobPostingSerializer(job_posting).data,
            status=status.HTTP_201_CREATED
        )
    
    def _generate_job_embedding(self, job_posting):
        """Génère l'embedding pour le matching sémantique."""
        # Combiner les informations textuelles
        job_text = f"{job_posting.title} {job_posting.description}"
        
        if job_posting.skills_required:
            job_text += " " + " ".join(job_posting.skills_required)
        
        # Simulation d'embedding (à remplacer par SBERT)
        import hashlib
        hash_obj = hashlib.md5(job_text.encode())
        hex_digest = hash_obj.hexdigest()
        
        # Convertir en vecteur numérique
        vector = []
        for i in range(0, len(hex_digest), 2):
            hex_pair = hex_digest[i:i+2]
            if len(hex_pair) == 2:
                vector.append(int(hex_pair, 16) / 255.0)
            else:
                vector.append(0.0)
        
        # Padding pour atteindre la dimension requise
        from django.conf import settings
        target_dim = settings.EMBEDDING_DIMENSION
        while len(vector) < target_dim:
            vector.append(0.0)
        
        job_posting.embedding = vector[:target_dim]
        job_posting.save()
    
    @action(detail=True, methods=['get'])
    def analytics(self, request, pk=None):
        """
        Retourne les analytics d'une offre d'emploi.
        Vues, candidatures, taux de conversion.
        """
        job_posting = self.get_object()
        
        analytics = {
            'views_count': job_posting.views_count,
            'applications_count': job_posting.applications_count,
            'conversion_rate': 0.0,
            'daily_views': self._get_daily_views(job_posting),
            'top_sources': self._get_application_sources(job_posting),
            'average_time_to_apply': self._get_avg_application_time(job_posting)
        }
        
        if job_posting.views_count > 0:
            analytics['conversion_rate'] = (
                (job_posting.applications_count / job_posting.views_count) * 100
            )
        
        return Response(analytics)
    
    def _get_daily_views(self, job_posting):
        """Calcule les vues quotidiennes (simulation)."""
        # Simulation : répartition sur les 30 derniers jours
        days_since_created = (timezone.now() - job_posting.created_at).days
        if days_since_created == 0:
            return job_posting.views_count
        
        return round(job_posting.views_count / max(1, days_since_created), 1)
    
    def _get_application_sources(self, job_posting):
        """Retourne les sources des candidatures (simulation)."""
        # Simulation : sources fictives
        return [
            {'source': 'Direct', 'count': int(job_posting.applications_count * 0.4)},
            {'source': 'LinkedIn', 'count': int(job_posting.applications_count * 0.3)},
            {'source': 'OrientIA', 'count': int(job_posting.applications_count * 0.2)},
            {'source': 'Autre', 'count': int(job_posting.applications_count * 0.1)}
        ]
    
    def _get_avg_application_time(self, job_posting):
        """Calcule le temps moyen pour postuler (simulation)."""
        # Simulation : temps moyen basé sur le type de poste
        base_times = {
            'ENTRY': 15,  # minutes
            'JUNIOR': 12,
            'MID': 8,
            'SENIOR': 6,
            'EXPERT': 4
        }
        
        return base_times.get(job_posting.experience_level, 10)


class CandidateSearchViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour la recherche de candidats.
    Reverse matching sémantique avec embeddings.
    """
    serializer_class = CandidateSearchSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return CandidateSearch.objects.filter(
            company__user=self.request.user
        ).select_related('company')
    
    def create(self, request, *args, **kwargs):
        """Lance une nouvelle recherche de candidats."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Vérifier les crédits
        try:
            company = PartnerCompany.objects.get(user=request.user)
        except PartnerCompany.DoesNotExist:
            return Response(
                {'error': 'Entreprise partenaire requise'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        search_cost = 1  # Coût par recherche
        if company.search_credits_remaining < search_cost:
            return Response(
                {'error': 'Crédits de recherche insuffisants'},
                status=status.HTTP_402_PAYMENT_REQUIRED
            )
        
        # Créer la recherche
        candidate_search = serializer.save(
            company=company,
            credits_used=search_cost
        )
        
        # Déduire les crédits
        company.search_credits_remaining -= search_cost
        company.save()
        
        # Exécuter la recherche sémantique
        matches = self._perform_semantic_search(candidate_search)
        
        # Mettre à jour les résultats
        candidate_search.results_count = len(matches)
        candidate_search.search_duration = 2.5  # Simulation
        candidate_search.save()
        
        # Créer les matchings
        self._create_candidate_matches(candidate_search, matches)
        
        return Response({
            'search': CandidateSearchSerializer(candidate_search).data,
            'matches': CandidateMatchSerializer(matches, many=True).data,
            'results_count': len(matches),
            'search_duration': candidate_search.search_duration
        })
    
    def _perform_semantic_search(self, search):
        """Effectue la recherche sémantique des candidats."""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        # Récupérer tous les utilisateurs avec profil
        candidates = User.objects.filter(
            # Filtrer les utilisateurs actifs avec profil
            is_active=True
        ).exclude(id=search.company.user.id)
        
        matches = []
        
        for candidate in candidates:
            # Récupérer l'embedding du candidat
            candidate_embedding = self._get_candidate_embedding(candidate)
            
            if not candidate_embedding:
                continue
            
            # Calculer la similarité
            similarity = self._calculate_cosine_similarity(
                search.search_embedding,
                candidate_embedding
            )
            
            # Seuil de similarité minimum
            if similarity >= 0.3:  # 30% de similarité minimum
                match_score = similarity * 100
                
                # Calculer les scores détaillés
                detailed_scores = self._calculate_detailed_match_scores(
                    candidate, search, similarity
                )
                
                matches.append({
                    'candidate': candidate,
                    'similarity_score': similarity,
                    'match_score': match_score,
                    **detailed_scores
                })
        
        # Trier par score de matching
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        
        return matches[:50]  # Limiter à 50 résultats
    
    def _get_candidate_embedding(self, candidate):
        """Récupère l'embedding d'un candidat."""
        try:
            from .psychometric_models import PsychometricProfile
            profile = PsychometricProfile.objects.get(user=candidate)
            return profile.embedding
        except:
            return None
    
    def _calculate_cosine_similarity(self, embedding1, embedding2):
        """Calcule la similarité cosinus."""
        if not embedding1 or not embedding2:
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(embedding1, embedding2))
        norm_a = sum(a * a for a in embedding1) ** 0.5
        norm_b = sum(b * b for b in embedding2) ** 0.5
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return dot_product / (norm_a * norm_b)
    
    def _calculate_detailed_match_scores(self, candidate, search, similarity):
        """Calcule les scores détaillés de matching."""
        scores = {
            'skill_match_percentage': 0.0,
            'experience_match': 0.0,
            'location_match': 0.0,
            'salary_expectation_match': 0.0
        }
        
        # Simulation des scores (à remplacer par vraie logique)
        import random
        
        # Score de compétences (basé sur la similarité)
        scores['skill_match_percentage'] = similarity * 100
        
        # Score d'expérience
        scores['experience_match'] = random.uniform(60, 95)
        
        # Score de localisation
        scores['location_match'] = random.uniform(70, 90)
        
        # Score d'adéquation salariale
        scores['salary_expectation_match'] = random.uniform(65, 85)
        
        # Score global (moyenne pondérée)
        weights = {'skill_match_percentage': 0.4, 'experience_match': 0.3, 
                  'location_match': 0.2, 'salary_expectation_match': 0.1}
        
        overall_score = sum(scores[key] * weight for key, weight in weights.items())
        
        return {
            'skill_match_percentage': round(scores['skill_match_percentage'], 1),
            'experience_match': round(scores['experience_match'], 1),
            'location_match': round(scores['location_match'], 1),
            'salary_expectation_match': round(scores['salary_expectation_match'], 1),
            'overall_score': round(overall_score, 1)
        }
    
    def _create_candidate_matches(self, search, matches):
        """Crée les enregistrements de matching."""
        from .models import CandidateMatch
        
        for match_data in matches:
            CandidateMatch.objects.get_or_create(
                search=search,
                candidate=match_data['candidate'],
                defaults={
                    'match_score': match_data['match_score'],
                    'similarity_score': match_data['similarity_score'],
                    'skill_match_percentage': match_data['skill_match_percentage'],
                    'experience_match': match_data['experience_match'],
                    'location_match': match_data['location_match'],
                    'salary_expectation_match': match_data['salary_expectation_match'],
                    'overall_score': match_data['overall_score'],
                    'match_factors': {
                        'semantic_similarity': match_data['similarity_score'],
                        'skills_alignment': match_data['skill_match_percentage'],
                        'experience_level': match_data['experience_match'],
                        'location_proximity': match_data['location_match'],
                        'salary_alignment': match_data['salary_expectation_match']
                    }
                }
            )


class SchoolPartnershipViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour les partenariats scolaires.
    Dashboard des taux d'insertion et analytics.
    """
    serializer_class = SchoolPartnershipSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return SchoolPartnership.objects.filter(
            company__user=self.request.user
        ).select_related('company')
    
    @action(detail=True, methods=['get'])
    def placement_dashboard(self, request, pk=None):
        """
        Retourne le dashboard de taux d'insertion.
        Analytics détaillées pour les écoles partenaires.
        """
        partnership = self.get_object()
        
        # Calculer les métriques
        placement_rate = partnership.get_placement_rate()
        
        dashboard_data = {
            'school_info': SchoolPartnershipSerializer(partnership).data,
            'placement_metrics': {
                'total_graduates': partnership.total_graduates,
                'employed_graduates': partnership.employed_graduates,
                'placement_rate': placement_rate,
                'average_placement_time': partnership.average_placement_time,
                'average_salary': partnership.average_salary
            },
            'top_employers': partnership.top_employers or [],
            'recent_placements': self._get_recent_placements(partnership),
            'placement_trends': self._get_placement_trends(partnership),
            'program_performance': self._get_program_performance(partnership)
        }
        
        return Response(dashboard_data)
    
    def _get_recent_placements(self, partnership):
        """Retourne les placements récents (simulation)."""
        # Simulation : placements fictifs récents
        recent_placements = []
        
        for i in range(min(5, partnership.employed_graduates)):
            recent_placements.append({
                'graduate_name': f'Diplômé {i+1}',
                'company': f'Entreprise Partenaire {i+1}',
                'position': 'Poste correspondant',
                'salary': f'{(i+1) * 2000}€',
                'placement_date': timezone.now() - timezone.timedelta(days=i*30)
            })
        
        return recent_placements
    
    def _get_placement_trends(self, partnership):
        """Calcule les tendances de placement (simulation)."""
        # Simulation : tendances sur 12 mois
        trends = []
        
        for i in range(12):
            month_placement_rate = max(60, min(95, placement_rate + np.random.normal(0, 5)))
            trends.append({
                'month': i + 1,
                'placement_rate': round(month_placement_rate, 1),
                'graduates_placed': int(partnership.total_graduates * month_placement_rate / 100 / 12)
            })
        
        return trends
    
    def _get_program_performance(self, partnership):
        """Analyse la performance des programmes (simulation)."""
        if not partnership.programs_tracked:
            return []
        
        # Simulation : analyse des programmes
        program_performance = []
        
        for program in partnership.programs_tracked[:5]:  # Top 5 programmes
            performance_score = np.random.uniform(70, 95)
            
            program_performance.append({
                'program_name': program,
                'placement_rate': round(performance_score, 1),
                'average_salary': np.random.randint(35000, 60000),
                'employer_satisfaction': np.random.uniform(4.0, 5.0),
                'graduates_count': np.random.randint(10, 50)
            })
        
        return sorted(program_performance, 
                   key=lambda x: x['placement_rate'], 
                   reverse=True)
