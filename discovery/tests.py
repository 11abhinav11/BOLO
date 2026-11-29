from django.test import TestCase
from django.urls import reverse

from accounts.models import User, VendorProfile


class DiscoveryViewTests(TestCase):
    def test_discovery_page_is_public_and_loads_map_module(self):
        response = self.client.get(reverse('discovery:index'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers['Referrer-Policy'],
            'strict-origin-when-cross-origin',
        )
        self.assertContains(response, 'data-location-map')
        self.assertContains(response, 'data-radius-km="5"')
        self.assertContains(response, 'Use my location')
        self.assertContains(response, 'maps/map.js')

    def test_vendor_location_feed_only_returns_active_vendor_coordinates(self):
        vendor = User.objects.create_user(
            username='located-vendor',
            password='secure-password-123',
            role=User.Role.VENDOR,
        )
        VendorProfile.objects.create(user=vendor, latitude=12.5, longitude=77.6)

        inactive_vendor = User.objects.create_user(
            username='inactive-vendor',
            password='secure-password-123',
            role=User.Role.VENDOR,
            is_active=False,
        )
        VendorProfile.objects.create(
            user=inactive_vendor,
            latitude=12.6,
            longitude=77.7,
        )

        unlocated_vendor = User.objects.create_user(
            username='unlocated-vendor',
            password='secure-password-123',
            role=User.Role.VENDOR,
        )
        VendorProfile.objects.create(user=unlocated_vendor)

        customer = User.objects.create_user(
            username='customer-with-coordinates',
            password='secure-password-123',
        )
        VendorProfile.objects.create(user=customer, latitude=12.8, longitude=77.8)

        response = self.client.get(reverse('discovery:vendor-locations'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {'locations': [{'latitude': 12.5, 'longitude': 77.6}]},
        )

    def test_vendor_location_feed_excludes_invalid_coordinates(self):
        vendor = User.objects.create_user(
            username='invalid-location-vendor',
            password='secure-password-123',
            role=User.Role.VENDOR,
        )
        VendorProfile.objects.create(user=vendor, latitude=91, longitude=77.6)

        response = self.client.get(reverse('discovery:vendor-locations'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'locations': []})
