from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Location, Shuttle
from .serializers import LocationSerializer, ShuttleSerializer


class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'status': 'ok'})


class WarehouseMapView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        locations = Location.objects.all()
        serializer = LocationSerializer(locations, many=True)
        location_list = serializer.data

        total_storage = 0
        occupied_count = 0
        for loc in location_list:
            if not loc['is_transfer_point']:
                total_storage = total_storage + 1
                if loc['is_occupied']:
                    occupied_count = occupied_count + 1

        free_count = total_storage - occupied_count

        return Response(
            {
                'locations': location_list,
                'summary': {
                    'total_storage': total_storage,
                    'occupied': occupied_count,
                    'free': free_count,
                },
            }
        )


class LocationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, code):
        try:
            location = Location.objects.get(code=code.upper())
        except Location.DoesNotExist:
            return Response(
                {'detail': 'Location not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = LocationSerializer(location)
        return Response(serializer.data)


class ShuttleStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        shuttle = Shuttle.objects.first()
        if shuttle is None:
            return Response(
                {
                    'identifier': 'SH-01',
                    'status': 'IDLE',
                    'battery_percentage': 100,
                    'updated_at': None,
                }
            )
        serializer = ShuttleSerializer(shuttle)
        return Response(serializer.data)
