"""Création automatique du profil à l'inscription."""
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from core.models import OnboardingProgress, Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def creer_profil_si_absent(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)
        OnboardingProgress.objects.get_or_create(user=instance)
