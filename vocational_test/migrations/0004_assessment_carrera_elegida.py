from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('vocational_test', '0003_alter_question_correct_answer_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='assessment',
            name='carrera_elegida',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
    ]
