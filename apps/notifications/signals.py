


from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.complaints.models import ComplaintResponse
from .services import NotificationService


@receiver(post_save, sender=ComplaintResponse)
def create_notification_on_response(sender, instance, created, **kwargs):
    if created:
        complaint = instance.complaint
        user = complaint.user

        message = f"Your complaint '{complaint.title}' has a new response."

        NotificationService.create_notification(
            user=user,
            message=message,
            complaint_id=complaint.id
        )