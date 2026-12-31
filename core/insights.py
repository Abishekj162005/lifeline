from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from . import services
from .models import Bag, BloodRequest, GROUPS
from .views import allow

@login_required
def analytics(request):
    allow(request, "staff")
    groups = [g for g, _ in GROUPS]
    asked = dict(BloodRequest.objects.values_list("blood_group").annotate(n=Count("id")))
    states = {}
    for bag in Bag.objects.all():
        states[bag.state] = states.get(bag.state, 0) + 1
    charts = [
        {"title": "Available units", "type": "bar", "labels": groups, "data": [n for _, n in services.stock()]},
        {"title": "Requests by blood group", "type": "bar", "labels": groups, "data": [asked.get(g, 0) for g in groups]},
        {"title": "Bags by status", "type": "doughnut", "labels": list(states), "data": list(states.values())},
    ]
    return render(request, "analytics.html", {"charts": charts})

@login_required
def alerts(request):
    """Urgent pending requests. No patient details are sent."""
    u = request.user
    reqs = BloodRequest.objects.filter(status="pending", urgent=True)
    if u.role == "hospital":
        reqs = reqs.none()
    elif u.role == "donor":
        reqs = [r for r in reqs if u.blood_group and services.compatible(u.blood_group, r.blood_group)]
    return JsonResponse({"alerts": [f"{r.units} unit(s) of {r.blood_group} needed urgently" for r in reqs]})

@login_required
def bag(request, pk):
    allow(request, "staff")
    b = get_object_or_404(Bag.objects.select_related("request__hospital"), pk=pk)
    return render(request, "bag.html", {"b": b, "url": request.build_absolute_uri()})
