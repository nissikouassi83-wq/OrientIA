"""Crée les rôles RBAC de base (candidate, recruiter, admin)."""
from django.core.management.base import BaseCommand

from core.models import Role


class Command(BaseCommand):
    help = 'Insère les rôles RBAC OrientIA si absents.'

    def handle(self, *args, **options):
        defs = [
            ('candidate', 'Candidat'),
            ('recruiter', 'Recruteur'),
            ('admin', 'Administrateur'),
        ]
        for code, label in defs:
            Role.objects.get_or_create(code=code, defaults={'label': label})
        self.stdout.write(self.style.SUCCESS(f'Rôles : {Role.objects.count()} au total.'))
