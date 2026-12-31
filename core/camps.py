from datetime import timedelta
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .models import Bag, Booking, Camp
from .views import allow

GAP = timedelta(days=90)  # simplified rule between donations

class CampForm(forms.ModelForm):
    class Meta:
        model = Camp
        fields = ("name", "venue", "date", "lat", "lng")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

def why_not(donor, camp):
    """Returns the reason a donor cannot book, or None."""
    mine = Booking.objects.filter(donor=donor)
    if camp.date < timezone.localdate():
        return "This camp is over."
    if mine.filter(status="booked").exists():
        return "You already have an upcoming booking."
    last = mine.filter(status="donated").order_by("-camp__date").first()
    if last and camp.date < last.camp.date + GAP:
        return f"You can donate again from {last.camp.date + GAP:%d %b %Y}."

@transaction.atomic
def donate(pk):
    b = get_object_or_404(Booking.objects.select_for_update(), pk=pk, status="booked")
    if b.camp.date > timezone.localdate() or not b.donor.blood_group:
        return False
    b.status = "donated"
    b.save()
    Bag.objects.create(blood_group=b.donor.blood_group, collected_on=b.camp.date)
    return True

@login_required
def camps(request):
    allow(request, "staff", "donor")
    staff = request.user.role == "staff"
    form = CampForm(request.POST or None) if staff and "add" in request.POST else (CampForm() if staff else None)
    if request.method == "POST":
        if staff and "add" in request.POST:
            if form.is_valid():
                form.save()
                return redirect("camps")
        elif staff:
            if not donate(request.POST.get("id")):
                messages.error(request, "Needs a donor blood group, on or after the camp date.")
            return redirect("camps")
        else:
            camp = get_object_or_404(Camp, pk=request.POST.get("id"))
            reason = why_not(request.user, camp)
            if not reason:
                Booking.objects.get_or_create(donor=request.user, camp=camp)
            messages.info(request, reason or "Slot booked.")
            return redirect("camps")
    upcoming = Camp.objects.filter(date__gte=timezone.localdate()).order_by("date")
    bookings = Booking.objects.select_related("camp", "donor").order_by("-camp__date")
    if not staff:
        bookings = bookings.filter(donor=request.user)
    points = [[c.lat, c.lng, f"{c.name}, {c.date:%d %b}"] for c in upcoming]
    return render(request, "camps.html", {"form": form, "camps": upcoming, "bookings": bookings, "points": points})

@login_required
def certificate(request, pk):
    b = get_object_or_404(Booking, pk=pk, donor=request.user, status="donated")
    return render(request, "certificate.html", {"b": b})
