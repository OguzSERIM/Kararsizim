from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.utils import timezone

from accounts.models import User

from .models import Option, Poll, Vote

DAILY_POLL_LIMIT = 10


class AlreadyVoted(Exception):
    """Kişi bu ankete daha önce oy vermiş. İlk seçimi taşır."""

    def __init__(self, selected_option_id):
        super().__init__("already voted")
        self.selected_option_id = selected_option_id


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


def viewer_filter(user, visitor_id):
    """Bu ziyaretçinin oylarını seçen koşul: üye ise hesabı, değilse çerez kimliği."""
    if user is not None:
        return Q(user=user)
    return Q(visitor_id=visitor_id)


def cast_vote(poll, option, user, visitor_id):
    if option.poll_id != poll.pk:
        raise ValueError("Seçenek bu ankete ait değil.")
    try:
        with transaction.atomic():
            Vote.objects.create(
                poll=poll,
                option=option,
                user=user,
                visitor_id=None if user is not None else visitor_id,
            )
    except IntegrityError:
        # Veritabanı kısıtı tekrar oyunu yakaladı. İlk seçimi bul ve bildir.
        existing = Vote.objects.filter(poll=poll).filter(viewer_filter(user, visitor_id)).first()
        raise AlreadyVoted(existing.option_id if existing else None)


def transfer_guest_votes(visitor_id, user):
    """Misafirken verilen oyları hesaba taşır. Aynı ankette üye oyu varsa misafir oyu silinir."""
    guest_votes = Vote.objects.filter(visitor_id=visitor_id, user__isnull=True)
    for vote in guest_votes:
        try:
            with transaction.atomic():
                vote.user = user
                vote.visitor_id = None
                vote.save(update_fields=["user", "visitor_id"])
        except IntegrityError:
            Vote.objects.filter(pk=vote.pk).delete()


def _percents(counts):
    """Yüzdeleri en büyük kalan yöntemiyle tam sayıya yuvarlar; toplam her zaman 100 (oy varsa)."""
    total = sum(counts)
    if total == 0:
        return [0] * len(counts)
    raw = [count * 100 / total for count in counts]
    floors = [int(value) for value in raw]
    remaining = 100 - sum(floors)
    by_remainder = sorted(range(len(raw)), key=lambda i: raw[i] - floors[i], reverse=True)
    for index in by_remainder[:remaining]:
        floors[index] += 1
    return floors


def build_results(options, selected_option_id=None):
    """Seçenekleri oy sayısı ve yüzdeyle döndürür. Options, vote_count ile annotate edilmiş olmalı."""
    counts = [option.vote_count for option in options]
    percents = _percents(counts)
    return [
        {
            "id": option.pk,
            "text": option.text,
            "position": option.position,
            "votes": count,
            "percent": percent,
            "selected": option.pk == selected_option_id,
        }
        for option, count, percent in zip(options, counts, percents)
    ]


def prepare_poll(poll, user):
    """Şablon için görünüm bilgisini hazırlar. Poll ve seçenekler önceden yüklenmiş olmalı."""
    viewer_votes = poll.viewer_votes
    poll.my_vote_option_id = viewer_votes[0].option_id if viewer_votes else None
    poll.is_owner = user is not None and poll.author_id == user.pk
    poll.results = build_results(list(poll.options.all()), poll.my_vote_option_id)
    poll.total_votes = sum(option["votes"] for option in poll.results)
    return poll


def vote_payload(poll, selected_option_id):
    options = list(Option.objects.filter(poll=poll).annotate(vote_count=Count("votes")))
    results = build_results(options, selected_option_id)
    return {
        "poll_id": poll.pk,
        "total_votes": sum(option["votes"] for option in results),
        "selected_option_id": selected_option_id,
        "options": [
            {"id": option["id"], "votes": option["votes"], "percent": option["percent"]}
            for option in results
        ],
    }