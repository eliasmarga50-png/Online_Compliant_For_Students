from core.db.repository import BaseRepository


class ComplaintMessageRepository(BaseRepository):
    collection_name = "complaint_messages"

    def list_for_complaint(self, complaint_id: str, include_internal: bool = False) -> list[dict]:
        query: dict = {"complaint_id": complaint_id}
        if not include_internal:
            query["is_internal"] = False
        return self.find_many(query, sort=[("created_at", 1)], limit=500)


class ComplaintStatusHistoryRepository(BaseRepository):
    collection_name = "complaint_status_history"

    def list_for_complaint(self, complaint_id: str) -> list[dict]:
        return self.find_many({"complaint_id": complaint_id}, sort=[("created_at", 1)], limit=200)


class ComplaintAssignmentRepository(BaseRepository):
    collection_name = "complaint_assignments"

    def list_for_complaint(self, complaint_id: str) -> list[dict]:
        return self.find_many({"complaint_id": complaint_id}, sort=[("created_at", -1)], limit=100)


class ComplaintAttachmentRepository(BaseRepository):
    collection_name = "complaint_attachments"

    def list_for_complaint(self, complaint_id: str) -> list[dict]:
        return self.find_many({"complaint_id": complaint_id}, sort=[("created_at", 1)], limit=100)


class FeedbackRatingRepository(BaseRepository):
    collection_name = "feedback_ratings"

    def find_by_complaint(self, complaint_id: str) -> dict | None:
        return self.find_one({"complaint_id": complaint_id})
