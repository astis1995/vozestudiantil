from django.db import migrations, models


def migrate_old_drafts(apps, schema_editor):
    Article = apps.get_model("articles", "Article")
    Article.objects.filter(status="draft").update(status="in_progress")


class Migration(migrations.Migration):
    dependencies = [("articles", "0001_initial")]

    operations = [
        migrations.RunPython(migrate_old_drafts, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="article",
            name="status",
            field=models.CharField(
                choices=[
                    ("in_progress", "En proceso"),
                    ("ready", "Listo para revisión"),
                    ("published", "Publicado"),
                ],
                default="in_progress",
                max_length=12,
            ),
        ),
    ]
