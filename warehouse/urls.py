from django.urls import path
from .views import LocationDetailView, ShuttleStatusView, WarehouseMapView

urlpatterns = [
    path('map/', WarehouseMapView.as_view(), name='warehouse-map'),
    path('locations/<str:code>/', LocationDetailView.as_view(), name='location-detail'),
    path('shuttle/', ShuttleStatusView.as_view(), name='shuttle-status'),
]
