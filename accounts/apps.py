import os
import sys

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        """
        Run bootstrap_ev_data when the app is ready.
        
        Safeguards:
        - Skip if running migrations, makemigrations, or collectstatic
        - In development (runserver), only run in the main process (RUN_MAIN=true)
        - Handle database errors gracefully (tables might not exist yet)
        """
        # Skip for management commands that don't need bootstrapping
        skip_commands = {'migrate', 'makemigrations', 'collectstatic', 'createsuperuser', 'shell'}
        if len(sys.argv) > 1 and sys.argv[1] in skip_commands:
            return

        # In development, Django's runserver runs the app twice (once for the reloader).
        # Only run bootstrap in the main process (where RUN_MAIN is set to 'true').
        # In production (gunicorn, etc.), RUN_MAIN won't be set, so we run it.
        is_dev_server = 'runserver' in sys.argv
        if is_dev_server and os.environ.get('RUN_MAIN') != 'true':
            return

        self._run_bootstrap()

    def _run_bootstrap(self):
        """Execute the bootstrap command with error handling."""
        from django.core.management import call_command
        from django.db import OperationalError, ProgrammingError

        try:
            call_command('bootstrap_ev_data', verbosity=1)
        except (OperationalError, ProgrammingError) as e:
            # Database tables don't exist yet (need to run migrations first)
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Skipping bootstrap_ev_data: {e}")
