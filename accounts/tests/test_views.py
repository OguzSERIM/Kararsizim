from django.test import TestCase
from django.urls import reverse

from accounts.models import User

PASSWORD = "Gizli-parola-123"


class RegisterViewTests(TestCase):
    def test_register_logs_user_in_and_redirects_home(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "email": "ayse@example.com",
                "username": "ayse",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
        )
        self.assertRedirects(response, "/")
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_logged_in_user_is_redirected_away_from_register(self):
        User.objects.create_user(email="a@x.com", username="ayse", password=PASSWORD)
        self.client.login(username="a@x.com", password=PASSWORD)
        response = self.client.get(reverse("accounts:register"))
        self.assertRedirects(response, "/", fetch_redirect_response=False)


class LoginViewTests(TestCase):
    def setUp(self):
        User.objects.create_user(email="ayse@example.com", username="ayse", password=PASSWORD)

    def test_login_is_case_insensitive_for_email(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "AYSE@Example.COM", "password": PASSWORD},
        )
        self.assertRedirects(response, "/")

    def test_wrong_password_and_unknown_email_show_same_message(self):
        wrong_password = self.client.post(
            reverse("accounts:login"),
            {"username": "ayse@example.com", "password": "yanlis-parola"},
        )
        unknown_email = self.client.post(
            reverse("accounts:login"),
            {"username": "yok@example.com", "password": "yanlis-parola"},
        )
        message = "E-posta veya parola hatalı."
        self.assertContains(wrong_password, message)
        self.assertContains(unknown_email, message)

    def test_external_next_is_ignored(self):
        response = self.client.post(
            reverse("accounts:login") + "?next=https://kotu-site.com",
            {"username": "ayse@example.com", "password": PASSWORD},
        )
        self.assertRedirects(response, "/")

    def test_protocol_relative_next_is_ignored(self):
        response = self.client.post(
            reverse("accounts:login") + "?next=//kotu-site.com",
            {"username": "ayse@example.com", "password": PASSWORD},
        )
        self.assertRedirects(response, "/")

    def test_internal_next_is_followed(self):
        response = self.client.post(
            reverse("accounts:login") + "?next=/yonetim/",
            {"username": "ayse@example.com", "password": PASSWORD},
        )
        self.assertRedirects(response, "/yonetim/", fetch_redirect_response=False)


class LogoutViewTests(TestCase):
    def setUp(self):
        User.objects.create_user(email="ayse@example.com", username="ayse", password=PASSWORD)
        self.client.login(username="ayse@example.com", password=PASSWORD)

    def test_logout_requires_post(self):
        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)

    def test_logout_post_logs_out(self):
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, "/", fetch_redirect_response=False)
        self.assertFalse(response.wsgi_request.user.is_authenticated)


class PrivacyAndNavTests(TestCase):
    def test_member_sees_username_and_no_email_in_pages(self):
        User.objects.create_user(email="gizli@example.com", username="ayse", password=PASSWORD)
        self.client.login(username="gizli@example.com", password=PASSWORD)
        response = self.client.get("/")
        self.assertContains(response, "@ayse")
        self.assertNotContains(response, "gizli@example.com")

    def test_guest_sees_login_and_register_links(self):
        response = self.client.get("/")
        self.assertContains(response, "Giriş yap")
        self.assertContains(response, "Kayıt ol")