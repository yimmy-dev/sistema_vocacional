import graphene
import json
from graphene_django import DjangoObjectType
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import TestType, Area, Question, Assessment, Response, ResultProfile


# ---------------------------------------------------------------------------
# NODOS
# ---------------------------------------------------------------------------

class TestTypeNode(DjangoObjectType):
    class Meta:
        model = TestType
        fields = "__all__"


class AreaNode(DjangoObjectType):
    class Meta:
        model = Area
        fields = "__all__"


class QuestionNode(DjangoObjectType):
    class Meta:
        model = Question
        fields = "__all__"


class ResponseNode(DjangoObjectType):
    class Meta:
        model = Response
        fields = "__all__"


class ResultProfileNode(DjangoObjectType):
    class Meta:
        model = ResultProfile
        fields = "__all__"


class AssessmentNode(DjangoObjectType):
    enabled_subjects = graphene.List(graphene.String)

    class Meta:
        model = Assessment
        fields = "__all__"

    def resolve_enabled_subjects(self, info):
        if self.is_completed and self.test_type.name == "Prueba de Intereses Profesionales":
            evaluation = self.evaluate_interests_and_unlock_aptitudes()
            return evaluation["enabled_subjects"]
        return []


MATERIAS_A_CARRERA = {
    frozenset(['MAT', 'FIS', 'RAZ']):        'Ingeniería de Sistemas',
    frozenset(['MAT', 'RAZ']):               'Contaduría Pública',
    frozenset(['MAT', 'QUI', 'RAZ']):        'Industrialización de Alimentos',
    frozenset(['MAT', 'BIO', 'RAZ']):        'Agropecuaria',
}

def materias_to_carrera(enabled):
    key = frozenset(enabled)
    return MATERIAS_A_CARRERA.get(key, ', '.join(enabled) if enabled else '—')


class PostulantSummaryNode(graphene.ObjectType):
    assessment_id   = graphene.ID()
    nombre          = graphene.String()
    ci              = graphene.String()
    fecha           = graphene.String()
    hora_inicio     = graphene.String()
    hora_fin        = graphene.String()
    is_completed    = graphene.Boolean()
    carrera         = graphene.String()
    # ── NUEVO ────────────────────────────────────────────────────────────────
    colegio         = graphene.String()
    aptitude_scores = graphene.JSONString()


class PostulantDetailNode(graphene.ObjectType):
    assessment_id    = graphene.ID()
    nombre           = graphene.String()
    ci               = graphene.String()
    fecha            = graphene.String()
    hora_inicio      = graphene.String()
    hora_fin         = graphene.String()
    carrera          = graphene.String()
    # ── NUEVO ────────────────────────────────────────────────────────────────
    colegio          = graphene.String()
    interest_summary = graphene.String()
    enabled_subjects = graphene.List(graphene.String)
    aptitude_scores  = graphene.JSONString()


# ---------------------------------------------------------------------------
# INPUT TYPES
# ---------------------------------------------------------------------------

class ResponseInput(graphene.InputObjectType):
    question_id = graphene.ID(required=True)
    value_bool  = graphene.Boolean()
    value_str   = graphene.String()


# ---------------------------------------------------------------------------
# MUTATIONS DE AUTENTICACIÓN
# ---------------------------------------------------------------------------

class AdminLogin(graphene.Mutation):
    class Arguments:
        username = graphene.String(required=True)
        password = graphene.String(required=True)

    success  = graphene.Boolean()
    error    = graphene.String()
    is_admin = graphene.Boolean()

    def mutate(self, info, username, password):
        user = authenticate(request=info.context, username=username, password=password)
        if user is None:
            return AdminLogin(success=False, error="Usuario o contraseña incorrectos.", is_admin=False)
        if not user.is_staff:
            return AdminLogin(success=False, error="No tienes permisos de administrador.", is_admin=False)
        login(info.context, user)
        return AdminLogin(success=True, error=None, is_admin=True)


class AdminLogout(graphene.Mutation):
    success = graphene.Boolean()

    def mutate(self, info):
        logout(info.context)
        return AdminLogout(success=True)


