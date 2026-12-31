from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from core import camps, demo, insights, views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("login/", auth.LoginView.as_view(template_name="form.html", extra_context={"title": "Log in", "demo": settings.DEMO}), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("inventory/", views.inventory, name="inventory"),
    path("requests/", views.requests_page, name="requests"),
    path("camps/", camps.camps, name="camps"),
    path("certificate/<int:pk>/", camps.certificate, name="certificate"),
    path("analytics/", insights.analytics, name="analytics"),
    path("alerts/", insights.alerts, name="alerts"),
    path("bag/<int:pk>/", insights.bag, name="bag"),
    path("demo/<str:role>/", demo.demo_login, name="demo"),
    path("admin/", admin.site.urls),
]
