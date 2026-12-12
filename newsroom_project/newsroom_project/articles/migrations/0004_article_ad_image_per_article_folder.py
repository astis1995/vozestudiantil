import articles.models
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("articles", "0003_article_advertisement_donation_page"),
    ]

    operations = [
        migrations.AlterField(
            model_name="article",
            name="ad_image",
            field=models.ImageField(
                blank=True, null=True, upload_to=articles.models.article_ad_upload_to,
                verbose_name="Imagen publicitaria",
            ),
        ),
    ]
