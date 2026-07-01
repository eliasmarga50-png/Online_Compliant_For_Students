


from django.test import TestCase
from django.contrib.auth.models import User
from .models import Notification


class NotificationTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="12345")

    def test_create_notification(self):
        notification = Notification.objects.create(
            user=self.user,
            message="Test notification"
        )

        self.assertEqual(notification.user.username, "testuser")
        self.assertFalse(notification.is_read)