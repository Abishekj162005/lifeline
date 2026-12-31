from django.core.management import call_command
from .camps import donate, why_not
from .models import Booking, Camp
from django.utils import timezone
from .models import Bag, BloodRequest
from .services import approve, compatible
from django.test import TestCase
from .models import User

class AccountTests(TestCase):
    def signup(self, role):
        return self.client.post("/signup/", {"username": "asha", "role": role, "password1": "Str0ng-pass-99", "password2": "Str0ng-pass-99"})

    def test_donor_reaches_dashboard(self):
        self.assertRedirects(self.signup("donor"), "/dashboard/")

    def test_cannot_sign_up_as_staff(self):
        self.signup("staff")
        self.assertFalse(User.objects.exists())

    def test_pages_load(self):
        for url in ("/", "/login/", "/signup/"):
            self.assertEqual(self.client.get(url).status_code, 200)

class StockTests(TestCase):
    def test_compatibility(self):
        self.assertTrue(compatible("O-", "AB+"))
        self.assertFalse(compatible("A+", "A-"))
        self.assertFalse(compatible("B+", "A+"))

    def test_approve_uses_exact_group_first(self):
        hospital = User.objects.create_user("h", password="x", role="hospital")
        today = timezone.localdate()
        spare = Bag.objects.create(blood_group="O-", collected_on=today, status="available")
        exact = Bag.objects.create(blood_group="A+", collected_on=today, status="available")
        req = BloodRequest.objects.create(hospital=hospital, patient="p", blood_group="A+", units=1)
        self.assertTrue(approve(req.pk))
        exact.refresh_from_db(); spare.refresh_from_db()
        self.assertEqual((exact.status, spare.status), ("issued", "available"))

    def test_pages_by_role(self):
        for role, code in (("staff", 200), ("donor", 403)):
            self.client.force_login(User.objects.create_user(role, role=role))
            for url in ("/inventory/", "/requests/"):
                self.assertEqual(self.client.get(url).status_code, code)
            self.assertEqual(self.client.get("/dashboard/").status_code, 200)

class CampTests(TestCase):
    def test_book_donate_and_wait(self):
        donor = User.objects.create_user("d", role="donor", blood_group="B+")
        today = timezone.localdate()
        camp = Camp.objects.create(name="c", venue="v", date=today, lat=11, lng=77)
        self.client.force_login(donor)
        self.client.post("/camps/", {"id": camp.id})
        booking = Booking.objects.get()
        self.assertTrue(donate(booking.pk))
        self.assertEqual(Bag.objects.get().status, "testing")
        self.assertEqual(self.client.get(f"/certificate/{booking.pk}/").status_code, 200)
        again = Camp.objects.create(name="c2", venue="v", date=today, lat=11, lng=77)
        self.assertIsNotNone(why_not(donor, again))
        self.assertEqual(self.client.get("/camps/").status_code, 200)

class InsightTests(TestCase):
    def test_alerts_only_reach_compatible_donors(self):
        hospital = User.objects.create_user("h", role="hospital")
        BloodRequest.objects.create(hospital=hospital, patient="secret", blood_group="A+", units=1, urgent=True)
        for name, group, count in (("a", "O-", 1), ("b", "B+", 0)):
            self.client.force_login(User.objects.create_user(name, role="donor", blood_group=group))
            self.assertEqual(len(self.client.get("/alerts/").json()["alerts"]), count)

    def test_staff_pages(self):
        bag = Bag.objects.create(blood_group="A+", collected_on=timezone.localdate())
        self.client.force_login(User.objects.create_user("s", role="staff"))
        for url in ("/analytics/", f"/bag/{bag.pk}/", "/inventory/"):
            self.assertEqual(self.client.get(url).status_code, 200)

class DemoTests(TestCase):
    def test_demo_login(self):
        call_command("seed_demo", verbosity=0)
        self.assertRedirects(self.client.post("/demo/staff/"), "/dashboard/")
        self.assertFalse(User.objects.get(username="demo_staff").is_staff)
