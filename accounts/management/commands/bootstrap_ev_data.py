from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

from drivers.models import Driver
from vehicles.models import Vehicle
# from payments.models import Payment
from charging.models import ChargingSession


class Command(BaseCommand):
    help = "Bootstrap EV Charging roles, permissions, and sample users."

    def handle(self, *args, **options):
        User = get_user_model()

        # Create groups
        attendant_group, _ = Group.objects.get_or_create(name="Attendant")
        manager_group, _ = Group.objects.get_or_create(name="Manager")
        owner_group, _ = Group.objects.get_or_create(name="Owner")

        # Content types
        driver_ct = ContentType.objects.get_for_model(Driver)
        vehicle_ct = ContentType.objects.get_for_model(Vehicle)
        session_ct = ContentType.objects.get_for_model(ChargingSession)

        def perms_for(ct, actions):
            return Permission.objects.filter(
                content_type=ct, codename__in=[f"{a}_{ct.model}" for a in actions]
            )

        # Attendant: add + view for sessions & payments, view for vehicles & drivers
        attendant_perms = (
            list(perms_for(session_ct, ["add", "view"]))
            + list(perms_for(vehicle_ct, ["view"]))
            + list(perms_for(driver_ct, ["add", "view"]))
        )
        attendant_group.permissions.set(attendant_perms)

        # Manager: view/add/change for all domain models
        manager_perms = (
            list(perms_for(session_ct, ["add", "view", "change"]))
            + list(perms_for(vehicle_ct, ["add", "view", "change"]))
            + list(perms_for(driver_ct, ["add", "view", "change"]))
        )
        manager_group.permissions.set(manager_perms)

        # Owner: give all permissions for now
        owner_perms = Permission.objects.all()
        owner_group.permissions.set(owner_perms)

        # Create sample users if they don't exist
        def create_user_if_not_exists(username, email, password, group, is_superuser=False):
            user, created = User.objects.get_or_create(username=username, defaults={"email": email})
            if created:
                user.set_password(password)
            user.is_staff = True
            user.is_superuser = is_superuser
            user.save()
            user.groups.set([group])
            return user, created

        owner, _ = create_user_if_not_exists(
            "owner", "owner@example.com", "Owner123!", owner_group, is_superuser=True
        )

        manager, _ = create_user_if_not_exists(
            "manager", "manager@example.com", "Manager123!", manager_group
        )

        attendant, _ = create_user_if_not_exists(
            "attendant", "attendant@example.com", "Attendant123!", attendant_group
        )

        self.stdout.write(self.style.SUCCESS("Bootstrap complete."))
        self.stdout.write("Users created/updated:")
        self.stdout.write("  owner / Owner123! (superuser)")
        self.stdout.write("  manager / Manager123!")
        self.stdout.write("  attendant / Attendant123!")
