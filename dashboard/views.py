from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAuditorOrAdmin
from pallets.models import Pallet
from pallets.serializers import PalletSerializer
from warehouse.models import Location
from .models import OccupancySnapshot


class AuditorDashboardView(APIView):
    permission_classes = [IsAuditorOrAdmin]

    def get(self, request):
        OccupancySnapshot.update_today()

        total_storage = Location.objects.filter(is_transfer_point=False).count()
        if total_storage == 0:
            total_storage = 24

        occupied = Location.objects.filter(is_transfer_point=False, pallet__isnull=False).count()
        free = total_storage - occupied
        if free < 0:
            free = 0

        snapshots = list(OccupancySnapshot.objects.order_by('-date')[:7])
        snapshots.reverse()

        history = []
        for snap in snapshots:
            history.append(
                {
                    'date': snap.date.isoformat(),
                    'occupied_count': snap.occupied_count,
                    'free_count': snap.free_count,
                }
            )

        stored_pallets = Pallet.objects.filter(status=Pallet.STATUS_STORED).select_related(
            'location', 'loaded_by'
        )
        pallet_list = PalletSerializer(stored_pallets, many=True).data

        return Response(
            {
                'current': {
                    'total_storage': total_storage,
                    'occupied': occupied,
                    'free': free,
                },
                'history': history,
                'pallets': pallet_list,
            }
        )
