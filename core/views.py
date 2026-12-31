from django import forms
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta
from . import services
from .models import Bag, BloodRequest, User

class SignupForm(UserCreationForm):
    # Staff is left out on purpose: only an administrator can grant it
    role = forms.ChoiceField(choices=[("donor", "Donor"), ("hospital", "Hospital")])

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "role", "blood_group", "city")

def home(request):
    return render(request, "home.html")

def signup(request):
    form = SignupForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("dashboard")
    return render(request, "form.html", {"form": form, "title": "Sign up"})

def allow(request, *roles):
    if request.user.role not in roles:
        raise PermissionDenied

class BagForm(forms.ModelForm):
    quantity = forms.IntegerField(min_value=1, max_value=20, initial=1)

    class Meta:
        model = Bag
        fields = ("blood_group", "collected_on")
        widgets = {"collected_on": forms.DateInput(attrs={"type": "date"})}

    def clean_collected_on(self):
        day = self.cleaned_data["collected_on"]
        if day > timezone.localdate():
            raise forms.ValidationError("Collection date cannot be in the future.")
        return day

class RequestForm(forms.ModelForm):
    class Meta:
        model = BloodRequest
        fields = ("patient", "blood_group", "units", "urgent")

@login_required
def dashboard(request):
    u = request.user
    ctx = {}
    if u.role == "donor":
        stats = [("Blood group", u.blood_group or "Not set"), ("City", u.city or "Not set")]
    else:
        reqs = BloodRequest.objects.filter(status="pending")
        if u.role == "hospital":
            reqs = reqs.filter(hospital=u)
        stats = [("Units available", services.usable().count()), ("Pending requests", reqs.count())]
        if u.role == "staff":
            soon = timezone.localdate() - timedelta(days=35)
            stats += [("Expiring within 7 days", services.usable().filter(collected_on__lte=soon).count()),
                      ("Registered donors", User.objects.filter(role="donor").count())]
        ctx["stock"] = services.stock()
    return render(request, "dashboard.html", {**ctx, "stats": stats})

@login_required
def inventory(request):
    allow(request, "staff")
    form = BagForm(request.POST if "add" in request.POST else None)
    if request.method == "POST":
        if "add" in request.POST:
            if form.is_valid():
                Bag.objects.bulk_create([Bag(**{k: form.cleaned_data[k] for k in ("blood_group", "collected_on")}) for _ in range(form.cleaned_data["quantity"])])
                return redirect("inventory")
        else:
            bag = get_object_or_404(Bag, pk=request.POST.get("id"), status="testing")
            bag.status = "available" if request.POST.get("action") == "pass" else "discarded"
            bag.save()
            return redirect("inventory")
    return render(request, "inventory.html", {"form": form, "bags": Bag.objects.order_by("-id")[:100]})

@login_required
def requests_page(request):
    allow(request, "staff", "hospital")
    staff = request.user.role == "staff"
    form = None if staff else RequestForm(request.POST or None)
    if request.method == "POST":
        if staff:
            req = get_object_or_404(BloodRequest, pk=request.POST.get("id"), status="pending")
            if request.POST.get("action") == "approve":
                if services.approve(req.pk):
                    messages.success(request, "Approved and bags issued.")
                else:
                    messages.error(request, "Not enough compatible units.")
            else:
                req.status = "rejected"
                req.save()
            return redirect("requests")
        if form.is_valid():
            form.instance.hospital = request.user
            form.save()
            return redirect("requests")
    reqs = BloodRequest.objects.select_related("hospital").prefetch_related("bags").order_by("-urgent", "-id")
    if not staff:
        reqs = reqs.filter(hospital=request.user)
    return render(request, "requests.html", {"form": form, "reqs": reqs, "stock": services.stock()})
