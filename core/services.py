from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from .models import Bag, BloodRequest, GROUPS, SHELF_DAYS

def compatible(donor, recipient):
    """Red cell compatibility: ABO antigens and Rh factor."""
    abo = lambda g: set(g[:-1]) - {"O"}
    return abo(donor) <= abo(recipient) and (donor[-1] == "-" or recipient[-1] == "+")

def usable():
    return Bag.objects.filter(status="available", collected_on__gte=timezone.localdate() - timedelta(days=SHELF_DAYS))

def stock():
    return [(g, usable().filter(blood_group=g).count()) for g, _ in GROUPS]

@transaction.atomic
def approve(pk):
    req = BloodRequest.objects.select_for_update().get(pk=pk, status="pending")
    groups = [g for g, _ in GROUPS if compatible(g, req.blood_group)]
    bags = list(usable().select_for_update().filter(blood_group__in=groups))
    # Exact group first, keep O- for last, then oldest first
    bags.sort(key=lambda b: (b.blood_group != req.blood_group, b.blood_group == "O-", b.collected_on))
    if len(bags) < req.units:
        return False
    Bag.objects.filter(pk__in=[b.pk for b in bags[:req.units]]).update(status="issued", request=req)
    req.status = "approved"
    req.save()
    return True
