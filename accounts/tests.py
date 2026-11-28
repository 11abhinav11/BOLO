from django.test import TestCase
from django.urls import reverse

from .models import User, VendorProfile


class LoginViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="bolo-customer",
            phone_number="+15551234567",
            password="secure-password-123",
        )

    def test_login_page_renders_phone_and_password_fields(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="phone_number"')
        self.assertContains(response, 'name="password"')

    def test_user_can_sign_in_with_phone_number_and_password(self):
        response = self.client.post(
            reverse("login"),
            {
                "phone_number": self.user.phone_number,
                "password": "secure-password-123",
            },
        )

        self.assertRedirects(response, reverse("login"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_invalid_password_shows_generic_error(self):
        response = self.client.post(
            reverse("login"),
            {
                "phone_number": self.user.phone_number,
                "password": "incorrect-password",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "combination")
        self.assertNotIn("_auth_user_id", self.client.session)


class VendorRegistrationViewTests(TestCase):
    def test_registration_creates_vendor_profile_and_signs_user_in(self):
        response = self.client.post(
            reverse("vendor-register"),
            {
                "business_name": "Corner Market",
                "phone_number": "+15559876543",
                "password": "secure-vendor-password-123",
                "password_confirmation": "secure-vendor-password-123",
            },
        )

        self.assertRedirects(response, reverse("login"))
        user = User.objects.get(phone_number="+15559876543")
        self.assertEqual(user.role, User.Role.VENDOR)
        self.assertEqual(user.vendor_profile.business_name, "Corner Market")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_phone_number_is_rejected(self):
        User.objects.create_user(
            username="existing-vendor",
            phone_number="+15559876543",
            password="secure-password-123",
        )

        response = self.client.post(
            reverse("vendor-register"),
            {
                "business_name": "Corner Market",
                "phone_number": "+15559876543",
                "password": "secure-vendor-password-123",
                "password_confirmation": "secure-vendor-password-123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(VendorProfile.objects.count(), 0)

    def test_mismatched_passwords_do_not_create_account(self):
        response = self.client.post(
            reverse("vendor-register"),
            {
                "business_name": "Corner Market",
                "phone_number": "+15559876543",
                "password": "secure-vendor-password-123",
                "password_confirmation": "different-password-123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "passwords do not match")
        self.assertFalse(User.objects.filter(phone_number="+15559876543").exists())
