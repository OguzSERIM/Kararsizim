from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models
from django.db.models import Q
from django.urls import reverse


class Poll(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="polls",
    )
    question = models.CharField(max_length=140, validators=[MinLengthValidator(5)])
    is_hidden = models.BooleanField(
        default=False,
        help_text="Yöneticinin uygunsuz içeriği gizlemesi için.",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "anket"
        verbose_name_plural = "anketler"

    def __str__(self):
        return self.question

    def get_absolute_url(self):
        return reverse("polls:detail", kwargs={"pk": self.pk})


class Option(models.Model):
    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name="options",
    )
    text = models.CharField(max_length=60)
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["position"]
        verbose_name = "seçenek"
        verbose_name_plural = "seçenekler"
        constraints = [
            models.UniqueConstraint(
                fields=["poll", "position"], name="unique_option_position_per_poll"
            ),
            models.CheckConstraint(
                condition=Q(position__gte=1, position__lte=5),
                name="option_position_between_1_and_5",
            ),
        ]

    def __str__(self):
        return self.text