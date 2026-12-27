from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import User

from .models import Option, Poll

DAILY_POLL_LIMIT = 10


def create_poll(author, question, option_texts):
    """Anketi ve seçeneklerini tek işlemde kaydeder. Günlük sınırı uygular."""
    with transaction.atomic():
        # Aynı kullanıcının eşzamanlı isteklerini sıraya koyar; sınır aşılamaz.
        User.objects.select_for_update().get(pk=author.pk)

        since = timezone.now() - timedelta(hours=24)
        recent_count = Poll.objects.filter(author=author, created_at__gte=since).count()
        if recent_count >= DAILY_POLL_LIMIT:
            raise ValidationError(
                "Son 24 saatte en fazla 10 anket oluşturabilirsin. Biraz sonra tekrar dene."
            )

        poll = Poll.objects.create(author=author, question=question)
        Option.objects.bulk_create(
            Option(poll=poll, text=text, position=position)
            for position, text in enumerate(option_texts, start=1)
        )
    return poll