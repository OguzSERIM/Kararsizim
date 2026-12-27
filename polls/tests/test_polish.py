from django.test import TestCase
from django.urls import reverse

from polls.models import Poll

from .helpers import PASSWORD, make_poll, make_user


class ErrorPageTests(TestCase):
    def test_unknown_page_shows_turkish_404(self):
        response = self.client.get("/bu-sayfa-yok/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Bu sayfayı bulamadık.", status_code=404)
        self.assertNotContains(response, "Traceback", status_code=404)


class SharingTests(TestCase):
    def test_detail_has_open_graph_title_without_results(self):
        poll = make_poll(make_user(1), question="Bugün sinemaya mı gitsem?")
        response = self.client.get(poll.get_absolute_url())
        self.assertContains(response, 'property="og:title" content="Bugün sinemaya mı gitsem? · Kararsızım"')
        self.assertContains(response, 'property="og:site_name" content="Kararsızım"')
        self.assertContains(response, 'data-copy-link hidden')

    def test_og_description_never_contains_results(self):
        poll = make_poll(make_user(1))
        response = self.client.get(poll.get_absolute_url())
        self.assertNotContains(response, "og:description\" content=\"%")
        self.assertNotContains(response, "% oy")


class FlashAndBusyStateTests(TestCase):
    def test_poll_creation_shows_success_message(self):
        make_user(1)
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        response = self.client.post(
            reverse("polls:create"),
            {"question": "Akşam yemeğinde ne yiyelim?", "option_1": "Makarna", "option_2": "Pizza"},
            follow=True,
        )
        self.assertContains(response, "Anketin yayında. Şimdi paylaş!")
        self.assertEqual(Poll.objects.count(), 1)

    def test_forms_have_busy_state_hook(self):
        self.assertContains(self.client.get(reverse("accounts:login")), "js-busy")
        self.assertContains(self.client.get(reverse("accounts:register")), "js-busy")

    def test_register_shows_welcome_message(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "email": "yeni@example.com",
                "username": "yeni",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
            follow=True,
        )
        self.assertContains(response, "Hoş geldin, @yeni!")