from django.core.management import call_command
from django.test import TestCase

from .admin import DeviceAdmin
from .models import Device


class DeviceModelTest(TestCase):
    def setUp(self):
        self.device = Device.objects.create(
            device_id="RTR-001",
            device_name="Branch Router",
            device_type="Router",
            ip_address="192.168.10.1",
            status="Online",
            location="Chennai",
        )

    def test_defaults_uniqueness_and_str(self):
        self.assertEqual(self.device.status, "Online")
        self.assertEqual(str(self.device), "RTR-001 - Branch Router")
        with self.assertRaises(Exception):
            Device.objects.create(
                device_id="RTR-001",
                device_name="Duplicate",
                device_type="Router",
                ip_address="192.168.10.2",
                location="Mumbai",
            )

    def test_admin_registration_configuration(self):
        self.assertIn("device_id", DeviceAdmin.list_display)
        self.assertIn("device_name", DeviceAdmin.search_fields)


class SeedCommandTest(TestCase):
    def test_seed_is_idempotent_and_preserves_existing_record(self):
        Device.objects.create(
            device_id="CUSTOM-001",
            device_name="Learner Device",
            device_type="Server",
            ip_address="10.0.0.1",
            status="Online",
            location="Chennai",
        )

        call_command("seed_devices")
        call_command("seed_devices")

        self.assertEqual(Device.objects.count(), 16)
        self.assertTrue(Device.objects.filter(device_id="CUSTOM-001").exists())
        self.assertEqual(Device.objects.filter(status="Online").count(), 12)
        self.assertEqual(Device.objects.filter(status="Offline").count(), 4)


class DashboardTest(TestCase):
    def setUp(self):
        Device.objects.create(device_id="RTR-001", device_name="Branch Router", device_type="Router", ip_address="192.168.10.1", status="Online", location="Chennai")
        Device.objects.create(device_id="SW-001", device_name="Core Switch", device_type="Switch", ip_address="192.168.10.2", status="Offline", location="Mumbai")

    def test_dashboard_counts(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_devices"], 2)
        self.assertEqual(response.context["online_devices"], 1)
        self.assertEqual(response.context["offline_devices"], 1)
        self.assertEqual(response.context["location_count"], 2)

    def test_inventory_search_and_filters(self):
        self.assertContains(self.client.get("/devices/?search=Router"), "Branch Router")
        self.assertContains(self.client.get("/devices/?status=Offline"), "Core Switch")
        self.assertContains(self.client.get("/devices/?device_type=Router"), "Branch Router")
        empty = self.client.get("/devices/?search=NoSuchDevice")
        self.assertContains(empty, "No devices match")
