from django.test import TestCase
from django.urls import reverse

from accounts.models import User, VendorProfile

from .models import Product


class VendorSearchApiTests(TestCase):
    def setUp(self):
        self.vendor = User.objects.create_user(
            username='market-vendor',
            password='secure-password-123',
            role=User.Role.VENDOR,
        )
        self.profile = VendorProfile.objects.create(
            user=self.vendor,
            business_name='Green Market',
            latitude=12.5,
            longitude=77.6,
        )

    def test_public_search_returns_matching_products_grouped_by_vendor(self):
        Product.objects.create(
            vendor=self.profile,
            product_name='Organic Milk',
            price='₹60/litre',
        )
        Product.objects.create(
            vendor=self.profile,
            product_name='Milk Chocolate',
            price='₹25 each',
        )

        response = self.client.get(
            reverse('vendors:search'),
            {'product': 'mIlK'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                'vendors': [
                    {
                        'id': self.profile.pk,
                        'business_name': 'Green Market',
                        'latitude': 12.5,
                        'longitude': 77.6,
                        'products': [
                            {
                                'product_name': 'Milk Chocolate',
                                'price': '₹25 each',
                            },
                            {
                                'product_name': 'Organic Milk',
                                'price': '₹60/litre',
                            },
                        ],
                    }
                ]
            },
        )

    def test_search_requires_nonblank_product_query(self):
        response = self.client.get(reverse('vendors:search'), {'product': '  '})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {'error': 'The product query parameter is required.'},
        )

    def test_search_excludes_inactive_vendors(self):
        Product.objects.create(
            vendor=self.profile,
            product_name='Apples',
            price='₹100/kg',
        )
        inactive_user = User.objects.create_user(
            username='inactive-market',
            password='secure-password-123',
            role=User.Role.VENDOR,
            is_active=False,
        )
        inactive_profile = VendorProfile.objects.create(
            user=inactive_user,
            business_name='Inactive Market',
        )
        Product.objects.create(
            vendor=inactive_profile,
            product_name='Apples',
            price='₹90/kg',
        )

        response = self.client.get(
            reverse('vendors:search'),
            {'product': 'apple'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                'vendors': [
                    {
                        'id': self.profile.pk,
                        'business_name': 'Green Market',
                        'latitude': 12.5,
                        'longitude': 77.6,
                        'products': [
                            {'product_name': 'Apples', 'price': '₹100/kg'},
                        ],
                    }
                ]
            },
        )

    def test_search_without_matches_returns_empty_vendor_list(self):
        response = self.client.get(
            reverse('vendors:search'),
            {'product': 'not stocked'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'vendors': []})
