from django.contrib import admin
from django.utils.html import format_html
from .models import TestType, Area, Question, Assessment, Response, ResultProfile


@admin.register(TestType)
class TestTypeAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "created_at")


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ("id", "code", "name", "test_type")
    list_filter = ("test_type",)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """
    Permite ver de un vistazo, sin entrar a la terminal, si las preguntas
    de Razonamiento Abstracto (área RAZ) ya quedaron cargadas, activas y
    con su imagen SVG correspondiente.
    """
    list_display = ("id", "area_code", "dimension", "texto_corto", "is_active", "tiene_imagen", "correct_answer")
    list_filter = ("area", "dimension", "is_active")
    search_fields = ("text",)

    def area_code(self, obj):
        return obj.area.code
    area_code.short_description = "Área"

    def texto_corto(self, obj):
        return (obj.text[:80] + "…") if len(obj.text) > 80 else obj.text
    texto_corto.short_description = "Pregunta"

    def tiene_imagen(self, obj):
        ok = bool(obj.image_svg and obj.image_svg.strip().startswith("<svg"))
        color = "#1a8a3c" if ok else "#999"
        label = "Sí" if ok else "No"
        return format_html('<b style="color:{}">{}</b>', color, label)
    tiene_imagen.short_description = "¿Imagen?"


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "test_type", "is_completed", "carrera_elegida", "started_at", "completed_at")
    list_filter = ("test_type", "is_completed")


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ("id", "assessment", "question", "value_bool", "value_str", "is_correct", "answered_at")
    list_filter = ("is_correct",)


@admin.register(ResultProfile)
class ResultProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "assessment")
