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

from django.db import connection

def check_user_onam():
    """Vérifier l'utilisateur 'onam' et son user_type"""
    
    try:
        with connection.cursor() as cursor:
            # Recherche de l'utilisateur
            cursor.execute("""
                SELECT email, username, user_type 
                FROM auth_user 
                WHERE username LIKE '%onam%' OR email LIKE '%onam%'
            """)
            
            users = cursor.fetchall()
            
            print("🔍 RECHERCHE DE L'UTILISATEUR 'onam':")
            print("=" * 50)
            
            if users:
                for user in users:
                    print(f"📧 Email: {user[0]}")
                    print(f"👤 Username: {user[1]}")
                    print(f"🏷️  User Type: {user[2]}")
                    print("-" * 30)
            else:
                print("❌ Aucun utilisateur trouvé avec 'onam'")
            
            # Vérifier tous les user_types existants
            cursor.execute("""
                SELECT DISTINCT user_type, COUNT(*) 
                FROM auth_user 
                GROUP BY user_type
            """)
            
            user_types = cursor.fetchall()
            
            print("\n📊 TOUS LES USER_TYPES EXISTANTS:")
            print("=" * 50)
            
            for ut in user_types:
                print(f"🏷️  {ut[0]}: {ut[1]} utilisateur(s)")
            
            # Vérifier les choix valides
            print("\n✅ CHOIX VALIDES POUR USER_TYPE:")
            print("=" * 50)
            print("🏷️  STANDARD")
            print("🏷️  PREMIUM")
            
            # Identifier le problème
            print("\n🔧 DIAGNOSTIC:")
            print("=" * 50)
            
            if users:
                for user in users:
                    if user[2] not in ['STANDARD', 'PREMIUM']:
                        print(f"❌ ERREUR: L'utilisateur '{user[1]}' a un user_type invalide: '{user[2]}'")
                        print(f"💡 SOLUTION: Changer user_type vers 'STANDARD' ou 'PREMIUM'")
                        
                        # Correction automatique
                        cursor.execute("""
                            UPDATE auth_user 
                            SET user_type = 'STANDARD' 
                            WHERE username = %s
                        """, [user[1]])
                        
                        print(f"✅ CORRECTION: user_type changé en 'STANDARD' pour '{user[1]}'")
                    else:
                        print(f"✅ L'utilisateur '{user[1]}' a un user_type valide: '{user[2]}'")
            else:
                print("ℹ️  Aucune correction nécessaire")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_user_onam()
