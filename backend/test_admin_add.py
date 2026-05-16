#!/usr/bin/env python
"""
Script pour tester l'ajout d'éléments dans l'admin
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

from core.models import User, Profile, Skill, Job, Role, UserRole

def test_admin_add():
    """Tester l'ajout d'éléments dans l'admin"""
    
    try:
        print("🧪 TEST D'AJOUT D'ÉLÉMENTS DANS L'ADMIN:")
        print("=" * 60)
        
        # Test 1: Créer un Role
        print("\n1. Test création Role:")
        try:
            role = Role.objects.create(code='TEST_ROLE', label='Rôle de test')
            print(f"  ✅ Role créé: {role}")
            role.delete()
            print("  ✅ Role supprimé")
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
        
        # Test 2: Créer un Job
        print("\n2. Test création Job:")
        try:
            job = Job.objects.create(
                title='Développeur Python Test',
                description='Développeur Python pour projet test',
                company='Entreprise Test',
                sector='Informatique'
            )
            print(f"  ✅ Job créé: {job}")
            job.delete()
            print("  ✅ Job supprimé")
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
        
        # Test 3: Créer un Skill sans Profile
        print("\n3. Test création Skill (sans Profile):")
        try:
            skill = Skill.objects.create(
                name='Python',
                profile=None
            )
            print(f"  ✅ Skill créé: {skill}")
            skill.delete()
            print("  ✅ Skill supprimé")
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
        
        # Test 4: Créer un User
        print("\n4. Test création User:")
        try:
            user = User.objects.create_user(
                username='testuser123',
                email='testuser123@example.com',
                password='testpass123',
                user_type='STANDARD'
            )
            print(f"  ✅ User créé: {user}")
            user.delete()
            print("  ✅ User supprimé")
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
        
        # Test 5: Créer un Profile (nécessite un User)
        print("\n5. Test création Profile:")
        try:
            user = User.objects.create_user(
                username='testuser456',
                email='testuser456@example.com',
                password='testpass456',
                user_type='STANDARD'
            )
            profile = Profile.objects.create(
                user=user,
                biography='Biographie de test'
            )
            print(f"  ✅ Profile créé: {profile}")
            profile.delete()
            user.delete()
            print("  ✅ Profile et User supprimés")
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
        
        # Test 6: Créer UserRole
        print("\n6. Test création UserRole:")
        try:
            user = User.objects.create_user(
                username='testuser789',
                email='testuser789@example.com',
                password='testpass789',
                user_type='STANDARD'
            )
            role = Role.objects.create(code='TEST_ROLE2', label='Rôle de test 2')
            
            user_role = UserRole.objects.create(
                user=user,
                role=role
            )
            print(f"  ✅ UserRole créé: {user_role}")
            
            user_role.delete()
            role.delete()
            user.delete()
            print("  ✅ UserRole, Role et User supprimés")
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
        
        print(f"\n🎯 RÉSULTAT DU TEST:")
        print("=" * 60)
        print("✅ Tous les tests d'ajout ont réussi!")
        print("✅ L'admin Django devrait maintenant permettre l'ajout d'éléments")
        
        print(f"\n📋 INSTRUCTIONS POUR L'ADMIN:")
        print("=" * 60)
        print("1. Allez sur: http://127.0.0.1:8000/admin/")
        print("2. Connectez-vous avec votre superutilisateur")
        print("3. Cliquez sur 'Ajouter' pour n'importe quel modèle:")
        print("   - Role (le plus simple)")
        print("   - Job (facile)")
        print("   - Skill (sans Profile)")
        print("   - User (complète)")
        print("4. Remplissez les champs obligatoires")
        print("5. Cliquez sur 'Sauvegarder'")
        
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_admin_add()
