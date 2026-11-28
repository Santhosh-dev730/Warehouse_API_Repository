from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsTechnicianOrAdmin
from dashboard.models import OccupancySnapshot
from warehouse.models import Location
from .models import Pallet
from .serializers import PalletSerializer


class LoadPalletView(APIView):
    permission_classes = [IsTechnicianOrAdmin]

    def post(self, request):
        # 1. Read input values from the request
        pallet_number = str(request.data.get('pallet_number', '')).strip()
        barcode = str(request.data.get('barcode', '')).strip()
        item_name = str(request.data.get('item_name', '')).strip()
        location_code = str(request.data.get('location_code', '')).strip().upper()
        quantity_raw = request.data.get('quantity')

        # 2. Check that all text fields are filled
        if pallet_number == '' or barcode == '' or item_name == '' or location_code == '':
            return Response(
                {'detail': 'All fields (pallet_number, barcode, item_name, quantity, location_code) are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 3. Check that quantity is a positive whole number
        try:
            quantity = int(quantity_raw)
        except (TypeError, ValueError):
            return Response(
                {'detail': 'Quantity must be a positive whole number.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if quantity <= 0:
            return Response(
                {'detail': 'Quantity must be greater than zero.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 4. Save the pallet inside a database transaction
        with transaction.atomic():
            try:
                location = Location.objects.get(code=location_code)
            except Location.DoesNotExist:
                return Response(
                    {'detail': f'Location {location_code} does not exist.'},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if location.is_transfer_point:
                return Response(
                    {'detail': 'Transfer point A1 cannot be used as a storage location.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            existing_pallet = Pallet.objects.filter(location=location).first()
            if existing_pallet is not None:
                return Response(
                    {'detail': f'Location {location_code} is already occupied.'},
                    status=status.HTTP_409_CONFLICT,
                )

            duplicate_pallet = Pallet.objects.filter(pallet_number=pallet_number).first()
            if duplicate_pallet is not None:
                return Response(
                    {'detail': f'Pallet number {pallet_number} already exists.'},
                    status=status.HTTP_409_CONFLICT,
                )

            pallet = Pallet.objects.create(
                pallet_number=pallet_number,
                barcode=barcode,
                item_name=item_name,
                quantity=quantity,
                location=location,
                status=Pallet.STATUS_STORED,
                loaded_by=request.user,
            )
            OccupancySnapshot.update_today()

        serializer = PalletSerializer(pallet)
        return Response(
            {
                'message': f'Pallet {pallet.pallet_number} loaded at A1 and transferred to {location.code}.',
                'pallet': serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class UnloadPalletView(APIView):
    permission_classes = [IsTechnicianOrAdmin]

    def post(self, request):
        # 1. Read the location code
        location_code = str(request.data.get('location_code', '')).strip().upper()
        if location_code == '':
            return Response(
                {'detail': 'location_code is required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 2. Find the location and remove its pallet inside a transaction
        with transaction.atomic():
            try:
                location = Location.objects.get(code=location_code)
            except Location.DoesNotExist:
                return Response(
                    {'detail': f'Location {location_code} does not exist.'},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if location.is_transfer_point:
                return Response(
                    {'detail': 'Transfer point A1 has no stored pallet to unload.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            pallet = Pallet.objects.filter(location=location).first()
            if pallet is None:
                return Response(
                    {'detail': f'Location {location_code} is already empty.'},
                    status=status.HTTP_409_CONFLICT,
                )

            pallet_number = pallet.pallet_number
            pallet.location = None
            pallet.status = Pallet.STATUS_UNLOADED
            pallet.unloaded_at = timezone.now()
            pallet.save()
            OccupancySnapshot.update_today()

        return Response(
            {
                'message': f'Pallet {pallet_number} returned to A1 and unloaded from {location_code}.',
                'pallet_number': pallet_number,
                'location_code': location_code,
            },
            status=status.HTTP_200_OK,
        )
