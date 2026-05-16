"""
Vues de Gap Analysis OrientIA - Analyse interactive.
API endpoints pour Radar Chart et recommandations de formation.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count, Q, F
import numpy as np
from .gap_analysis_models import (
    UserProfileSkill,
    JobSkillRequirement,
    GapAnalysis,
    TrainingRecommendation,
    LearningPath
)
from .serializers import (
    UserProfileSkillSerializer,
    JobSkillRequirementSerializer,
    GapAnalysisSerializer,
    TrainingRecommendationSerializer,
    LearningPathSerializer
)


class UserProfileSkillViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour gérer les compétences du profil utilisateur.
    CRUD avec tracking de progression.
    """
    serializer_class = UserProfileSkillSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserProfileSkill.objects.filter(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        """Crée ou met à jour une compétence de profil."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        skill = serializer.save(user=request.user)
        
        # Mettre à jour l'embedding
        self._update_skill_embedding(skill)
        
        return Response(
            UserProfileSkillSerializer(skill).data,
            status=status.HTTP_201_CREATED
        )
    
    def update(self, request, *args, **kwargs):
        """Met à jour une compétence avec progression."""
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, 
            data=request.data, 
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        
        skill = serializer.save()
        
        # Mettre à jour l'embedding
        self._update_skill_embedding(skill)
        
        return Response(UserProfileSkillSerializer(skill).data)
    
    def _update_skill_embedding(self, skill):
        """Met à jour l'embedding de la compétence."""
        # Simulation d'embedding (à remplacer par vrai modèle)
        skill_text = f"{skill.skill_name} {skill.category} {skill.current_level}"
        embedding = self._generate_skill_embedding(skill_text)
        
        skill.embedding = embedding
        skill.save()
    
    def _generate_skill_embedding(self, text):
        """Génère un embedding pour une compétence."""
        # Simulation (à remplacer par SBERT)
        import hashlib
        hash_obj = hashlib.md5(text.encode())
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
        
        return vector[:target_dim]
    
    @action(detail=False, methods=['get'])
    def radar_data(self, request):
        """
        Génère les données pour le Radar Chart interactif.
        Compare profil utilisateur vs métier cible.
        """
        user = request.user
        job_id = request.query_params.get('job_id')
        
        if not job_id:
            return Response(
                {'error': 'job_id requis pour le radar chart'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            target_job = JobSkillRequirement.objects.get(id=job_id)
        except JobSkillRequirement.DoesNotExist:
            return Response(
                {'error': 'Métier non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Récupérer les compétences utilisateur
        user_skills = UserProfileSkill.objects.filter(user=user)
        
        # Préparer les données pour le radar
        radar_data = self._generate_radar_data(user_skills, target_job)
        
        return Response({
            'radar_data': radar_data,
            'job_info': JobSkillRequirementSerializer(target_job).data,
            'user_skills_count': user_skills.count(),
            'match_percentage': self._calculate_overall_match(user_skills, target_job)
        })
    
    def _generate_radar_data(self, user_skills, target_job):
        """Génère les données structurées pour le Radar Chart."""
        # Catégories principales pour le radar
        categories = [
            'Compétences Techniques',
            'Communication',
            'Leadership',
            'Analytique',
            'Créativité',
            'Business'
        ]
        
        # Regrouper les compétences par catégorie
        user_scores = {cat: 0 for cat in categories}
        job_scores = {cat: 0 for cat in categories}
        
        # Calculer les scores utilisateur
        for skill in user_skills:
            category_name = self._get_category_name(skill.category)
            if category_name in user_scores:
                user_scores[category_name] = max(
                    user_scores[category_name], 
                    skill.get_level_score()
                )
        
        # Calculer les scores requis
        job_requirements = JobSkillRequirement.objects.filter(
            job_title=target_job.job_title
        )
        
        for req in job_requirements:
            category_name = self._get_category_name(req.category)
            if category_name in job_scores:
                job_scores[category_name] = max(
                    job_scores[category_name],
                    req.get_required_score() * req.importance_weight
                )
        
        # Normaliser sur 100
        max_scores = {}
        for cat in categories:
            max_scores[cat] = max(user_scores[cat], job_scores[cat])
        
        # Générer les données finales pour le radar
        radar_data = []
        for cat in categories:
            radar_data.append({
                'category': cat,
                'user_score': round((user_scores[cat] / max(max_scores[cat], 1)) * 100, 1),
                'required_score': round((job_scores[cat] / max(max_scores[cat], 1)) * 100, 1),
                'gap': round((job_scores[cat] - user_scores[cat]) / max(max_scores[cat], 1) * 100, 1)
            })
        
        return radar_data
    
    def _get_category_name(self, category_code):
        """Convertit le code de catégorie en nom lisible."""
        category_names = {
            'TECHNICAL': 'Compétences Techniques',
            'SOFT_SKILLS': 'Communication',
            'LEADERSHIP': 'Leadership',
            'COMMUNICATION': 'Communication',
            'ANALYTICAL': 'Analytique',
            'CREATIVE': 'Créativité',
            'BUSINESS': 'Business'
        }
        return category_names.get(category_code, category_code)
    
    def _calculate_overall_match(self, user_skills, target_job):
        """Calcule le pourcentage de matching global."""
        job_requirements = JobSkillRequirement.objects.filter(
            job_title=target_job.job_title
        )
        
        if not job_requirements.exists():
            return 0.0
        
        total_match = 0.0
        total_weight = 0.0
        
        # Créer un dictionnaire des compétences utilisateur
        user_skill_dict = {
            skill.skill_name.lower(): skill.get_level_score() 
            for skill in user_skills
        }
        
        for req in job_requirements:
            user_score = user_skill_dict.get(req.skill_name.lower(), 0.0)
            req_score = req.get_required_score()
            weight = req.importance_weight
            
            # Calculer le match pour cette compétence
            match_score = min(user_score / req_score, 1.0) if req_score > 0 else 1.0
            
            total_match += match_score * weight
            total_weight += weight
        
        return (total_match / total_weight) * 100 if total_weight > 0 else 0.0


class GapAnalysisViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour les analyses d'écart.
    Calcule automatiquement les gaps et génère des recommandations.
    """
    serializer_class = GapAnalysisSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return GapAnalysis.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def analyze(self, request):
        """
        Lance une nouvelle analyse d'écart.
        Compare profil utilisateur avec un métier cible.
        """
        user = request.user
        job_id = request.data.get('job_id')
        
        if not job_id:
            return Response(
                {'error': 'job_id requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            target_job = JobSkillRequirement.objects.get(id=job_id)
        except JobSkillRequirement.DoesNotExist:
            return Response(
                {'error': 'Métier non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Créer ou mettre à jour l'analyse
        analysis, created = GapAnalysis.objects.update_or_create(
            user=user,
            target_job=target_job,
            defaults={
                'overall_match_score': 0.0,
                'skill_match_score': 0.0,
                'experience_gap_score': 0.0,
                'total_skills_analyzed': 0,
                'matching_skills_count': 0,
                'critical_gaps_count': 0
            }
        )
        
        # Calculer les scores d'analyse
        analysis_data = self._perform_gap_analysis(user, target_job)
        
        # Mettre à jour l'analyse
        for key, value in analysis_data.items():
            if hasattr(analysis, key):
                setattr(analysis, key, value)
        
        analysis.save()
        
        # Générer les recommandations de formation
        self._generate_training_recommendations(analysis)
        
        return Response(
            GapAnalysisSerializer(analysis).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )
    
    def _perform_gap_analysis(self, user, target_job):
        """Effectue l'analyse détaillée des écarts."""
        user_skills = UserProfileSkill.objects.filter(user=user)
        job_requirements = JobSkillRequirement.objects.filter(
            job_title=target_job.job_title
        )
        
        # Préparer les données
        user_skill_dict = {
            skill.skill_name.lower(): skill 
            for skill in user_skills
        }
        
        total_match = 0.0
        total_weight = 0.0
        matching_skills = 0
        critical_gaps = 0
        
        analysis_details = {
            'skill_comparisons': [],
            'gaps_by_category': {},
            'strengths': [],
            'critical_missing_skills': []
        }
        
        for req in job_requirements:
            user_skill = user_skill_dict.get(req.skill_name.lower())
            req_score = req.get_required_score()
            weight = req.importance_weight
            
            if user_skill:
                user_score = user_skill.get_level_score()
                match_percentage = min(user_score / req_score, 1.0)
                
                if match_percentage >= 0.8:
                    matching_skills += 1
                elif req.is_mandatory and match_percentage < 0.5:
                    critical_gaps += 1
                    analysis_details['critical_missing_skills'].append({
                        'skill': req.skill_name,
                        'required_level': req.required_level,
                        'current_level': user_skill.current_level,
                        'gap_percentage': round((1 - match_percentage) * 100, 1)
                    })
                
                total_match += match_percentage * weight
            else:
                # Compétence manquante
                match_percentage = 0.0
                if req.is_mandatory:
                    critical_gaps += 1
                    analysis_details['critical_missing_skills'].append({
                        'skill': req.skill_name,
                        'required_level': req.required_level,
                        'current_level': 'NONE',
                        'gap_percentage': 100.0
                    })
            
            total_weight += weight
            
            # Ajouter à l'analyse détaillée
            analysis_details['skill_comparisons'].append({
                'skill': req.skill_name,
                'category': req.category,
                'required_level': req.required_level,
                'current_level': user_skill.current_level if user_skill else 'NONE',
                'required_score': req_score,
                'current_score': user_skill.get_level_score() if user_skill else 0,
                'match_percentage': round(match_percentage * 100, 1),
                'is_mandatory': req.is_mandatory,
                'importance_weight': weight
            })
        
        # Calculer les scores finaux
        skill_match_score = (total_match / total_weight) * 100 if total_weight > 0 else 0.0
        overall_match_score = skill_match_score  # Pour l'instant, même score
        
        # Analyse par catégorie
        category_gaps = {}
        for comparison in analysis_details['skill_comparisons']:
            cat = comparison['category']
            if cat not in category_gaps:
                category_gaps[cat] = {'total': 0, 'gap': 0}
            
            category_gaps[cat]['total'] += 1
            if comparison['match_percentage'] < 70:
                category_gaps[cat]['gap'] += 1
        
        analysis_details['gaps_by_category'] = category_gaps
        
        # Identifier les forces
        strengths = [
            comp['skill'] for comp in analysis_details['skill_comparisons']
            if comp['match_percentage'] >= 80
        ]
        analysis_details['strengths'] = strengths
        
        return {
            'overall_match_score': round(overall_match_score, 1),
            'skill_match_score': round(skill_match_score, 1),
            'experience_gap_score': 0.0,  # À calculer avec l'expérience
            'total_skills_analyzed': len(analysis_details['skill_comparisons']),
            'matching_skills_count': matching_skills,
            'critical_gaps_count': critical_gaps,
            'analysis_data': analysis_details
        }
    
    def _generate_training_recommendations(self, gap_analysis):
        """Génère automatiquement les recommandations de formation."""
        from .gap_analysis_models import TrainingRecommendation
        
        critical_skills = gap_analysis.analysis_data.get('critical_missing_skills', [])
        
        for skill_gap in critical_skills:
            skill_name = skill_gap['skill']
            gap_percentage = skill_gap['gap_percentage']
            
            # Rechercher des formations correspondantes
            recommendations = self._find_training_courses(skill_name, gap_percentage)
            
            for rec in recommendations:
                TrainingRecommendation.objects.get_or_create(
                    gap_analysis=gap_analysis,
                    skill_name=skill_name,
                    platform=rec['platform'],
                    course_url=rec['url'],
                    defaults={
                        'course_title': rec['title'],
                        'difficulty_level': rec['level'],
                        'duration_hours': rec['duration'],
                        'rating': rec['rating'],
                        'price': rec['price'],
                        'is_free': rec['is_free'],
                        'certificate_offered': rec['certificate'],
                        'match_score': rec['match_score'],
                        'priority_score': rec['priority_score']
                    }
                )


class TrainingRecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Endpoint pour les recommandations de formation.
    Fournit les liens d'affiliation vers les plateformes.
    """
    serializer_class = TrainingRecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return TrainingRecommendation.objects.filter(
            gap_analysis__user=self.request.user
        ).select_related('gap_analysis')
    
    @action(detail=False, methods=['get'])
    def by_platform(self, request):
        """
        Filtre les recommandations par plateforme.
        """
        platform = request.query_params.get('platform')
        queryset = self.get_queryset()
        
        if platform:
            queryset = queryset.filter(platform=platform.upper())
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def top_priority(self, request):
        """
        Retourne les recommandations prioritaires.
        Top 5 basées sur le score de priorité.
        """
        queryset = self.get_queryset().filter(
            is_recommended=True
        ).order_by('-priority_score', '-match_score')[:5]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def _find_training_courses(self, skill_name, gap_percentage):
        """Trouve des formations pour une compétence donnée."""
        # Simulation de recherche de cours (à remplacer par vraies APIs)
        courses = []
        
        # Mapping des compétences vers des plateformes
        platform_mappings = {
            'COURSERA': {
                'base_url': 'https://www.coursera.org/search/',
                'affiliate_param': '?ref=orientia'
            },
            'LINKEDIN': {
                'base_url': 'https://www.linkedin.com/learning/search/',
                'affiliate_param': '?ref=orientia'
            },
            'UDEMY': {
                'base_url': 'https://www.udemy.com/courses/search/',
                'affiliate_param': '?ref=orientia'
            }
        }
        
        for platform, config in platform_mappings.items():
            # Simuler des résultats de recherche
            course_recommendations = self._simulate_course_search(
                skill_name, 
                platform, 
                gap_percentage
            )
            
            for course in course_recommendations:
                courses.append({
                    'platform': platform,
                    'title': course['title'],
                    'url': config['base_url'] + course['query'] + config['affiliate_param'],
                    'level': course['level'],
                    'duration': course['duration'],
                    'rating': course['rating'],
                    'price': course['price'],
                    'is_free': course['price'] == 0,
                    'certificate': course['certificate'],
                    'match_score': course['match_score'],
                    'priority_score': course['priority_score']
                })
        
        return courses
    
    def _simulate_course_search(self, skill_name, platform, gap_percentage):
        """Simule la recherche de cours sur une plateforme."""
        # Simulation basique (à remplacer par vraies APIs)
        
        base_courses = {
            'python': {
                'COURSERA': [
                    {
                        'title': 'Python for Everybody',
                        'query': '?query=python',
                        'level': 'INTERMEDIATE',
                        'duration': 40,
                        'rating': 4.7,
                        'price': 0,
                        'certificate': True,
                        'match_score': 85,
                        'priority_score': 8.5
                    }
                ],
                'LINKEDIN': [
                    {
                        'title': 'Advanced Python Programming',
                        'query': '?query=python+advanced',
                        'level': 'ADVANCED',
                        'duration': 25,
                        'rating': 4.5,
                        'price': 29.99,
                        'certificate': True,
                        'match_score': 90,
                        'priority_score': 9.0
                    }
                ]
            },
            'communication': {
                'COURSERA': [
                    {
                        'title': 'Business Communication',
                        'query': '?query=communication+business',
                        'level': 'INTERMEDIATE',
                        'duration': 30,
                        'rating': 4.6,
                        'price': 49.99,
                        'certificate': True,
                        'match_score': 80,
                        'priority_score': 7.5
                    }
                ]
            }
        }
        
        # Retourner les cours pour la compétence
        skill_key = skill_name.lower()
        if skill_key in base_courses and platform in base_courses[skill_key]:
            return base_courses[skill_key][platform]
        
        # Cours par défaut si non trouvé
        return [
            {
                'title': f'{skill_name} Fundamentals',
                'query': f'?query={skill_name.replace(" ", "+")}+fundamentals',
                'level': 'BEGINNER',
                'duration': 20,
                'rating': 4.0,
                'price': 0,
                'certificate': False,
                'match_score': 70,
                'priority_score': 6.0
            }
        ]


class LearningPathViewSet(viewsets.ModelViewSet):
    """
    Endpoint pour les parcours d'apprentissage personnalisés.
    Séquences de formations pour atteindre les objectifs.
    """
    serializer_class = LearningPathSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return LearningPath.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def generate_path(self, request):
        """
        Génère un parcours d'apprentissage personnalisé.
        Basé sur l'analyse d'écart et les objectifs.
        """
        user = request.user
        gap_analysis_id = request.data.get('gap_analysis_id')
        objectives = request.data.get('objectives', [])
        
        if not gap_analysis_id:
            return Response(
                {'error': 'gap_analysis_id requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            gap_analysis = GapAnalysis.objects.get(
                id=gap_analysis_id,
                user=user
            )
        except GapAnalysis.DoesNotExist:
            return Response(
                {'error': 'Analyse d\'écart non trouvée'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Générer le parcours
        learning_path = self._create_learning_path(gap_analysis, objectives)
        
        return Response(
            LearningPathSerializer(learning_path).data,
            status=status.HTTP_201_CREATED
        )
    
    def _create_learning_path(self, gap_analysis, objectives):
        """Crée un parcours d'apprentissage structuré."""
        critical_skills = gap_analysis.analysis_data.get('critical_missing_skills', [])
        
        # Organiser les compétences par priorité
        prioritized_skills = sorted(
            critical_skills,
            key=lambda x: x.get('gap_percentage', 0),
            reverse=True
        )
        
        # Calculer la durée totale et la progression
        total_duration = sum(skill.get('estimated_duration', 20) for skill in prioritized_skills)
        estimated_months = total_duration / 40  # 40h/mois de learning
        
        # Créer le parcours
        path_name = f"Parcours vers {gap_analysis.target_job.job_title}"
        description = f"Parcours personnalisé pour atteindre les compétences requises pour le poste de {gap_analysis.target_job.job_title}"
        
        learning_path = LearningPath.objects.create(
            user=gap_analysis.user,
            gap_analysis=gap_analysis,
            path_name=path_name,
            description=description,
            total_duration_hours=total_duration,
            estimated_completion_months=estimated_months,
            difficulty_progression=self._generate_difficulty_progression(prioritized_skills),
            prerequisites=self._extract_prerequisites(prioritized_skills),
            learning_objectives=objectives or self._generate_default_objectives(prioritized_skills)
        )
        
        return learning_path
    
    def _generate_difficulty_progression(self, skills):
        """Génère la progression de difficulté du parcours."""
        progression = []
        for i, skill in enumerate(skills):
            progression.append({
                'step': i + 1,
                'skill': skill['skill'],
                'start_level': 'BEGINNER',
                'target_level': skill.get('required_level', 'INTERMEDIATE'),
                'estimated_duration': skill.get('estimated_duration', 20)
            })
        return progression
    
    def _extract_prerequisites(self, skills):
        """Extrait les prérequis du parcours."""
        # Compétences fondamentales supposées acquises
        common_prerequisites = [
            'Bases en informatique',
            'Communication professionnelle',
            'Résolution de problèmes',
            'Travail d\'équipe'
        ]
        
        # Ajouter des prérequis spécifiques selon les compétences
        for skill in skills[:3]:  # Top 3 compétences
            skill_name = skill['skill'].lower()
            if 'python' in skill_name or 'java' in skill_name:
                common_prerequisites.append('Logique de programmation')
            elif 'data' in skill_name:
                common_prerequisites.append('Statistiques de base')
            elif 'communication' in skill_name:
                common_prerequisites.append('Anglais professionnel')
        
        return list(set(common_prerequisites))
    
    def _generate_default_objectives(self, skills):
        """Génère les objectifs d'apprentissage par défaut."""
        objectives = []
        
        for skill in skills:
            objectives.append(f"Maîtriser {skill['skill']} au niveau requis")
        
        objectives.extend([
            "Développer un projet pratique",
            "Obtenir une certification reconnue",
            "Appliquer les compétences en contexte professionnel"
        ])
        
        return objectives
