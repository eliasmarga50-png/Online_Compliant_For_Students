


from .models import Complaint, ComplaintResponse


class ComplaintService:

    @staticmethod
    def create_complaint(user, data):
        return Complaint.objects.create(
            user=user,
            title=data["title"],
            description=data["description"]
        )

    @staticmethod
    def add_response(complaint, admin, message):
        response = ComplaintResponse.objects.create(
            complaint=complaint,
            admin=admin,
            message=message
        )

        complaint.status = "in_review"
        complaint.save()

        return response