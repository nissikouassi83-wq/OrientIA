#!/usr/bin/env python
"""
Script pour créer un nouveau superutilisateur Django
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

def create_new_superuser():
    """Crée un nouveau superutilisateur"""
    
    # Informations du nouveau superutilisateur
    username = "adminorientia"
    email = "admin@orientia.fr"
    password = "orientia2024"  # Mot de passe sécurisé
    
    print("🚀 Création du nouveau superutilisateur OrientIA...")
    print(f"📧 Email: {email}")
    print(f"👤 Username: {username}")
    print(f"🔑 Password: {password}")
    print("⚠️  Changez le mot de passe après la première connexion!")
    
    try:
        # Vérifier si l'utilisateur existe déjà
        if User.objects.filter(username=username).exists():
            print("❌ L'utilisateur existe déjà!")
            return False
        
        # Créer le superutilisateur
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            first_name="Admin",
            last_name="OrientIA"
        )
        
        print("✅ Nouveau superutilisateur créé avec succès!")
        print("\n📋 NOUVEAUX ACCÈS ADMIN D'ORIENTIA:")
        print("=" * 50)
        print("🌐 URL de l'admin: http://127.0.0.1:8000/admin/")
        print(f"👤 Username: {username}")
        print(f"🔑 Password: {password}")
        print("=" * 50)
        print("\n🔧 UTILISATION:")
        print("1. Le serveur Django doit être en cours d'exécution")
        print("2. Allez sur http://127.0.0.1:8000/admin/")
        print("3. Connectez-vous avec les identifiants ci-dessus")
        print("4. Changez immédiatement le mot de passe!")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la création: {e}")
        return False

if __name__ == "__main__":
    create_new_superuser()
