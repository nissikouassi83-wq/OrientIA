#!/usr/bin/env python
"""
Script pour vérifier l'utilisateur avec l'erreur de choix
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

from core.models import User

def check_user_onam():
    """Vérifier l'utilisateur 'onam' et son user_type"""
    
    try:
        print("🔍 RECHERCHE DE L'UTILISATEUR 'onam':")
        print("=" * 50)
        
        # Recherche de l'utilisateur
        users = User.objects.filter(username__icontains='onam')
        
        if users.exists():
            for user in users:
                print(f"📧 Email: {user.email}")
                print(f"👤 Username: {user.username}")
                print(f"🏷️  User Type: {user.user_type}")
                print("-" * 30)
                
                # Vérifier si le user_type est valide
                valid_types = [choice[0] for choice in User.UserType.choices]
                print(f"✅ Choix valides: {valid_types}")
                
                if user.user_type not in valid_types:
                    print(f"❌ ERREUR: user_type invalide: '{user.user_type}'")
                    print(f"💡 SOLUTION: Changer user_type vers 'STANDARD' ou 'PREMIUM'")
                    
                    # Correction automatique
                    user.user_type = User.UserType.STANDARD
                    user.save()
                    
                    print(f"✅ CORRECTION: user_type changé en 'STANDARD' pour '{user.username}'")
                else:
                    print(f"✅ L'utilisateur '{user.username}' a un user_type valide: '{user.user_type}'")
        else:
            print("❌ Aucun utilisateur trouvé avec 'onam'")
            
            # Vérifier tous les utilisateurs
            print("\n📊 TOUS LES UTILISATEURS:")
            print("=" * 50)
            
            all_users = User.objects.all()
            for user in all_users[:10]:  # Limiter à 10 pour éviter trop d'affichage
                print(f"👤 {user.username} - 🏷️  {user.user_type}")
            
            # Chercher des user_types invalides
            print("\n🔍 RECHERCHE DE USER_TYPES INVALIDES:")
            print("=" * 50)
            
            valid_types = [choice[0] for choice in User.UserType.choices]
            invalid_users = User.objects.exclude(user_type__in=valid_types)
            
            if invalid_users.exists():
                for user in invalid_users:
                    print(f"❌ {user.username}: '{user.user_type}' (INVALIDE)")
                    
                    # Correction automatique
                    user.user_type = User.UserType.STANDARD
                    user.save()
                    print(f"✅ Corrigé: '{user.username}' -> 'STANDARD'")
            else:
                print("✅ Tous les user_types sont valides")
        
        # Afficher les choix valides
        print("\n✅ CHOIX VALIDES POUR USER_TYPE:")
        print("=" * 50)
        for choice in User.UserType.choices:
            print(f"🏷️  {choice[0]} - {choice[1]}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_user_onam()
