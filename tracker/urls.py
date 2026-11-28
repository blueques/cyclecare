from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("tracker/", views.index, name="tracker"),
    path("endometriosis/", views.endometriosis, name="endometriosis"),
    path("nutrition/", views.nutrition, name="nutrition"),
    path("api/auth/register/", views.api_register, name="api_register"),
    path("api/auth/login/", views.api_login, name="api_login"),
    path("api/auth/logout/", views.api_logout, name="api_logout"),
    path("api/dashboard/", views.api_dashboard, name="api_dashboard"),
    path("api/periods/", views.api_add_period, name="api_add_period"),
    path("api/symptoms/", views.api_add_symptom, name="api_add_symptom"),
    path("api/reports/download/", views.api_download_report, name="api_download_report"),
]
