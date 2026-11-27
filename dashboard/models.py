from django.db import models
from django.utils import timezone


class OccupancySnapshot(models.Model):
    date = models.DateField(unique=True)
    occupied_count = models.PositiveSmallIntegerField()
    free_count = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ['date']

    def __str__(self):
        return f'{self.date}: {self.occupied_count} occupied / {self.free_count} free'

    @classmethod
    def update_today(cls):
        from warehouse.models import Location

        total_storage = Location.objects.filter(is_transfer_point=False).count()
        if total_storage == 0:
            total_storage = 24

        occupied = Location.objects.filter(is_transfer_point=False, pallet__isnull=False).count()
        free = total_storage - occupied
        if free < 0:
            free = 0

        today = timezone.localdate()

        cls.objects.update_or_create(
            date=today,
            defaults={
                'occupied_count': occupied,
                'free_count': free,
            },
        )
