from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('vocational_test', '0004_assessment_carrera_elegida'),
    ]

    operations = [
        migrations.AddField(
            model_name='question',
            name='image_svg',
            field=models.TextField(blank=True, null=True),
        ),
    ]
