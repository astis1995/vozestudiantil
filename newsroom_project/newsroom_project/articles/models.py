from django.conf import settings
from django.db import models
from django.utils.text import slugify
from pathlib import Path


def article_ad_upload_to(instance, filename):
    """Store each article advertisement in its own ID-based directory."""
    if not instance.pk:
        raise ValueError("El artículo debe guardarse antes de cargar su publicidad.")
    return f"ads/articles/{instance.pk}/{Path(filename).name}"


class Article(models.Model):
    STATUS_CHOICES = [
        ("in_progress", "En proceso"),
        ("ready", "Listo para revisión"),
        ("published", "Publicado"),
    ]
    CATEGORY_CHOICES = [
        ("Nacional", "Nacional"), ("Internacional", "Internacional"),
        ("Política", "Política"), ("Economía", "Economía"),
        ("Cultura", "Cultura"), ("Ciencia", "Ciencia"),
        ("Tecnología", "Tecnología"), ("Opinión", "Opinión"),
    ]
    title = models.CharField("Título", max_length=220)
    slug = models.SlugField(max_length=240, unique=True, blank=True)
    subtitle = models.CharField("Bajada", max_length=320, blank=True)
    category = models.CharField("Sección", max_length=30, choices=CATEGORY_CHOICES, default="Nacional")
    cover = models.ImageField("Imagen de portada", upload_to="covers/", blank=True, null=True)
    ad_image = models.ImageField("Imagen publicitaria", upload_to=article_ad_upload_to, blank=True, null=True)
    ad_url = models.CharField(
        "Enlace del anuncio (URL o slug interno)", max_length=500, blank=True,
        help_text="Opcional. Ejemplos: https://sitio.com o donaciones",
    )
    body = models.TextField("Contenido", help_text="Escribe el texto del artículo. Separa los párrafos con una línea en blanco.")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="articles")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="in_progress")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)
    is_featured = models.BooleanField("Mostrar en portada", default=False)
    is_archived = models.BooleanField("Artículo archivado", default=False)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:220] or "articulo"
            candidate, n = base, 2
            while Article.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate, n = f"{base}-{n}", n + 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class DonationPage(models.Model):
    """Editable public donation page; the application uses the singleton pk=1."""
    title = models.CharField("Título", max_length=160, default="Donaciones")
    body = models.TextField(
        "Contenido",
        default=(
            "¿Deseas apoyar el proyecto Voz Estudiantil?\n\n"
            "Apóyanos enviando un SINPE Móvil al número 8888-8888, "
            "con la descripción donacion-voz-estudiantil."
        ),
    )
    updated_at = models.DateTimeField("Última actualización", auto_now=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="updated_donation_pages",
        verbose_name="Actualizado por",
    )

    class Meta:
        verbose_name = "Página de donaciones"
        verbose_name_plural = "Página de donaciones"

    def __str__(self):
        return self.title
