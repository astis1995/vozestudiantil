from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_add_editor_role")]

    operations = [
        migrations.AddField(
            model_name="profile",
            name="avatar",
            field=models.ImageField(blank=True, null=True, upload_to="avatars/", verbose_name="Fotografía"),
        ),
        migrations.AddField(
            model_name="profile",
            name="alias",
            field=models.CharField(blank=True, max_length=80, verbose_name="Nombre público"),
        ),
        migrations.AddField(
            model_name="profile",
            name="bio",
            field=models.TextField(blank=True, verbose_name="Biografía"),
        ),
    ]
