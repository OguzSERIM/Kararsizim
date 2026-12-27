from datetime import timedelta

from django.utils import timezone

from accounts.models import User
from polls.models import Option, Poll

PASSWORD = "Gizli-parola-123"


def make_user(number=1):
    return User.objects.create_user(
        email=f"kullanici{number}@example.com",
        username=f"kullanici{number}",
        password=PASSWORD,
    )


def make_poll(author, question="Bugün sinemaya mı gitsem?", hidden=False, options=("Sinema", "Restoran")):
    poll = Poll.objects.create(author=author, question=question, is_hidden=hidden)
    Option.objects.bulk_create(
        Option(poll=poll, text=text, position=position)
        for position, text in enumerate(options, start=1)
    )
    return poll


def age_poll(poll, minutes):
    Poll.objects.filter(pk=poll.pk).update(created_at=timezone.now() - timedelta(minutes=minutes))