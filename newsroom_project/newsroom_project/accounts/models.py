from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    ROLE_CHOICES = [
        ("reader", "Lector"),
        ("writer", "Escritor"),
        ("editor", "Editor"),
        ("admin", "Administrador"),
    ]

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="account_profile"
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="reader")
    avatar = models.ImageField("Fotografía", upload_to="avatars/", blank=True, null=True)
    alias = models.CharField("Nombre público", max_length=80, blank=True)
    bio = models.TextField("Biografía", blank=True)

    def __str__(self):
        return f"{self.user.username} — {self.get_role_display()}"
