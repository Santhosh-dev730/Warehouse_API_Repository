from rest_framework import serializers
from pallets.models import Pallet
from .models import Location, Shuttle


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = ['identifier', 'status', 'battery_percentage', 'updated_at']


class LocationSerializer(serializers.ModelSerializer):
    is_occupied = serializers.SerializerMethodField()
    pallet = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = ['code', 'row', 'col', 'is_transfer_point', 'is_occupied', 'pallet']

    def get_is_occupied(self, obj):
        pallet = Pallet.objects.filter(location=obj).first()
        if pallet is not None:
            return True
        return False

    def get_pallet(self, obj):
        pallet = Pallet.objects.filter(location=obj).first()
        if pallet is None:
            return None

        loaded_by_name = None
        if pallet.loaded_by is not None:
            loaded_by_name = pallet.loaded_by.username

        return {
            'id': pallet.id,
            'pallet_number': pallet.pallet_number,
            'barcode': pallet.barcode,
            'item_name': pallet.item_name,
            'quantity': pallet.quantity,
            'loaded_at': pallet.loaded_at,
            'loaded_by': loaded_by_name,
        }
