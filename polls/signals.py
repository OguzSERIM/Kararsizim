from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from . import services


@receiver(user_logged_in)
def move_guest_votes_to_account(sender, request, user, **kwargs):
    visitor_id = getattr(request, "visitor_id", None)
    if visitor_id is not None:
        services.transfer_guest_votes(visitor_id, user)