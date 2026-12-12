# Generated for article advertisements and the editable donation page.
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def create_default_donation_page(apps, schema_editor):
    DonationPage = apps.get_model("articles", "DonationPage")
    DonationPage.objects.get_or_create(
        pk=1,
        defaults={
            "title": "Donaciones",
            "body": (
                "¿Deseas apoyar el proyecto Voz Estudiantil?\n\n"
                "Apóyanos enviando un SINPE Móvil al número 8888-8888, "
                "con la descripción donacion-voz-estudiantil."
            ),
        },
    )


class Migration(migrations.Migration):
    dependencies = [
        ("articles", "0002_workflow_statuses"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="article",
            name="ad_image",
            field=models.ImageField(blank=True, null=True, upload_to="ads/articles/", verbose_name="Imagen publicitaria"),
        ),
        migrations.AddField(
            model_name="article",
            name="ad_url",
            field=models.CharField(blank=True, help_text="Opcional. Ejemplos: https://sitio.com o donaciones", max_length=500, verbose_name="Enlace del anuncio (URL o slug interno)"),
        ),
        migrations.CreateModel(
            name="DonationPage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(default="Donaciones", max_length=160, verbose_name="Título")),
                ("body", models.TextField(default="¿Deseas apoyar el proyecto Voz Estudiantil?\n\nApóyanos enviando un SINPE Móvil al número 8888-8888, con la descripción donacion-voz-estudiantil.", verbose_name="Contenido")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Última actualización")),
                ("updated_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="updated_donation_pages", to=settings.AUTH_USER_MODEL, verbose_name="Actualizado por")),
            ],
            options={"verbose_name": "Página de donaciones", "verbose_name_plural": "Página de donaciones"},
        ),
        migrations.RunPython(create_default_donation_page, migrations.RunPython.noop),
    ]
