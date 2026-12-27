import json

from django.test import TestCase
from django.urls import reverse

from polls import services
from polls.models import Option, Poll, Vote

from .helpers import PASSWORD, make_poll, make_user


def vote_url(poll):
    return reverse("polls:vote", args=[poll.pk])


class VoteRulesTests(TestCase):
    def setUp(self):
        self.author = make_user(1)
        self.poll = make_poll(self.author, options=("Sinema", "Restoran", "Park"))
        self.options = list(self.poll.options.order_by("position"))

    def post_json(self, poll, option_id):
        return self.client.post(
            vote_url(poll),
            {"option_id": option_id},
            HTTP_ACCEPT="application/json",
        )

    def test_guest_votes_once_and_second_vote_returns_409_with_first_choice(self):
        first = self.post_json(self.poll, self.options[0].pk)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["selected_option_id"], self.options[0].pk)

        second = self.post_json(self.poll, self.options[1].pk)
        self.assertEqual(second.status_code, 409)
        self.assertEqual(second.json()["selected_option_id"], self.options[0].pk)
        self.assertEqual(Vote.objects.filter(poll=self.poll).count(), 1)

    def test_member_votes_once(self):
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        self.assertEqual(self.post_json(self.poll, self.options[0].pk).status_code, 200)
        self.assertEqual(self.post_json(self.poll, self.options[2].pk).status_code, 409)
        self.assertEqual(Vote.objects.filter(poll=self.poll, user__isnull=False).count(), 1)

    def test_option_from_another_poll_is_rejected(self):
        other = make_poll(self.author, question="Başka bir anket sorusu", options=("A", "B"))
        foreign = other.options.first()
        response = self.post_json(self.poll, foreign.pk)
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())
        self.assertFalse(Vote.objects.exists())

    def test_non_numeric_option_is_rejected(self):
        response = self.client.post(
            vote_url(self.poll), {"option_id": "abc"}, HTTP_ACCEPT="application/json"
        )
        self.assertEqual(response.status_code, 400)

    def test_hidden_poll_cannot_be_voted_on(self):
        hidden = make_poll(self.author, question="Gizli anket sorusu", hidden=True, options=("A", "B"))
        response = self.post_json(hidden, hidden.options.first().pk)
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Vote.objects.exists())

    def test_form_post_without_javascript_redirects_to_detail(self):
        response = self.client.post(vote_url(self.poll), {"option_id": self.options[1].pk})
        self.assertRedirects(response, self.poll.get_absolute_url())
        self.assertEqual(Vote.objects.get().option_id, self.options[1].pk)

    def test_owner_can_vote_on_own_poll(self):
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        self.assertEqual(self.post_json(self.poll, self.options[0].pk).status_code, 200)

    def test_get_is_not_allowed_on_vote_endpoint(self):
        self.assertEqual(self.client.get(vote_url(self.poll)).status_code, 405)


class ResultVisibilityTests(TestCase):
    def setUp(self):
        self.author = make_user(1)
        self.voter = make_user(2)
        self.poll = make_poll(self.author, options=("Sinema", "Restoran"))
        self.options = list(self.poll.options.order_by("position"))
        Vote.objects.create(poll=self.poll, option=self.options[0], user=self.voter)

    def test_guest_sees_no_counts_before_voting(self):
        response = self.client.get(self.poll.get_absolute_url())
        self.assertContains(response, "1 oy")
        self.assertNotContains(response, "option-bar")
        self.assertNotContains(response, "option-bar-value")
        self.assertNotContains(response, "owner-stats")

    def test_results_shown_after_voting(self):
        self.client.post(vote_url(self.poll), {"option_id": self.options[1].pk})
        response = self.client.get(self.poll.get_absolute_url())
        self.assertContains(response, "option-bar")
        self.assertContains(response, "50%")

    def test_owner_sees_stats_before_voting(self):
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        response = self.client.get(self.poll.get_absolute_url())
        self.assertContains(response, "owner-stats")
        self.assertContains(response, "Sinema: 1 oy (%100)")

    def test_zero_votes_render_without_error(self):
        empty = make_poll(self.author, question="Henüz kimse oy vermedi", options=("A", "B"))
        response = self.client.get(empty.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "0 oy")


class PercentageTests(TestCase):
    def test_three_equal_votes_sum_to_100(self):
        percents = services._percents([1, 1, 1])
        self.assertEqual(sum(percents), 100)
        self.assertEqual(sorted(percents), [33, 33, 34])

    def test_zero_votes_give_zero_percent_without_error(self):
        self.assertEqual(services._percents([0, 0]), [0, 0])

    def test_uneven_split_sums_to_100(self):
        self.assertEqual(services._percents([2, 1]), [67, 33])
        self.assertEqual(sum(services._percents([7, 5, 3, 1])), 100)

    def test_payload_percentages_add_up(self):
        author = make_user(1)
        poll = make_poll(author, options=("A", "B", "C"))
        options = list(poll.options.order_by("position"))
        for number, option in zip(range(2, 5), options):
            Vote.objects.create(poll=poll, option=option, user=make_user(number))
        payload = services.vote_payload(poll, None)
        self.assertEqual(payload["total_votes"], 3)
        self.assertEqual(sum(option["percent"] for option in payload["options"]), 100)


class PopularSortTests(TestCase):
    def test_most_voted_poll_comes_first(self):
        author = make_user(1)
        quiet = make_poll(author, question="Az oy alan anket sorusu", options=("A", "B"))
        busy = make_poll(author, question="Çok oy alan anket sorusu", options=("A", "B"))
        option = busy.options.first()
        Vote.objects.create(poll=busy, option=option, user=make_user(2))
        Vote.objects.create(poll=busy, option=option, user=make_user(3))
        response = self.client.get(reverse("polls:home"), {"sirala": "populer"})
        polls = list(response.context["page_obj"].object_list)
        self.assertEqual(polls[0].pk, busy.pk)
        self.assertEqual(polls[1].pk, quiet.pk)