from django.conf import settings
from django.db import models
from django.core.validators import MaxLengthValidator


class Profile(models.Model):
    ROLE_CHOICES = [
        ("reader", "Lector"),
        ("writer", "Escritor"),
        ("admin", "Administrador"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account_profile",
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default="reader",
    )

    alias = models.CharField(
        "Alias público",
        max_length=80,
        blank=True,
    )

    bio = models.TextField(
        "Biografía",
        blank=True,
        validators=[MaxLengthValidator(299)],
    )

    avatar = models.ImageField(
        "Avatar",
        upload_to="avatars/",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.user.username} — {self.get_role_display()}"

    @property
    def public_name(self):
        return self.alias.strip() or self.user.get_full_name() or self.user.username