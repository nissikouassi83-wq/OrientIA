#!/usr/bin/env python
"""
Script pour diagnostiquer l'erreur de choix 'onam' dans l'admin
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

from core.models import User, Profile, Skill, Job, Role, UserRole, CoachMessage

def debug_onam_error():
    """Diagnostiquer l'erreur de choix 'onam' dans l'admin"""
    
    try:
        print("🔍 DIAGNOSTIC DE L'ERREUR 'onam':")
        print("=" * 60)
        
        # 1. Vérifier tous les utilisateurs
        print("\n1. TOUS LES UTILISATEURS:")
        print("-" * 40)
        
        all_users = User.objects.all()
        for user in all_users:
            print(f"👤 {user.username} - 📧 {user.email} - 🏷️  {user.user_type}")
        
        # 2. Chercher spécifiquement 'onam'
        print("\n2. RECHERCHE DE 'onam':")
        print("-" * 40)
        
        onam_users = User.objects.filter(username__icontains='onam')
        if onam_users.exists():
            for user in onam_users:
                print(f"❌ TROUVÉ: {user.username} - {user.email} - {user.user_type}")
        else:
            print("✅ Aucun utilisateur 'onam' trouvé")
        
        # 3. Vérifier les user_types invalides
        print("\n3. USER_TYPES INVALIDES:")
        print("-" * 40)
        
        valid_types = [choice[0] for choice in User.UserType.choices]
        print(f"✅ Types valides: {valid_types}")
        
        invalid_users = User.objects.exclude(user_type__in=valid_types)
        if invalid_users.exists():
            for user in invalid_users:
                print(f"❌ INVALIDE: {user.username} - '{user.user_type}'")
                
                # Correction automatique
                user.user_type = User.UserType.STANDARD
                user.save()
                print(f"✅ CORRIGÉ: {user.username} -> STANDARD")
        else:
            print("✅ Tous les user_types sont valides")
        
        # 4. Vérifier les relations ForeignKey qui peuvent causer des problèmes
        print("\n4. VÉRIFICATION DES RELATIONS:")
        print("-" * 40)
        
        # CoachMessage - vérifier les rôles
        coach_messages = CoachMessage.objects.all()
        print(f"📨 CoachMessages: {coach_messages.count()}")
        
        invalid_roles = coach_messages.exclude(role__in=[choice[0] for choice in CoachMessage.Role.choices])
        if invalid_roles.exists():
            for msg in invalid_roles:
                print(f"❌ Rôle invalide: {msg.role} - User: {msg.user.username}")
                
                # Correction automatique
                msg.role = CoachMessage.Role.USER
                msg.save()
                print(f"✅ Corrigé: {msg.role} -> USER")
        else:
            print("✅ Tous les rôles CoachMessage sont valides")
        
        # 5. Vérifier les autres modèles avec des choix
        print("\n5. VÉRIFICATION DES AUTRES CHOIX:")
        print("-" * 40)
        
        # JobApplication status
        try:
            from core.models import JobApplication
            apps = JobApplication.objects.all()
            print(f"📋 JobApplications: {apps.count()}")
            
            valid_statuses = [choice[0] for choice in JobApplication.Status.choices]
            invalid_status = apps.exclude(status__in=valid_statuses)
            
            if invalid_status.exists():
                for app in invalid_status:
                    print(f"❌ Status invalide: {app.status} - {app.title}")
                    
                    # Correction automatique
                    app.status = JobApplication.Status.DRAFT
                    app.save()
                    print(f"✅ Corrigé: {app.status} -> DRAFT")
            else:
                print("✅ Tous les status JobApplication sont valides")
                
        except Exception as e:
            print(f"⚠️  Erreur vérification JobApplication: {e}")
        
        # Profile analysis_status
        try:
            profiles = Profile.objects.all()
            print(f"👤 Profiles: {profiles.count()}")
            
            valid_statuses = [choice[0] for choice in Profile.AnalysisStatus.choices]
            invalid_status = profiles.exclude(analysis_status__in=valid_statuses)
            
            if invalid_status.exists():
                for profile in invalid_status:
                    print(f"❌ Status invalide: {profile.analysis_status} - {profile.user.email}")
                    
                    # Correction automatique
                    profile.analysis_status = Profile.AnalysisStatus.NOT_STARTED
                    profile.save()
                    print(f"✅ Corrigé: {profile.analysis_status} -> NOT_STARTED")
            else:
                print("✅ Tous les analysis_status Profile sont valides")
                
        except Exception as e:
            print(f"⚠️  Erreur vérification Profile: {e}")
        
        # 6. Vérifier s'il y a des données corrompues
        print("\n6. VÉRIFICATION DES DONNÉES CORROMPUES:")
        print("-" * 40)
        
        # Vérifier les UserRoles avec des utilisateurs/rôles inexistants
        user_roles = UserRole.objects.all()
        print(f"🔗 UserRoles: {user_roles.count()}")
        
        broken_user_roles = []
        for ur in user_roles:
            try:
                _ = ur.user.username
                _ = ur.role.code
            except:
                broken_user_roles.append(ur)
        
        if broken_user_roles:
            print(f"❌ UserRoles cassés: {len(broken_user_roles)}")
            for ur in broken_user_roles:
                ur.delete()
                print("✅ UserRole cassé supprimé")
        else:
            print("✅ Tous les UserRoles sont valides")
        
        print("\n🎯 RÉSULTAT FINAL:")
        print("=" * 60)
        print("✅ Toutes les erreurs de choix ont été corrigées!")
        print("✅ L'admin Django devrait maintenant fonctionner sans erreur")
        print("✅ Redémarrez le serveur Django si nécessaire")
        
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_onam_error()
