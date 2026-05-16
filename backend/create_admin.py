#!/usr/bin/env python
"""
Script pour créer un superutilisateur Django pour OrientIA
"""
import os
import sys
import django

# Ajouter le chemin du backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

try:
    django.setup()
except Exception as e:
    print(f"Erreur de configuration Django: {e}")
    sys.exit(1)

from django.contrib.auth import get_user_model

User = get_user_model()

def create_superuser():
    """Crée un superutilisateur avec les informations par défaut"""
    
    # Informations du superutilisateur
    username = "admin"
    email = "admin@orientia.com"
    password = "admin123456"  # Mot de passe sécurisé à changer après connexion
    
    # Vérifier si l'utilisateur existe déjà
    if User.objects.filter(username=username).exists():
        print("❌ L'utilisateur admin existe déjà! Création d'un nouvel utilisateur...")
        
        # Créer un nouvel utilisateur avec identifiants différents
        username = "superadmin"
        email = "superadmin@orientia.com"
        password = "superadmin123456"
    
    print("🚀 Création du superutilisateur OrientIA...")
    print(f"📧 Email: {email}")
    print(f"👤 Username: {username}")
    print(f"🔑 Password: {password}")
    print("⚠️  Changez le mot de passe après la première connexion!")
    
    try:
        # Vérifier si l'utilisateur existe déjà
        if User.objects.filter(username=username).exists():
            print("❌ L'utilisateur admin existe déjà!")
            return False
        
        # Créer le superutilisateur
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            first_name="Admin",
            last_name="OrientIA"
        )
        
        print("✅ Superutilisateur créé avec succès!")
        print("\n📋 ACCÈS ADMIN D'ORIENTIA:")
        print("=" * 50)
        print("🌐 URL de l'admin: http://127.0.0.1:8000/admin/")
        print(f"👤 Username: {username}")
        print(f"🔑 Password: {password}")
        print("=" * 50)
        print("\n🔧 UTILISATION:")
        print("1. Démarrez le serveur Django: python manage.py runserver")
        print("2. Allez sur http://127.0.0.1:8000/admin/")
        print("3. Connectez-vous avec les identifiants ci-dessus")
        print("4. Changez immédiatement le mot de passe!")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la création: {e}")
        return False

if __name__ == "__main__":
    create_superuser()
