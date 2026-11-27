from rest_framework import serializers
from .models import Pallet


class PalletSerializer(serializers.ModelSerializer):
    location_code = serializers.CharField(source='location.code', read_only=True, default=None)
    loaded_by = serializers.CharField(source='loaded_by.username', read_only=True, default=None)

    class Meta:
        model = Pallet
        fields = [
            'id',
            'pallet_number',
            'barcode',
            'item_name',
            'quantity',
            'location_code',
            'status',
            'loaded_by',
            'loaded_at',
            'unloaded_at',
        ]
