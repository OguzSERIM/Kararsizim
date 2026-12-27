from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from .validators import validate_username


class UserManager(BaseUserManager):
    """E-posta ile giriş yapan kullanıcılar için yönetici."""

    use_in_migrations = True

    def _create_user(self, email, username, password, **extra_fields):
        if not email:
            raise ValueError("E-posta adresi zorunludur.")
        if not username:
            raise ValueError("Kullanıcı adı zorunludur.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, username, password, **extra_fields)

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Süper kullanıcı is_staff=True olmalıdır.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Süper kullanıcı is_superuser=True olmalıdır.")
        return self._create_user(email, username, password, **extra_fields)


class User(AbstractUser):
    # Anketlerde yalnızca kullanıcı adı görünür. E-posta hiçbir herkese açık
    # yerde gösterilmez (bkz. KARARSIZIM.md, Bölüm 2.1).
    email = models.EmailField("e-posta", unique=True)
    username = models.CharField(
        "kullanıcı adı",
        max_length=20,
        unique=True,
        validators=[validate_username],
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    objects = UserManager()

    class Meta:
        verbose_name = "kullanıcı"
        verbose_name_plural = "kullanıcılar"

    def save(self, *args, **kwargs):
        # Kayıtlar her zaman küçük harfle tutulur (admin dahil).
        self.email = self.email.lower()
        self.username = self.username.lower()
        super().save(*args, **kwargs)

    def __str__(self):
        # Varsayılan davranış e-postayı döndürür. Şablonda {{ user }} yazıldığında
        # e-postanın sızmaması için kullanıcı adı döndürülür.
        return self.username
