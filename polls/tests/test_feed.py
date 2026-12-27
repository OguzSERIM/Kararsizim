from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from .helpers import PASSWORD, age_poll, make_poll, make_user


class FeedTests(TestCase):
    def test_hidden_poll_is_not_shown_in_feed(self):
        author = make_user()
        make_poll(author, question="Herkese açık soru")
        make_poll(author, question="Gizlenmiş soru", hidden=True)
        response = self.client.get(reverse("polls:home"))
        self.assertContains(response, "Herkese açık soru")
        self.assertNotContains(response, "Gizlenmiş soru")

    def test_feed_shows_twelve_polls_per_page(self):
        author = make_user()
        for index in range(13):
            poll = make_poll(author, question=f"Soru numarası {index:02d}")
            age_poll(poll, minutes=index)
        response = self.client.get(reverse("polls:home"))
        self.assertEqual(len(response.context["page_obj"].object_list), 12)
        second = self.client.get(reverse("polls:home"), {"sayfa": 2})
        self.assertEqual(len(second.context["page_obj"].object_list), 1)

    def test_newest_poll_comes_first(self):
        author = make_user()
        older = make_poll(author, question="Eski soru burada")
        age_poll(older, minutes=30)
        make_poll(author, question="Yeni soru burada")
        response = self.client.get(reverse("polls:home"))
        polls = list(response.context["page_obj"].object_list)
        self.assertEqual(polls[0].question, "Yeni soru burada")

    def test_query_count_does_not_grow_with_poll_count(self):
        author = make_user()
        make_poll(author)
        with CaptureQueriesContext(connection) as small:
            self.client.get(reverse("polls:home"))
        for index in range(11):
            make_poll(author, question=f"Ek soru numarası {index}")
        with CaptureQueriesContext(connection) as large:
            self.client.get(reverse("polls:home"))
        self.assertEqual(len(small), len(large))

    def test_email_never_appears_on_public_pages(self):
        author = make_user()
        make_poll(author)
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        for url in [reverse("polls:home"), reverse("polls:my_polls")]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertNotContains(response, "kullanici1@example.com")