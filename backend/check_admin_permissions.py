#!/usr/bin/env python
"""
Script pour vérifier les permissions admin et les problèmes d'ajout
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
from django.contrib.auth.models import Permission

def check_admin_permissions():
    """Vérifier les permissions admin et les problèmes d'ajout"""
    
    try:
        print("🔍 DIAGNOSTIC DES PERMISSIONS ADMIN:")
        print("=" * 60)
        
        # Vérifier les superutilisateurs
        superusers = User.objects.filter(is_superuser=True)
        print(f"👑 Superutilisateurs: {superusers.count()}")
        
        for su in superusers:
            print(f"  - {su.username} ({su.email})")
            print(f"    is_staff: {su.is_staff}")
            print(f"    is_active: {su.is_active}")
        
        # Vérifier les staff users
        staff_users = User.objects.filter(is_staff=True)
        print(f"\n👨‍💼 Staff users: {staff_users.count()}")
        
        for staff in staff_users:
            print(f"  - {staff.username} ({staff.email})")
            print(f"    is_superuser: {staff.is_superuser}")
            print(f"    is_active: {staff.is_active}")
        
        # Vérifier les permissions de l'utilisateur courant
        print(f"\n🔑 PERMISSIONS PAR MODÈLE:")
        print("=" * 60)
        
        models_to_check = [
            ('User', User),
            ('Profile', Profile),
            ('Skill', Skill),
            ('Job', Job),
            ('Role', Role),
            ('UserRole', UserRole),
        ]
        
        for model_name, model_class in models_to_check:
            print(f"\n📋 {model_name}:")
            
            # Vérifier les permissions disponibles
            permissions = Permission.objects.filter(
                content_type__app_label='core',
                content_type__model=model_class._meta.model_name.lower()
            )
            
            for perm in permissions:
                print(f"  - {perm.codename}: {perm.name}")
        
        # Vérifier les problèmes potentiels
        print(f"\n🔧 PROBLÈMES POTENTIELS:")
        print("=" * 60)
        
        # Problème 1: Champs obligatoires manquants
        print("1. Champs obligatoires dans les modèles:")
        
        for model_name, model_class in models_to_check:
            required_fields = []
            for field in model_class._meta.fields:
                if not field.null and not field.blank and field.default is None and field.name not in ['id', 'created_at', 'updated_at']:
                    required_fields.append(field.name)
            
            if required_fields:
                print(f"  {model_name}: {required_fields}")
        
        # Problème 2: Relations ForeignKey
        print("\n2. Relations ForeignKey qui peuvent causer des problèmes:")
        
        for model_name, model_class in models_to_check:
            foreign_keys = []
            for field in model_class._meta.fields:
                if field.many_to_one:
                    foreign_keys.append(f"{field.name} -> {field.related_model.__name__}")
            
            if foreign_keys:
                print(f"  {model_name}: {foreign_keys}")
        
        # Problème 3: Vérifier si les modèles peuvent être créés
        print("\n3. Test de création d'instances:")
        
        try:
            # Test Role (le plus simple)
            print("  Test création Role...")
            role = Role.objects.create(code='TEST', label='Test Role')
            print(f"  ✅ Role créé: {role}")
            role.delete()
            print("  ✅ Role supprimé")
        except Exception as e:
            print(f"  ❌ Erreur création Role: {e}")
        
        try:
            # Test Skill (nécessite un Profile)
            print("  Test création Skill...")
            # Vérifier s'il y a un profil existant
            profile = Profile.objects.first()
            if profile:
                skill = Skill.objects.create(name='Test Skill', profile=profile)
                print(f"  ✅ Skill créé: {skill}")
                skill.delete()
                print("  ✅ Skill supprimé")
            else:
                print("  ⚠️  Aucun Profile disponible pour tester Skill")
        except Exception as e:
            print(f"  ❌ Erreur création Skill: {e}")
        
        # Problème 4: Vérifier la configuration admin
        print("\n4. Configuration admin:")
        
        try:
            from core.admin import UserAdmin, ProfileAdmin, SkillAdmin
            print("  ✅ Classes admin importées avec succès")
        except Exception as e:
            print(f"  ❌ Erreur import admin: {e}")
        
        # Problème 5: Vérifier les migrations
        print("\n5. État des migrations:")
        
        try:
            from django.core.management import execute_from_command_line
            import io
            import sys
            
            # Capturer la sortie de showmigrations
            old_stdout = sys.stdout
            sys.stdout = buffer = io.StringIO()
            
            execute_from_command_line(['manage.py', 'showmigrations'])
            
            sys.stdout = old_stdout
            migrations_output = buffer.getvalue()
            
            print("  État des migrations:")
            for line in migrations_output.split('\n')[:10]:  # Limiter l'affichage
                if line.strip():
                    print(f"    {line}")
                    
        except Exception as e:
            print(f"  ❌ Erreur vérification migrations: {e}")
        
        print(f"\n🎯 SOLUTIONS RECOMMANDÉES:")
        print("=" * 60)
        print("1. S'assurer que l'utilisateur est superuser ou staff")
        print("2. Vérifier que tous les champs obligatoires sont remplis")
        print("3. Créer d'abord les objets de référence (Role, Profile)")
        print("4. Vérifier que les migrations sont à jour")
        print("5. Redémarrer le serveur Django après les modifications")
        
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_admin_permissions()
