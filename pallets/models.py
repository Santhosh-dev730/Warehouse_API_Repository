from django.conf import settings
from django.db import models
from warehouse.models import Location


class Pallet(models.Model):
    STATUS_STORED = 'STORED'
    STATUS_UNLOADED = 'UNLOADED'

    STATUS_CHOICES = [
        (STATUS_STORED, 'Stored'),
        (STATUS_UNLOADED, 'Unloaded'),
    ]

    pallet_number = models.CharField(max_length=64, unique=True)
    barcode = models.CharField(max_length=64)
    item_name = models.CharField(max_length=120)
    quantity = models.PositiveIntegerField()
    location = models.OneToOneField(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pallet',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_STORED)
    loaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='loaded_pallets',
    )
    loaded_at = models.DateTimeField(auto_now_add=True)
    unloaded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-loaded_at']

    def __str__(self):
        loc = self.location.code if self.location else 'UNLOADED'
        return f'{self.pallet_number} ({loc})'
