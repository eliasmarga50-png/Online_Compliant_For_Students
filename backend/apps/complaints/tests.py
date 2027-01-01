


from django.test import TestCase
from django.contrib.auth.models import User
from .models import Complaint


class ComplaintTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="12345")

    def test_create_complaint(self):
        complaint = Complaint.objects.create(
            user=self.user,
            title="Test Complaint",
            description="Test Description"
        )

        self.assertEqual(complaint.title, "Test Complaint")
        self.assertEqual(complaint.status, "pending")