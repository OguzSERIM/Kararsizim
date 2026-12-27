import re

from django.core.exceptions import ValidationError

# Kullanıcı adı yalnızca ASCII harf, rakam ve alt çizgiden oluşur.
# Türkçe İ/ı dönüşüm sorunlarını engellemek için büyük/küçük harf
# dönüşümünden önce tam eşleşme (fullmatch) ile doğrulanır.
USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_]{3,20}")

RESERVED_USERNAMES = frozenset(
    {"admin", "yonetici", "moderator", "kararsizim", "destek", "misafir"}
)


def validate_username(value):
    if not USERNAME_PATTERN.fullmatch(value or ""):
        raise ValidationError(
            "Kullanıcı adı 3-20 karakter olmalı ve yalnızca harf, rakam ve alt çizgi içermeli."
        )
    if value.lower() in RESERVED_USERNAMES:
        raise ValidationError("Bu kullanıcı adı kullanılamaz. Başka bir tane dene.")