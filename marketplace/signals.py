from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ActivityLog, Listing


@receiver(post_save, sender=Listing)
def log_listing_activity(sender, instance, created, **kwargs):
    if created:
        ActivityLog.objects.create(
            listing=instance,
            message=f"Listing created by {instance.seller.email} at ${instance.effective_price}",
        )
    elif instance.status == Listing.Status.SOLD:
        buyer_email = instance.buyer.email if instance.buyer else "an unknown buyer"
        latest = instance.logs.first()
        sold_msg = f"Marked as SOLD to {buyer_email}"
        if not latest or latest.message != sold_msg:
            ActivityLog.objects.create(
                listing=instance,
                message=sold_msg,
            )