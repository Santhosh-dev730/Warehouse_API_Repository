import os
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from warehouse.models import Location


class WarehouseAPITests(APITestCase):
    def setUp(self):
        # Seed locations, shuttle, and sample data
        from django.core.management import call_command

        os.environ['EVAL_ADMIN_USERNAME'] = 'test_admin'
        os.environ['EVAL_ADMIN_PASSWORD'] = 'AdminPass1234!'
        os.environ['EVAL_AUDITOR_USERNAME'] = 'test_auditor'
        os.environ['EVAL_AUDITOR_PASSWORD'] = 'AuditorPass1234!'
        os.environ['EVAL_TECHNICIAN_USERNAME'] = 'test_tech'
        os.environ['EVAL_TECHNICIAN_PASSWORD'] = 'TechPass1234!'
        call_command('seed_demo')

    def _login(self, username, password):
        res = self.client.post('/api/auth/login/', {'username': username, 'password': password}, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        token = res.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return res.data

    def test_health_check_unauthenticated(self):
        res = self.client.get('/health/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['status'], 'ok')

    def test_map_and_shuttle_accessible_to_all_roles(self):
        self._login('test_auditor', 'AuditorPass1234!')
        map_res = self.client.get('/api/warehouse/map/')
        self.assertEqual(map_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(map_res.data['locations']), 25)
        self.assertEqual(map_res.data['summary']['total_storage'], 24)

        shuttle_res = self.client.get('/api/warehouse/shuttle/')
        self.assertEqual(shuttle_res.status_code, status.HTTP_200_OK)
        self.assertEqual(shuttle_res.data['identifier'], 'SH-01')

    def test_rbac_restrictions(self):
        # Auditor cannot load/unload or manage users
        self._login('test_auditor', 'AuditorPass1234!')
        res = self.client.post('/api/pallets/load/', {'location_code': 'A2'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        res = self.client.get('/api/users/')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

        # Technician cannot view auditor dashboard or manage users
        self._login('test_tech', 'TechPass1234!')
        res = self.client.get('/api/dashboard/')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        res = self.client.get('/api/users/')
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_load_and_unload_workflow(self):
        self._login('test_tech', 'TechPass1234!')

        # Cannot load into transfer point A1
        bad_res = self.client.post(
            '/api/pallets/load/',
            {
                'pallet_number': 'PLT-9999',
                'barcode': 'BC-9999',
                'item_name': 'Test Item',
                'quantity': 10,
                'location_code': 'A1',
            },
            format='json',
        )
        self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Load into free location A2
        load_res = self.client.post(
            '/api/pallets/load/',
            {
                'pallet_number': 'PLT-9999',
                'barcode': 'BC-9999',
                'item_name': 'Test Item',
                'quantity': 10,
                'location_code': 'A2',
            },
            format='json',
        )
        self.assertEqual(load_res.status_code, status.HTTP_201_CREATED)

        # Unload from A2
        unload_res = self.client.post('/api/pallets/unload/', {'location_code': 'A2'}, format='json')
        self.assertEqual(unload_res.status_code, status.HTTP_200_OK)

    def test_auditor_dashboard_and_admin_users(self):
        self._login('test_auditor', 'AuditorPass1234!')
        dash_res = self.client.get('/api/dashboard/')
        self.assertEqual(dash_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(dash_res.data['history']), 7)

        self._login('test_admin', 'AdminPass1234!')
        create_res = self.client.post(
            '/api/users/',
            {'username': 'new_tech', 'password': 'NewUser1234!', 'role': 'technician'},
            format='json',
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
