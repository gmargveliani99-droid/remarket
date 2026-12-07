from django.conf import settings
from django.core.mail import send_mail
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile, User


@receiver(post_save, sender=User)
def create_profile_and_send_welcome(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)
        send_mail(
            subject="Welcome to ReMarket!",
            message=(
                f"Hi {instance.email},\n\n"
                "Your account on ReMarket is ready. You can now list items, "
                "browse discounts, and buy items."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[instance.email],
            fail_silently=True,
        )