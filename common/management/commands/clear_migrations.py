import os
from pathlib import Path
from django.core.management.base import BaseCommand
from django.apps import apps


class Command(BaseCommand):
    help = "Delete ALL migration files across the project (except __init__.py)."

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("⚠ This will delete ALL migrations except __init__.py"))
        self.stdout.write(self.style.WARNING("⚠ Use ONLY in development."))

        confirm = input("Type YES to continue: ")

        # Case-insensitive match
        if confirm.strip().lower() != "yes":
            self.stdout.write(self.style.ERROR("Cancelled."))
            return

        deleted = []

        # Loop through ALL apps (including custom ones with dotted paths)
        for app_config in apps.get_app_configs():
            app_path = Path(app_config.path)
            migrations_dir = app_path / "migrations"

            if not migrations_dir.exists():
                continue

            for file in migrations_dir.iterdir():
                if file.name == "__init__.py":
                    continue

                if file.suffix == ".py":
                    file.unlink()
                    deleted.append(str(file))

        self.stdout.write(self.style.SUCCESS(f"✔ Deleted {len(deleted)} migration files."))

        if deleted:
            self.stdout.write("\nDeleted files:")
            for f in deleted:
                self.stdout.write(f" - {f}")

        self.stdout.write(self.style.SUCCESS("\nNext steps:"))
        self.stdout.write("  python manage.py makemigrations")
        self.stdout.write("  python manage.py migrate --fake-initial")