# ---------------------------------------------------------------------------
# MUTATION: StartGuestAssessment
# ---------------------------------------------------------------------------

class StartGuestAssessment(graphene.Mutation):
    class Arguments:
        nombre  = graphene.String(required=True)
        ci      = graphene.String(required=True)
        # ── NUEVO ────────────────────────────────────────────────────────────
        colegio = graphene.String(required=False, default_value='')

    assessment_id = graphene.ID()

    def mutate(self, info, nombre, ci, colegio=''):
        timestamp = int(timezone.now().timestamp())
        username  = f"guest_{ci}_{timestamp}"

        user = User.objects.create_user(
            username=username,
            first_name=nombre,
            password=None,
        )

        try:
            test_type = TestType.objects.get(name="Prueba de Intereses Profesionales")
        except TestType.DoesNotExist:
            raise Exception("El test de intereses no existe. Ejecuta: python manage.py seed_data")

        # ── NUEVO: se guarda el colegio en el Assessment ─────────────────────
        assessment = Assessment.objects.create(
            user=user,
            test_type=test_type,
            colegio=colegio,
        )
        return StartGuestAssessment(assessment_id=assessment.pk)


# ---------------------------------------------------------------------------
# MUTATION: SubmitAssessmentAnswers
# ---------------------------------------------------------------------------


class SetCarreraElegida(graphene.Mutation):
    class Arguments:
        assessment_id   = graphene.ID(required=True)
        carrera_elegida = graphene.String(required=True)
    success = graphene.Boolean()
    def mutate(self, info, assessment_id, carrera_elegida):
        try:
            a = Assessment.objects.get(pk=assessment_id)
        except Assessment.DoesNotExist:
            raise Exception("Assessment no encontrado.")
        a.carrera_elegida = carrera_elegida
        a.save(update_fields=['carrera_elegida'])
        return SetCarreraElegida(success=True)


class SubmitAssessmentAnswers(graphene.Mutation):
    class Arguments:
        assessment_id = graphene.ID(required=True)
        responses     = graphene.List(ResponseInput, required=True)

    success           = graphene.Boolean()
    assessment        = graphene.Field(AssessmentNode)
    enabled_subjects  = graphene.List(graphene.String)
    diagnosis_summary = graphene.String()

    def mutate(self, info, assessment_id, responses):
        try:
            assessment = Assessment.objects.get(pk=assessment_id)
        except Assessment.DoesNotExist:
            raise Exception("Evaluación no encontrada.")

        for resp in responses:
            try:
                question = Question.objects.get(pk=resp.question_id)
            except Question.DoesNotExist:
                continue

            v_bool   = resp.value_bool
            v_str    = resp.value_str
            correcta = False

            if question.dimension == 'APTITUDE' and v_str and question.correct_answer:
                correcta = v_str.strip().lower() == question.correct_answer.strip().lower()

            Response.objects.update_or_create(
                assessment=assessment,
                question_id=resp.question_id,
                defaults={'value_bool': v_bool, 'value_str': v_str, 'is_correct': correcta},
            )

        assessment.is_completed = True
        assessment.completed_at = timezone.now()
        assessment.save()

        enabled_subs = []
        summary_text = ""

        if assessment.test_type.name == "Prueba de Intereses Profesionales":
            evaluation   = assessment.evaluate_interests_and_unlock_aptitudes()
            enabled_subs = evaluation["enabled_subjects"]

            mapping = {'MAT': 'Matemática', 'FIS': 'Física', 'QUI': 'Química', 'BIO': 'Biología'}
            nombres = [mapping[s] for s in enabled_subs if s in mapping]
            summary_text = (
                f"En base a tus respuestas de intereses, has habilitado las siguientes "
                f"pruebas de aptitud académica: {', '.join(nombres)}."
            )

            ResultProfile.objects.update_or_create(
                assessment=assessment,
                defaults={
                    "raw_scores_json":   evaluation["raw_scores"],
                    "diagnosis_summary": summary_text,
                },
            )

        return SubmitAssessmentAnswers(
            success=True,
            assessment=assessment,
            enabled_subjects=enabled_subs,
            diagnosis_summary=summary_text,
        )


