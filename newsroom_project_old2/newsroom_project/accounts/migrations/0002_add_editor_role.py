from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]

    operations = [
        migrations.AlterField(
            model_name="profile",
            name="role",
            field=models.CharField(
                choices=[
                    ("reader", "Lector"),
                    ("writer", "Escritor"),
                    ("editor", "Editor"),
                    ("admin", "Administrador"),
                ],
                default="reader",
                max_length=10,
            ),
        ),
    ]
