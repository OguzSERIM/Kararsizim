from django.test import TestCase
from django.urls import reverse

from polls.models import Poll

from .helpers import PASSWORD, make_poll, make_user


class DetailTests(TestCase):
    def test_visible_poll_detail_is_shown_to_guests(self):
        poll = make_poll(make_user(), question="Görünen soru")
        response = self.client.get(reverse("polls:detail", args=[poll.pk]))
        self.assertContains(response, "Görünen soru")

    def test_hidden_poll_detail_is_404_for_everyone(self):
        author = make_user()
        poll = make_poll(author, hidden=True)
        self.assertEqual(self.client.get(reverse("polls:detail", args=[poll.pk])).status_code, 404)
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        self.assertEqual(self.client.get(reverse("polls:detail", args=[poll.pk])).status_code, 404)


class DeleteTests(TestCase):
    def setUp(self):
        self.owner = make_user(1)
        self.other = make_user(2)
        self.poll = make_poll(self.owner)

    def delete_url(self, poll=None):
        return reverse("polls:delete", args=[(poll or self.poll).pk])

    def test_guest_is_sent_to_login(self):
        response = self.client.post(self.delete_url())
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith("/giris/"))
        self.assertTrue(Poll.objects.filter(pk=self.poll.pk).exists())

    def test_other_user_gets_404_and_poll_remains(self):
        self.client.login(username="kullanici2@example.com", password=PASSWORD)
        response = self.client.post(self.delete_url())
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Poll.objects.filter(pk=self.poll.pk).exists())

    def test_owner_can_delete_own_poll(self):
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        response = self.client.post(self.delete_url())
        self.assertRedirects(response, reverse("polls:my_polls"))
        self.assertFalse(Poll.objects.filter(pk=self.poll.pk).exists())

    def test_owner_confirmation_page_loads_on_get(self):
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        response = self.client.get(self.delete_url())
        self.assertContains(response, "Anketi silmek istiyor musun?")

    def test_hidden_poll_cannot_be_deleted_by_owner(self):
        hidden = make_poll(self.owner, question="Gizli anket sorusu", hidden=True)
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        self.assertEqual(self.client.post(self.delete_url(hidden)).status_code, 404)
        self.assertTrue(Poll.objects.filter(pk=hidden.pk).exists())


class MyPollsTests(TestCase):
    def test_my_polls_lists_only_own_visible_polls(self):
        owner = make_user(1)
        other = make_user(2)
        make_poll(owner, question="Benim anketim")
        make_poll(other, question="Başkasının anketi")
        make_poll(owner, question="Benim gizli anketim", hidden=True)
        self.client.login(username="kullanici1@example.com", password=PASSWORD)
        response = self.client.get(reverse("polls:my_polls"))
        self.assertContains(response, "Benim anketim")
        self.assertNotContains(response, "Başkasının anketi")
        self.assertNotContains(response, "Benim gizli anketim")

    def test_my_polls_requires_login(self):
        response = self.client.get(reverse("polls:my_polls"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith("/giris/"))