class SaveAptitudeAnswers(graphene.Mutation):
    class Arguments:
        interest_assessment_id = graphene.ID(required=True)
        responses              = graphene.List(ResponseInput, required=True)

    success = graphene.Boolean()

    def mutate(self, info, interest_assessment_id, responses):
        try:
            interest_assessment = Assessment.objects.get(pk=interest_assessment_id)
        except Assessment.DoesNotExist:
            raise Exception("Evaluación de intereses no encontrada.")

        try:
            aptitude_test_type = TestType.objects.get(name="Prueba de Aptitudes Académicas")
        except TestType.DoesNotExist:
            raise Exception("El test de aptitudes no existe.")

        apt_assessment, created = Assessment.objects.get_or_create(
            user=interest_assessment.user,
            test_type=aptitude_test_type,
            defaults={'is_completed': False}
        )

        for resp in responses:
            try:
                question = Question.objects.get(pk=resp.question_id)
            except Question.DoesNotExist:
                continue

            v_bool   = resp.value_bool
            v_str    = resp.value_str
            correcta = False

            if question.dimension == 'APTITUDE' and v_str and question.correct_answer:
                correcta = v_str.strip().lower() == question.correct_answer.strip().lower()

            Response.objects.update_or_create(
                assessment=apt_assessment,
                question_id=resp.question_id,
                defaults={'value_bool': v_bool, 'value_str': v_str, 'is_correct': correcta},
            )

        apt_assessment.is_completed = True
        apt_assessment.completed_at = timezone.now()
        apt_assessment.save()

        return SaveAptitudeAnswers(success=True)


# ---------------------------------------------------------------------------
# QUERY RAÍZ
# ---------------------------------------------------------------------------

