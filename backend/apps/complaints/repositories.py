from typing import Optional

from core.db.repository import BaseRepository


class ComplaintRepository(BaseRepository):
    """Repository for the `complaints` MongoDB collection."""

    collection_name = "complaints"

    def find_by_tracking_number(self, tracking_number: str) -> Optional[dict]:
        return self.find_one({"tracking_number": tracking_number.strip().upper()})

    def count_by_status(self, match_filter: Optional[dict] = None) -> dict[str, int]:
        pipeline = []
        if match_filter:
            pipeline.append({"$match": match_filter})
        pipeline.append({"$group": {"_id": "$status", "count": {"$sum": 1}}})
        results = self.aggregate(pipeline)
        return {row["_id"]: row["count"] for row in results}
