from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import Bag, BloodRequest, Camp, GROUPS, User

class Command(BaseCommand):
    help = "Create demo accounts and made-up sample data"

    def handle(self, *args, **options):
        users = {}
        for role in ("staff", "hospital", "donor"):
            users[role], new = User.objects.get_or_create(username=f"demo_{role}", defaults={"role": role, "city": "Coimbatore", "blood_group": "O+" if role == "donor" else ""})
            if new:
                users[role].set_unusable_password()
                users[role].save()
        today = timezone.localdate()
        if not Bag.objects.exists():
            for i, (g, _) in enumerate(GROUPS):
                Bag.objects.bulk_create([Bag(blood_group=g, collected_on=today - timedelta(days=n * 4), status="available") for n in range(2 + i % 4)])
            BloodRequest.objects.create(hospital=users["hospital"], patient="Sample patient", blood_group="A+", units=2, urgent=True)
        if not Camp.objects.filter(date__gte=today).exists():
            Camp.objects.create(name="Sample donation camp", venue="Demo venue", date=today + timedelta(days=30), lat=11.0168, lng=76.9558)
        self.stdout.write("Demo data ready")
