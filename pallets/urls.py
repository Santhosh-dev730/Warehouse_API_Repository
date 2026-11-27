from django.urls import path
from .views import LoadPalletView, UnloadPalletView

urlpatterns = [
    path('load/', LoadPalletView.as_view(), name='pallet-load'),
    path('unload/', UnloadPalletView.as_view(), name='pallet-unload'),
]
