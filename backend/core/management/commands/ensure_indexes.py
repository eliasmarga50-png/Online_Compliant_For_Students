from django.core.management.base import BaseCommand

from core.db import get_database
from core.db.indexes import ensure_all_indexes


class Command(BaseCommand):
    help = "Create and verify MongoDB indexes for all OCFS collections."

    def handle(self, *args, **options):
        db = get_database()
        db.command("ping")
        created = ensure_all_indexes(db)
        total = sum(len(names) for names in created.values())
        self.stdout.write(
            self.style.SUCCESS(
                f"Ensured {total} indexes across {len(created)} collections in '{db.name}'."
            )
        )
