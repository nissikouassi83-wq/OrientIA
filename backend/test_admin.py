#!/usr/bin/env python
"""
Script de test pour vérifier l'accès admin Django
"""
import os
import sys

# Ajouter le chemin du backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

try:
    import django
    django.setup()
    
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    # Vérifier si le superutilisateur existe
    try:
        admin_user = User.objects.get(username='superadmin')
        print("✅ Superutilisateur 'superadmin' trouvé!")
        print(f"📧 Email: {admin_user.email}")
        print(f"👤 Username: {admin_user.username}")
        print(f"🔐 Is staff: {admin_user.is_staff}")
        print(f"👑 Is superuser: {admin_user.is_superuser}")
        
        # Vérifier les mots de passe
        if admin_user.check_password('superadmin123456'):
            print("✅ Mot de passe correct!")
        else:
            print("❌ Mot de passe incorrect!")
            
    except User.DoesNotExist:
        print("❌ Superutilisateur 'superadmin' non trouvé!")
        
    # Vérifier la configuration admin
    from django.contrib import admin
    print(f"📋 Admin site title: {admin.site.site_header}")
    print(f"🌐 Admin site URL: /admin/")
    
    print("\n🚀 INSTRUCTIONS:")
    print("=" * 50)
    print("1. Démarrez le serveur: python manage.py runserver")
    print("2. Accédez à: http://127.0.0.1:8000/admin/")
    print("3. Username: superadmin")
    print("4. Password: superadmin123456")
    print("=" * 50)
    
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()
