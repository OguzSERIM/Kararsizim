from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from polls.admin import hide_polls, show_polls
from polls.models import Poll

from .helpers import make_poll, make_user


class SeedDemoTests(TestCase):
    @override_settings(DEBUG=False)
    def test_seed_refuses_to_run_outside_debug(self):
        with self.assertRaises(CommandError):
            call_command("seed_demo")
        self.assertFalse(Poll.objects.exists())

    @override_settings(DEBUG=True)
    def test_seed_creates_fifteen_polls_and_is_idempotent(self):
        call_command("seed_demo")
        self.assertEqual(Poll.objects.count(), 15)
        call_command("seed_demo")
        self.assertEqual(Poll.objects.count(), 15)


class AdminHideTests(TestCase):
    def test_hide_and_show_actions_toggle_visibility(self):
        poll = make_poll(make_user())
        hide_polls(None, None, Poll.objects.all())
        poll.refresh_from_db()
        self.assertTrue(poll.is_hidden)
        show_polls(None, None, Poll.objects.all())
        poll.refresh_from_db()
        self.assertFalse(poll.is_hidden)