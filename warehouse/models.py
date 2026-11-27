from django.db import models


class Location(models.Model):
    code = models.CharField(max_length=4, unique=True)
    row = models.PositiveSmallIntegerField()
    col = models.CharField(max_length=1)
    is_transfer_point = models.BooleanField(default=False)

    class Meta:
        ordering = ['row', 'col']

    def __str__(self):
        return self.code


class Shuttle(models.Model):
    identifier = models.CharField(max_length=32, unique=True)
    status = models.CharField(max_length=32, default='IDLE')
    battery_percentage = models.PositiveSmallIntegerField(default=100)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.identifier} ({self.status}, {self.battery_percentage}%)'
