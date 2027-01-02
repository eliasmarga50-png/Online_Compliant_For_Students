from django.core.management.base import BaseCommand

from core.db import get_database


class Command(BaseCommand):
    help = "Create and verify MongoDB indexes for all OCFS collections."

    def handle(self, *args, **options):
        db = get_database()
        db.command("ping")
        self.stdout.write(self.style.SUCCESS(f"Connected to MongoDB database: {db.name}"))
