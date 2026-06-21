from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('vocational_test', '0006_alter_response_answered_at_alter_response_question'),
    ]

    operations = [
        migrations.AddField(
            model_name='assessment',
            name='colegio',
            field=models.CharField(blank=True, default='', max_length=200),
        ),
    ]
