from django.conf import settings
from django.contrib.auth import login
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .models import User

@require_POST
def demo_login(request, role):
    if not settings.DEMO or role not in ("staff", "hospital", "donor"):
        raise Http404
    # Demo accounts can never open the /admin/ panel
    user = get_object_or_404(User, username=f"demo_{role}", is_superuser=False, is_staff=False)
    login(request, user)
    return redirect("dashboard")
