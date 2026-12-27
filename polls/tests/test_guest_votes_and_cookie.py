from django.test import TestCase
from django.urls import reverse

from polls.models import Vote

from .helpers import PASSWORD, make_poll, make_user


class VisitorCookieTests(TestCase):
    def test_first_visit_sets_signed_httponly_lax_cookie(self):
        response = self.client.get("/")
        cookie = response.cookies["visitor_id"]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")
        self.assertIn(":", cookie.value)  # imzalı değer: "değer:imza"

    def test_tampered_cookie_is_replaced(self):
        self.client.cookies["visitor_id"] = "bozulmus-deger"
        response = self.client.get("/")
        self.assertIn("visitor_id", response.cookies)
        self.assertNotEqual(response.cookies["visitor_id"].value, "bozulmus-deger")

    def test_valid_cookie_is_not_reissued(self):
        self.client.get("/")
        response = self.client.get("/")
        self.assertNotIn("visitor_id", response.cookies)


class GuestVoteTransferTests(TestCase):
    def setUp(self):
        self.author = make_user(1)
        self.first = make_poll(self.author, question="Birinci anket sorusu", options=("A", "B"))
        self.second = make_poll(self.author, question="İkinci anket sorusu", options=("A", "B"))
        self.account = make_user(2)  # kullanici2@example.com

    def login(self):
        return self.client.post(
            reverse("accounts:login"),
            {"username": "kullanici2@example.com", "password": PASSWORD},
        )

    def test_guest_votes_move_to_account_after_login(self):
        self.client.get("/")
        option = self.first.options.first()
        self.client.post(
            reverse("polls:vote", args=[self.first.pk]),
            {"option_id": option.pk},
            HTTP_ACCEPT="application/json",
        )
        self.login()
        vote = Vote.objects.get(poll=self.first)
        self.assertEqual(vote.user, self.account)
        self.assertIsNone(vote.visitor_id)

    def test_conflict_keeps_the_members_vote_and_moves_the_rest(self):
        a_options = list(self.first.options.order_by("position"))
        Vote.objects.create(poll=self.first, option=a_options[0], user=self.account)

        self.client.get("/")
        self.client.post(
            reverse("polls:vote", args=[self.first.pk]),
            {"option_id": a_options[1].pk},
            HTTP_ACCEPT="application/json",
        )
        self.client.post(
            reverse("polls:vote", args=[self.second.pk]),
            {"option_id": self.second.options.first().pk},
            HTTP_ACCEPT="application/json",
        )
        self.login()

        self.assertEqual(Vote.objects.filter(poll=self.first).count(), 1)
        self.assertEqual(Vote.objects.get(poll=self.first).option_id, a_options[0].pk)
        second_vote = Vote.objects.get(poll=self.second)
        self.assertEqual(second_vote.user, self.account)