from django.conf import settings
from django.db import models
from django.utils.text import slugify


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
