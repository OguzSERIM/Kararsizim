from django.core.exceptions import ValidationError
from django.test import TestCase

from accounts.forms import RegisterForm
from accounts.models import User
from accounts.validators import validate_username

PASSWORD = "Gizli-parola-123"


class UsernameRulesTests(TestCase):
    def test_valid_usernames_pass(self):
        for value in ["ayse", "Ayse_99", "abc", "a" * 20]:
            with self.subTest(value=value):
                validate_username(value)

    def test_invalid_usernames_are_rejected(self):
        for value in ["ab", "a" * 21, "ay se", "ayşe", "İsmail", "ali-veli", ""]:
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    validate_username(value)

    def test_reserved_usernames_are_rejected_in_any_case(self):
        for value in ["admin", "Admin", "YONETICI", "destek", "misafir"]:
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    validate_username(value)


class RegisterFormTests(TestCase):
    def form(self, **overrides):
        data = {
            "email": "ayse@example.com",
            "username": "Ayse",
            "password1": PASSWORD,
            "password2": PASSWORD,
        }
        data.update(overrides)
        return RegisterForm(data=data)

    def test_username_and_email_are_stored_lowercase(self):
        form = self.form(email="A@X.com", username="Ayse")
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.username, "ayse")
        self.assertEqual(user.email, "a@x.com")

    def test_username_taken_in_different_case_is_rejected(self):
        User.objects.create_user(email="x@example.com", username="ayse", password=PASSWORD)
        form = self.form(username="AYSE", email="yeni@example.com")
        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)

    def test_email_taken_in_different_case_is_rejected(self):
        User.objects.create_user(email="a@x.com", username="ayse", password=PASSWORD)
        form = self.form(email="A@X.com", username="baska")
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_password_mismatch_is_rejected(self):
        form = self.form(password2="Baska-parola-456")
        self.assertFalse(form.is_valid())
        self.assertIn("password2", form.errors)

    def test_weak_password_is_rejected(self):
        form = self.form(password1="123", password2="123")
        self.assertFalse(form.is_valid())
        self.assertIn("password1", form.errors)