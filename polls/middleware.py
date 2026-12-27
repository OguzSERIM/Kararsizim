import uuid

from django.conf import settings

VISITOR_COOKIE = "visitor_id"
VISITOR_COOKIE_MAX_AGE = 365 * 24 * 60 * 60  # 1 yıl


def _read_visitor_id(request):
    # Çerez yoksa ya da imzası geçersizse None döner.
    value = request.get_signed_cookie(VISITOR_COOKIE, default=None)
    if not value:
        return None
    try:
        return uuid.UUID(value)
    except ValueError:
        return None


class VisitorCookieMiddleware:
    """Her ziyaretçiye rastgele, imzalı bir kimlik verir (misafir oyları için)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        visitor_id = _read_visitor_id(request)
        issue_cookie = visitor_id is None
        if issue_cookie:
            visitor_id = uuid.uuid4()
        request.visitor_id = visitor_id

        response = self.get_response(request)

        if issue_cookie:
            response.set_signed_cookie(
                VISITOR_COOKIE,
                str(visitor_id),
                max_age=VISITOR_COOKIE_MAX_AGE,
                httponly=True,
                samesite="Lax",
                secure=not settings.DEBUG,
            )
        return response