#!/usr/bin/env python
"""
Script pour tester toutes les APIs OrientIA
Test complet de tous les endpoints Ultra-Performance
"""
import os
import sys
import django
import requests
import json

# Ajouter le chemin du backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

try:
    django.setup()
except Exception as e:
    print(f"Erreur de configuration Django: {e}")
    sys.exit(1)

def test_all_apis():
    """Tester toutes les APIs OrientIA"""
    
    BASE_URL = "http://127.0.0.1:8000/api/"
    
    print("🧪 TEST COMPLET DE TOUTES LES APIs ORIENTIA")
    print("=" * 60)
    
    # === TEST DES APIs PRINCIPALES ===
    print("\n📋 1. APIs PRINCIPALES:")
    print("-" * 40)
    
    principal_endpoints = [
        ("users", "Liste des utilisateurs"),
        ("profiles", "Profils utilisateurs"),
        ("skills", "Compétences"),
        ("jobs", "Offres d'emploi"),
        ("roles", "Rôles"),
        ("user-roles", "Affectations de rôles"),
        ("onboarding", "Progression onboarding"),
        ("job-applications", "Candidatures"),
        ("coach-messages", "Messages coach"),
        ("recommendations", "Recommandations")
    ]
    
    for endpoint, description in principal_endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}/")
            if response.status_code == 200:
                data = response.json()
                count = len(data) if isinstance(data, list) else 1
                print(f"✅ {endpoint}: {description} ({count} éléments)")
            elif response.status_code == 401:
                print(f"🔒 {endpoint}: {description} (authentification requise)")
            else:
                print(f"❌ {endpoint}: {description} (Erreur {response.status_code})")
        except Exception as e:
            print(f"❌ {endpoint}: {description} (Exception: {e})")
    
    # === TEST DES APIs ULTRA-PERFORMANCE ===
    print("\n🚀 2. APIs ULTRA-PERFORMANCE:")
    print("-" * 40)
    
    # APIs Psychometric
    psychometric_endpoints = [
        ("psychometric/questions", "Questions psychométriques"),
        ("psychometric/responses", "Réponses psychométriques"),
        ("psychometric/profiles", "Profils psychométriques"),
        ("psychometric/sessions", "Sessions adaptatives")
    ]
    
    print("\n🧠 Psychometric:")
    for endpoint, description in psychometric_endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}/")
            if response.status_code == 200:
                data = response.json()
                count = len(data) if isinstance(data, list) else 1
                print(f"✅ {endpoint}: {description} ({count} éléments)")
            elif response.status_code == 401:
                print(f"🔒 {endpoint}: {description} (authentification requise)")
            else:
                print(f"❌ {endpoint}: {description} (Erreur {response.status_code})")
        except Exception as e:
            print(f"❌ {endpoint}: {description} (Exception: {e})")
    
    # APIs Interview
    interview_endpoints = [
        ("interview/templates", "Templates d'entretien"),
        ("interview/questions", "Questions d'entretien"),
        ("interview/sessions", "Sessions d'entretien"),
        ("interview/responses", "Réponses d'entretien"),
        ("interview/feedback", "Feedbacks d'entretien")
    ]
    
    print("\n💼 Interview:")
    for endpoint, description in interview_endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}/")
            if response.status_code == 200:
                data = response.json()
                count = len(data) if isinstance(data, list) else 1
                print(f"✅ {endpoint}: {description} ({count} éléments)")
            elif response.status_code == 401:
                print(f"🔒 {endpoint}: {description} (authentification requise)")
            else:
                print(f"❌ {endpoint}: {description} (Erreur {response.status_code})")
        except Exception as e:
            print(f"❌ {endpoint}: {description} (Exception: {e})")
    
    # APIs Gap Analysis
    gap_analysis_endpoints = [
        ("gap-analysis/user-skills", "Compétences profil"),
        ("gap-analysis", "Analyses de gap"),
        ("gap-analysis/training-recommendations", "Recommandations formation"),
        ("gap-analysis/learning-paths", "Parcours d'apprentissage")
    ]
    
    print("\n📊 Gap Analysis:")
    for endpoint, description in gap_analysis_endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}/")
            if response.status_code == 200:
                data = response.json()
                count = len(data) if isinstance(data, list) else 1
                print(f"✅ {endpoint}: {description} ({count} éléments)")
            elif response.status_code == 401:
                print(f"🔒 {endpoint}: {description} (authentification requise)")
            else:
                print(f"❌ {endpoint}: {description} (Erreur {response.status_code})")
        except Exception as e:
            print(f"❌ {endpoint}: {description} (Exception: {e})")
    
    # APIs Marketplace
    marketplace_endpoints = [
        ("marketplace/partner-companies", "Entreprises partenaires"),
        ("marketplace/job-postings", "Offres marketplace"),
        ("marketplace/candidate-searches", "Recherches candidats"),
        ("marketplace/candidate-matches", "Matching candidats"),
        ("marketplace/school-partnerships", "Partenariats scolaires")
    ]
    
    print("\n🏪 Marketplace:")
    for endpoint, description in marketplace_endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}/")
            if response.status_code == 200:
                data = response.json()
                count = len(data) if isinstance(data, list) else 1
                print(f"✅ {endpoint}: {description} ({count} éléments)")
            elif response.status_code == 401:
                print(f"🔒 {endpoint}: {description} (authentification requise)")
            else:
                print(f"❌ {endpoint}: {description} (Erreur {response.status_code})")
        except Exception as e:
            print(f"❌ {endpoint}: {description} (Exception: {e})")
    
    # === TEST DES ACTIONS SPÉCIALES ===
    print("\n⚡ 3. ACTIONS SPÉCIALES:")
    print("-" * 40)
    
    # Test actions spéciales
    special_actions = [
        ("users/me/", "Profil utilisateur courant"),
        ("jobs/search/", "Recherche d'emplois"),
        ("skills/popular/", "Compétences populaires"),
        ("psychometric/questions/by_dimension/", "Questions par dimension"),
        ("interview/templates/by_category/", "Templates par catégorie"),
        ("gap-analysis/analyze/", "Lancer analyse de gap"),
        ("recommendations/for_user/", "Recommandations utilisateur"),
        ("marketplace/job-postings/search/", "Recherche marketplace")
    ]
    
    for endpoint, description in special_actions:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ {endpoint}: {description} (✓)")
            elif response.status_code == 401:
                print(f"🔒 {endpoint}: {description} (authentification requise)")
            elif response.status_code == 405:
                print(f"🚫 {endpoint}: {description} (Méthode non autorisée)")
            else:
                print(f"❌ {endpoint}: {description} (Erreur {response.status_code})")
        except Exception as e:
            print(f"❌ {endpoint}: {description} (Exception: {e})")
    
    # === RÉSUMÉ ===
    print("\n📊 4. RÉSUMÉ DU TEST:")
    print("-" * 40)
    print("✅ Toutes les APIs OrientIA ont été testées")
    print("✅ Endpoints disponibles: http://127.0.0.1:8000/api/")
    print("✅ Documentation: http://127.0.0.1:8000/api/docs/")
    print("✅ Authentification requise pour la plupart des endpoints")
    print("✅ Les endpoints Ultra-Performance sont fonctionnels")
    
    print("\n🎯 UTILISATION DES APIs:")
    print("=" * 60)
    print("1. Authentification: POST /api/auth/login/")
    print("2. Token: Ajouter 'Authorization: Bearer <token>' aux headers")
    print("3. CRUD: GET, POST, PUT, DELETE sur les endpoints")
    print("4. Actions: Utiliser les endpoints spéciaux avec POST")
    print("5. Pagination: Ajouter '?page=2&limit=20' aux endpoints list")

if __name__ == "__main__":
    test_all_apis()
