
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse


class RegistrationTests(TestCase):

    def setUp(self):
        self.register_url = reverse("register")
        self.valid_data = {
            "username": "rahul_test",
            "first_name": "Rahul",
            "last_name": "Kumar",
            "email": "rahul.test@example.com",
            "password1": "StrongTestPass!9284",
            "password2": "StrongTestPass!9284",
        }

    def test_valid_registration(self):
        response = self.client.post(
            self.register_url, self.valid_data
        )

        self.assertRedirects(
            response, reverse("home"),
            fetch_redirect_response=False
        )

        self.assertTrue(
            User.objects.filter(username="rahul_test").exists()
        )

    def test_duplicate_email_is_rejected(self):
        User.objects.create_user(
            username="existing_user",
            email="rahul.test@example.com",
            password="AnotherStrongPass!9284"
        )

        data = self.valid_data.copy()
        data["username"] = "rahul_test2"

        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="rahul_test2").exists()
        )

    def test_invalid_email_is_rejected(self):
        data = self.valid_data.copy()
        data["email"] = "invalid-email"

        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="rahul_test").exists()
        )

    def test_password_mismatch_is_rejected(self):
        data = self.valid_data.copy()
        data["password2"] = "DifferentPassword!9284"

        response = self.client.post(self.register_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="rahul_test").exists()
        )


class LoginTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="rahul",
            password="StrongTestPass!9284"
        )
        self.login_url = reverse("login")

    def test_login_with_correct_credentials(self):
        response = self.client.post(self.login_url, {
            "username": "rahul",
            "password": "StrongTestPass!9284"
        })

        self.assertRedirects(
            response, reverse("home"),
            fetch_redirect_response=False
        )

        self.assertTrue(
            "_auth_user_id" in self.client.session
        )

    def test_login_with_wrong_password(self):
        response = self.client.post(self.login_url, {
            "username": "rahul",
            "password": "WrongPassword123!"
        })

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    def test_login_with_nonexistent_username(self):
        response = self.client.post(self.login_url, {
            "username": "unknown_user",
            "password": "StrongTestPass!9284"
        })

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            "_auth_user_id", self.client.session
        )


class AccountAccessTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="rahul",
            password="StrongTestPass!9284"
        )

    def test_logout_works_with_post(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("logout"))

        self.assertRedirects(
            response, reverse("home"),
            fetch_redirect_response=False
        )

        self.assertNotIn(
            "_auth_user_id", self.client.session
        )

    def test_anonymous_user_cannot_access_profile(self):
        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)
