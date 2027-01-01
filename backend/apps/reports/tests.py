


from django.test import TestCase
from django.contrib.auth.models import User
from apps.complaints.models import Complaint


class ReportTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="admin",
            password="12345",
            is_staff=True
        )

        Complaint.objects.create(
            user=self.user,
            title="Test Complaint",
            description="Test Description"
        )

    def test_report_list_access(self):
        self.client.login(username="admin", password="12345")
        response = self.client.get("/reports/")
        self.assertEqual(response.status_code, 200)

    def test_csv_export(self):
        self.client.login(username="admin", password="12345")
        response = self.client.get("/reports/export/?format=csv")
        self.assertEqual(response.status_code, 200)

    def test_pdf_export(self):
        self.client.login(username="admin", password="12345")
        response = self.client.get("/reports/export/?format=pdf")
        self.assertEqual(response.status_code, 200)