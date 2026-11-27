from django.urls import path
from .views import AuditorDashboardView

urlpatterns = [
    path('', AuditorDashboardView.as_view(), name='auditor-dashboard'),
]
