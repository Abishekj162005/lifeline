from datetime import timedelta
from django.core.validators import MaxValueValidator, MinValueValidator
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from django.db import models

GROUPS = [(g, g) for g in ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")]

class User(AbstractUser):
    class Role(models.TextChoices):
        DONOR = "donor", "Donor"
        HOSPITAL = "hospital", "Hospital"
        STAFF = "staff", "Blood bank staff"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.DONOR)
    blood_group = models.CharField(max_length=3, choices=GROUPS, blank=True)
    city = models.CharField(max_length=60, blank=True)

SHELF_DAYS = 42

class BloodRequest(models.Model):
    hospital = models.ForeignKey(User, on_delete=models.CASCADE)
    patient = models.CharField(max_length=80)
    blood_group = models.CharField(max_length=3, choices=GROUPS)
    units = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    urgent = models.BooleanField(default=False)
    status = models.CharField(max_length=10, default="pending")
    created = models.DateTimeField(auto_now_add=True)

class Bag(models.Model):
    blood_group = models.CharField(max_length=3, choices=GROUPS)
    collected_on = models.DateField()
    status = models.CharField(max_length=10, default="testing")  # testing, available, issued, discarded
    request = models.ForeignKey(BloodRequest, null=True, blank=True, on_delete=models.SET_NULL, related_name="bags")

    @property
    def expires_on(self):
        return self.collected_on + timedelta(days=SHELF_DAYS)

    @property
    def state(self):
        return "expired" if self.status in ("testing", "available") and self.expires_on < timezone.localdate() else self.status

class Camp(models.Model):
    name = models.CharField(max_length=80)
    venue = models.CharField(max_length=120)
    date = models.DateField()
    lat = models.FloatField(validators=[MinValueValidator(-90), MaxValueValidator(90)])
    lng = models.FloatField(validators=[MinValueValidator(-180), MaxValueValidator(180)])

class Booking(models.Model):
    donor = models.ForeignKey(User, on_delete=models.CASCADE)
    camp = models.ForeignKey(Camp, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, default="booked")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["donor", "camp"], name="one_booking_per_camp")]
