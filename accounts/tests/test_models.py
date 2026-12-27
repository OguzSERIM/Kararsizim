from django.test import TestCase

from accounts.models import User


class UserModelTests(TestCase):
    def test_str_returns_username_not_email(self):
        user = User.objects.create_user(
            email="ayse@example.com", username="ayse", password="Gizli-parola-123"
        )
        self.assertEqual(str(user), "ayse")

    def test_email_is_stored_lowercase(self):
        user = User.objects.create_user(
            email="A@X.com", username="ayse", password="Gizli-parola-123"
        )
        self.assertEqual(user.email, "a@x.com")