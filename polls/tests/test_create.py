from django.test import TestCase
from django.urls import reverse

from polls.models import Option, Poll
from polls.services import DAILY_POLL_LIMIT

from .helpers import PASSWORD, age_poll, make_poll, make_user


class CreatePollTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        self.url = reverse("polls:create")

    def data(self, **overrides):
        data = {
            "question": "Bugün sinemaya mı gitsem, restorana mı?",
            "option_1": "Sinema",
            "option_2": "Restoran",
        }
        data.update(overrides)
        return data

    def test_guest_is_sent_to_login_then_back_to_form(self):
        self.client.logout()
        response = self.client.get(self.url)
        self.assertRedirects(response, f"/giris/?next={self.url}")

    def test_valid_poll_is_saved_with_trimmed_ordered_options(self):
        response = self.client.post(
            self.url,
            self.data(option_1="  Sinema  ", option_2="Restoran", option_3="Park"),
        )
        poll = Poll.objects.get()
        self.assertRedirects(response, poll.get_absolute_url())
        self.assertEqual(poll.author, self.user)
        texts = list(Option.objects.filter(poll=poll).values_list("position", "text"))
        self.assertEqual(texts, [(1, "Sinema"), (2, "Restoran"), (3, "Park")])

    def test_single_option_is_rejected(self):
        response = self.client.post(self.url, self.data(option_2=""))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Poll.objects.exists())

    def test_sixth_option_is_rejected_even_when_posted_directly(self):
        response = self.client.post(
            self.url,
            self.data(option_3="Park", option_4="Müze", option_5="Kafe", option_6="Pazar"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "En fazla 5 seçenek olabilir.")
        self.assertFalse(Poll.objects.exists())

    def test_duplicate_options_are_rejected_ignoring_case(self):
        response = self.client.post(self.url, self.data(option_2="sinema"))
        self.assertContains(response, "Aynı seçenek birden fazla kez yazılmış.")
        self.assertFalse(Poll.objects.exists())

    def test_question_length_limits(self):
        response = self.client.post(self.url, self.data(question="Ok"))
        self.assertContains(response, "Soru en az 5 karakter olmalı.")
        self.assertFalse(Poll.objects.exists())
        response = self.client.post(self.url, self.data(question="a" * 141))
        self.assertContains(response, "Soru en fazla 140 karakter olabilir.")
        self.assertFalse(Poll.objects.exists())

    def test_option_longer_than_60_is_rejected(self):
        response = self.client.post(self.url, self.data(option_1="a" * 61))
        self.assertContains(response, "Seçenek en fazla 60 karakter olabilir.")
        self.assertFalse(Poll.objects.exists())

    def test_validation_error_keeps_what_user_typed(self):
        response = self.client.post(
            self.url, self.data(question="Bugün sinemaya mı gitsem?", option_2="")
        )
        self.assertContains(response, "Bugün sinemaya mı gitsem?")
        self.assertContains(response, "Sinema")

    def test_daily_limit_blocks_eleventh_poll(self):
        for index in range(DAILY_POLL_LIMIT):
            poll = make_poll(self.user, question=f"Soru numarası {index}")
            age_poll(poll, minutes=1)
        response = self.client.post(self.url, self.data())
        self.assertContains(response, "Son 24 saatte en fazla 10 anket oluşturabilirsin.")
        self.assertEqual(Poll.objects.filter(author=self.user).count(), DAILY_POLL_LIMIT)

    def test_polls_older_than_24_hours_do_not_count(self):
        for index in range(DAILY_POLL_LIMIT):
            poll = make_poll(self.user, question=f"Eski soru numarası {index}")
            age_poll(poll, minutes=60 * 25)
        self.client.post(self.url, self.data())
        self.assertEqual(Poll.objects.filter(author=self.user).count(), DAILY_POLL_LIMIT + 1)