import os
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from dashboard.models import OccupancySnapshot
from pallets.models import Pallet
from warehouse.models import Location, Shuttle


class Command(BaseCommand):
    help = 'Seed warehouse locations, shuttle, sample pallets, 7-day history, and demo users.'

    def handle(self, *args, **options):
        self._seed_locations()
        self._seed_shuttle()
        self._seed_demo_users()
        self._seed_sample_pallets()
        self._seed_history()
        self.stdout.write(self.style.SUCCESS('Demo seed completed.'))

    def _seed_locations(self):
        cols = ['A', 'B', 'C', 'D', 'E']
        for row in range(1, 6):
            for col in cols:
                code = f'{col}{row}'
                is_transfer = False
                if code == 'A1':
                    is_transfer = True

                Location.objects.get_or_create(
                    code=code,
                    defaults={
                        'row': row,
                        'col': col,
                        'is_transfer_point': is_transfer,
                    },
                )

    def _seed_shuttle(self):
        Shuttle.objects.get_or_create(
            identifier='SH-01',
            defaults={'status': 'IDLE', 'battery_percentage': 87},
        )

    def _seed_demo_users(self):
        role_env_map = [
            (User.ROLE_ADMIN, 'EVAL_ADMIN_USERNAME', 'EVAL_ADMIN_PASSWORD'),
            (User.ROLE_AUDITOR, 'EVAL_AUDITOR_USERNAME', 'EVAL_AUDITOR_PASSWORD'),
            (User.ROLE_TECHNICIAN, 'EVAL_TECHNICIAN_USERNAME', 'EVAL_TECHNICIAN_PASSWORD'),
        ]

        for role, user_var, pass_var in role_env_map:
            username = os.environ.get(user_var, '').strip()
            password = os.environ.get(pass_var, '').strip()
            if not username or not password:
                continue

            user, _ = User.objects.get_or_create(username=username)
            user.role = role
            user.is_active = True

            if role == User.ROLE_ADMIN:
                user.is_staff = True
                user.is_superuser = True
            else:
                user.is_staff = False
                user.is_superuser = False

            user.set_password(password)
            user.save()

    def _seed_sample_pallets(self):
        if Pallet.objects.exists():
            return

        sample_data = [
            ('PLT-1001', 'BC-880101', 'Steel Fasteners', 120, 'B2'),
            ('PLT-1002', 'BC-880102', 'Copper Wiring', 45, 'C3'),
            ('PLT-1003', 'BC-880103', 'Packaging Cartons', 200, 'D1'),
            ('PLT-1004', 'BC-880104', 'Safety Helmets', 60, 'E4'),
        ]
        for pallet_number, barcode, item_name, quantity, loc_code in sample_data:
            location = Location.objects.get(code=loc_code)
            Pallet.objects.create(
                pallet_number=pallet_number,
                barcode=barcode,
                item_name=item_name,
                quantity=quantity,
                location=location,
                status=Pallet.STATUS_STORED,
            )

    def _seed_history(self):
        today = timezone.localdate()
        # Sample occupied counts for the past 6 days (out of 24 storage locations)
        past_occupied = [6, 8, 7, 10, 9, 5]
        days_ago = 6
        for occupied in past_occupied:
            day = today - timedelta(days=days_ago)
            OccupancySnapshot.objects.get_or_create(
                date=day,
                defaults={
                    'occupied_count': occupied,
                    'free_count': 24 - occupied,
                },
            )
            days_ago = days_ago - 1

        OccupancySnapshot.update_today()