class Query(graphene.ObjectType):
    is_admin_logged_in             = graphene.Boolean()
    active_test_questions          = graphene.List(QuestionNode, test_type_id=graphene.ID(required=True))
    aptitude_questions_by_subjects = graphene.List(QuestionNode, subjects=graphene.List(graphene.String, required=True))
    all_postulants                 = graphene.List(PostulantSummaryNode)
    postulant_detail               = graphene.Field(PostulantDetailNode, assessment_id=graphene.ID(required=True))

    def resolve_is_admin_logged_in(self, info):
        u = info.context.user
        return u.is_authenticated and u.is_staff

    def resolve_active_test_questions(self, info, test_type_id):
        return Question.objects.filter(test_type_id=test_type_id, is_active=True).select_related('area')

    def resolve_aptitude_questions_by_subjects(self, info, subjects):
        return Question.objects.filter(
            dimension='APTITUDE', area__code__in=subjects, is_active=True
        ).select_related('area').order_by('area__code', 'id')

    def resolve_all_postulants(self, info):
        u = info.context.user
        if not (u.is_authenticated and u.is_staff):
            raise Exception("No autorizado.")

        assessments = (
            Assessment.objects
            .filter(test_type__name="Prueba de Intereses Profesionales")
            .exclude(user__is_staff=True)
            .select_related('user')
            .order_by('-started_at')
        )

        result = []
        for a in assessments:
            enabled = []
            aptitude_scores_dict = {}
            aptitude_assessments = Assessment.objects.none()

            if a.is_completed:
                try:
                    enabled = a.evaluate_interests_and_unlock_aptitudes()["enabled_subjects"]
                except Exception:
                    pass

                aptitude_assessments = Assessment.objects.filter(
                    user=a.user,
                    test_type__name="Prueba de Aptitudes Académicas",
                    is_completed=True,
                ).prefetch_related('responses__question__area')

                for apt_a in aptitude_assessments:
                    for resp in apt_a.responses.all():
                        code = resp.question.area.code
                        if code not in aptitude_scores_dict:
                            aptitude_scores_dict[code] = {"score": 0, "total": 0}
                        aptitude_scores_dict[code]["total"] += 1
                        if resp.is_correct:
                            aptitude_scores_dict[code]["score"] += 1

            # "Completado" para el panel admin significa que el postulante
            # terminó el PROCESO ENTERO: respondió el cuestionario de
            # intereses Y además rindió (y terminó) al menos una prueba de
            # aptitud académica. Si solo hizo el cuestionario de intereses
            # y se salió antes de elegir carrera o rendir aptitud, queda
            # como "Pendiente" — no alcanza a marcarse Completado solo por
            # haber respondido la primera etapa.
            proceso_completo = a.is_completed and aptitude_assessments.exists()

            ci_val = a.user.username.replace("guest_", "").rsplit("_", 1)[0]
            hora_fin_val = a.completed_at.strftime("%H:%M") if a.completed_at else '—'
            result.append(PostulantSummaryNode(
                assessment_id  = a.pk,
                nombre         = a.user.first_name or a.user.username,
                ci             = ci_val,
                fecha          = a.started_at.strftime("%d/%m/%Y"),
                hora_inicio    = a.started_at.strftime("%H:%M"),
                hora_fin       = hora_fin_val,
                is_completed   = proceso_completo,
                carrera        = a.carrera_elegida if hasattr(a, "carrera_elegida") and a.carrera_elegida else "—",
                # ── NUEVO ────────────────────────────────────────────────────
                colegio        = a.colegio if a.colegio else "—",
                aptitude_scores = aptitude_scores_dict,
            ))
        return result

    def resolve_postulant_detail(self, info, assessment_id):
        u = info.context.user
        if not (u.is_authenticated and u.is_staff):
            raise Exception("No autorizado.")

        try:
            assessment = Assessment.objects.select_related('user', 'test_type').get(pk=assessment_id)
        except Assessment.DoesNotExist:
            raise Exception("Assessment no encontrado.")

        aptitude_scores = {}
        aptitude_assessments = Assessment.objects.filter(
            user=assessment.user,
            test_type__name="Prueba de Aptitudes Académicas",
            is_completed=True,
        ).prefetch_related('responses__question__area')

        for apt_a in aptitude_assessments:
            for resp in apt_a.responses.all():
                code = resp.question.area.code
                if code not in aptitude_scores:
                    aptitude_scores[code] = {"score": 0, "total": 0}
                aptitude_scores[code]["total"] += 1
                if resp.is_correct:
                    aptitude_scores[code]["score"] += 1

        summary = ""
        enabled = []
        try:
            profile  = assessment.profile
            summary  = profile.diagnosis_summary
            enabled  = assessment.evaluate_interests_and_unlock_aptitudes()["enabled_subjects"]
        except Exception:
            pass

        ci_val = assessment.user.username.replace("guest_", "").rsplit("_", 1)[0]
        hora_fin_detail = assessment.completed_at.strftime("%H:%M") if assessment.completed_at else '—'

        return PostulantDetailNode(
            assessment_id    = assessment.pk,
            nombre           = assessment.user.first_name or assessment.user.username,
            ci               = ci_val,
            fecha            = assessment.started_at.strftime("%d/%m/%Y"),
            hora_inicio      = assessment.started_at.strftime("%H:%M"),
            hora_fin         = hora_fin_detail,
            carrera          = assessment.carrera_elegida if hasattr(assessment, "carrera_elegida") and assessment.carrera_elegida else "—",
            # ── NUEVO ────────────────────────────────────────────────────────
            colegio          = assessment.colegio if assessment.colegio else "—",
            interest_summary = summary,
            enabled_subjects = enabled,
            aptitude_scores  = aptitude_scores,
        )


# ---------------------------------------------------------------------------
# MUTATION RAÍZ
# ---------------------------------------------------------------------------

class Mutation(graphene.ObjectType):
    admin_login               = AdminLogin.Field()
    admin_logout              = AdminLogout.Field()
    start_guest_assessment    = StartGuestAssessment.Field()
    set_carrera_elegida       = SetCarreraElegida.Field()
    submit_assessment_answers = SubmitAssessmentAnswers.Field()
    save_aptitude_answers     = SaveAptitudeAnswers.Field()