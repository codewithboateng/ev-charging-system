import time
import requests
from django.core.management.base import BaseCommand
from django.conf import settings

class Command(BaseCommand):
    help = "Pings the application to keep it awake."

    def handle(self, *args, **kwargs):
        url = settings.ALLOWED_HOSTS[0]
        if not url.startswith("http"):
            url = f"https://{url}"
            
        self.stdout.write(f"Pinging {url}...")
        try:
            response = requests.get(url)
            self.stdout.write(self.style.SUCCESS(f"Success! Status code: {response.status_code}"))
        except requests.RequestException as e:
            self.stdout.write(self.style.ERROR(f"Failed to ping {url}: {e}"))
