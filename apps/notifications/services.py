


from .models import Notification


class NotificationService:

    @staticmethod
    def create_notification(user, message, complaint_id=None):
        return Notification.objects.create(
            user=user,
            message=message,
            complaint_id=complaint_id
        )

    @staticmethod
    def mark_all_as_read(user):
        return Notification.objects.filter(user=user, is_read=False).update(is_read=True)