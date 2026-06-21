from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class TestType(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Area(models.Model):
    test_type = models.ForeignKey(TestType, on_delete=models.CASCADE, related_name='areas')
    code = models.CharField(max_length=10)
    name = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return f"{self.code} - {self.name}"


class Question(models.Model):
    DIMENSION_CHOICES = [
        ('INTEREST', 'Interés'),
        ('APTITUDE', 'Aptitud'),
    ]
    test_type = models.ForeignKey(TestType, on_delete=models.CASCADE, related_name='questions')
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name='questions')
    text = models.TextField()
    dimension = models.CharField(max_length=10, choices=DIMENSION_CHOICES)
    options_json = models.JSONField(blank=True, null=True)
    correct_answer = models.CharField(max_length=10, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    image_svg = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"[{self.dimension}] {self.text[:60]}"


class Assessment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assessments')
    test_type = models.ForeignKey(TestType, on_delete=models.PROTECT)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    carrera_elegida = models.CharField(max_length=100, blank=True, default='')
    # ── NUEVO ────────────────────────────────────────────────────────────────
    colegio = models.CharField(max_length=200, blank=True, default='')

    def __str__(self):
        return f"{self.user.username} - {self.test_type.name} ({self.started_at.date()})"

    def evaluate_interests_and_unlock_aptitudes(self):
        responses = self.responses.filter(value_bool=True).select_related('question__area')

        scores = {}
        for r in responses:
            code = r.question.area.code
            scores[code] = scores.get(code, 0) + 1

        UMBRAL = 2
        enabled_subjects = []

        if any(scores.get(code, 0) > UMBRAL for code in ['SIS', 'CON', 'ALI']):
            enabled_subjects.append('MAT')

        if scores.get('SIS', 0) > UMBRAL:
            enabled_subjects.append('FIS')

        if scores.get('ALI', 0) > UMBRAL:
            enabled_subjects.append('QUI')

        if scores.get('AGR', 0) > UMBRAL:
            enabled_subjects.append('BIO')
            if 'MAT' not in enabled_subjects:
                enabled_subjects.append('MAT')

        if enabled_subjects and 'RAZ' not in enabled_subjects:
            enabled_subjects.append('RAZ')

        return {
            "raw_scores": scores,
            "enabled_subjects": enabled_subjects
        }


class Response(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    value_bool = models.BooleanField(blank=True, null=True)
    value_str = models.CharField(max_length=10, blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    answered_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('assessment', 'question')

    def __str__(self):
        return f"Respuesta de {self.assessment} a pregunta {self.question_id}"


class ResultProfile(models.Model):
    assessment = models.OneToOneField(Assessment, on_delete=models.CASCADE, related_name='profile')
    raw_scores_json = models.JSONField()
    diagnosis_summary = models.TextField()

    def __str__(self):
        return f"Perfil de {self.assessment}"