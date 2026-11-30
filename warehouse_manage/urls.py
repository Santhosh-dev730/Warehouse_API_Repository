from django.contrib import admin
from django.urls import include, path
from warehouse.views import HealthCheckView

urlpatterns = [
    path('', HealthCheckView.as_view(), name='root-health'),
    path('admin/', admin.site.urls),
    path('health/', HealthCheckView.as_view(), name='health-check'),
    path('api/', include('accounts.urls')),
    path('api/warehouse/', include('warehouse.urls')),
    path('api/pallets/', include('pallets.urls')),
    path('api/dashboard/', include('dashboard.urls')),
]
