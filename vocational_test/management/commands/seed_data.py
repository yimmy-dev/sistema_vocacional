from django.core.management.base import BaseCommand
from vocational_test.models import TestType, Area, Question
from vocational_test.raven_visuals import build_question as build_raven_question


class Command(BaseCommand):
    help = 'Puebla la base de datos con los cuestionarios vocacionales.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Iniciando carga de datos vocacionales...'))

        # ── TEST DE INTERESES ─────────────────────────────────────────────────
        test_intereses, _ = TestType.objects.get_or_create(
            name="Prueba de Intereses Profesionales",
            defaults={"description": "Evaluación de preferencias por áreas de estudio."}
        )

        intereses_data = {
            "SIS": {
                "nombre": "Ingeniería de Sistemas",
                "descripcion": "Área enfocada en diseño, desarrollo y gestión de software.",
                "preguntas": [
                    "¿Siente interés por comprender el funcionamiento de herramientas tecnológicas?",
                    "¿Le resulta interesante aprender sobre páginas web o aplicaciones?",
                    "¿Prefiere actividades donde se utilicen computadoras o recursos digitales?",
                    "¿Le interesa conocer los nuevos avances y cambios en la tecnología?",
                    "¿Le interesaría aprender sobre informática, sistemas informáticos y uso de software?",
                ]
            },
            "CON": {
                "nombre": "Contaduría Pública",
                "descripcion": "Área dedicada al control financiero, presupuestos y auditorías.",
                "preguntas": [
                    "¿Le agrada mantener orden y control en sus tareas o documentos?",
                    "¿Le interesa trabajar con números y realizar cálculos detallados?",
                    "¿Le agrada analizar información relacionada con dinero o gastos?",
                    "¿Le interesa aprender cómo se organiza el dinero en una empresa o negocio?",
                    "¿Disfruta revisar cuentas o resultados para comprobar que estén correctos?",
                ]
            },
            "ALI": {
                "nombre": "Industrialización de Alimentos",
                "descripcion": "Área orientada a la transformación y control de calidad alimentaria.",
                "preguntas": [
                    "¿Le interesa aprender sobre higiene y calidad en la elaboración de alimentos?",
                    "¿Le interesa aprender cómo se elaboran distintos alimentos?",
                    "¿Le interesa conocer cómo funcionan las fábricas de alimentos?",
                    "¿Le llama la atención cómo se empacan y conservan los alimentos?",
                    "¿Le interesa aprender cómo los alimentos llegan a la venta?",
                ]
            },
            "AGR": {
                "nombre": "Agropecuaria",
                "descripcion": "Área enfocada en la producción agrícola y cuidado de la naturaleza.",
                "preguntas": [
                    "¿Le interesa aprender sobre cultivo y producción de plantas?",
                    "¿Le gusta trabajar en lugares abiertos y en contacto con la naturaleza?",
                    "¿Le interesa conocer formas de mejorar la crianza de animales?",
                    "¿Le interesa el cuidado responsable de la naturaleza?",
                    "¿Le interesa aprender sobre el cuidado y alimentación de animales?",
                ]
            },
        }

        for codigo, info in intereses_data.items():
            area_obj, _ = Area.objects.get_or_create(
                test_type=test_intereses,
                code=codigo,
                defaults={"name": info["nombre"], "description": info["descripcion"]}
            )
            for texto in info["preguntas"]:
                Question.objects.get_or_create(
                    test_type=test_intereses,
                    area=area_obj,
                    text=texto,
                    dimension='INTEREST'
                )

        self.stdout.write(self.style.SUCCESS('  ✔ Prueba de Intereses cargada.'))

        # ── TEST DE APTITUDES ─────────────────────────────────────────────────
        test_aptitudes, _ = TestType.objects.get_or_create(
            name="Prueba de Aptitudes Académicas",
            defaults={"description": "Evaluación de habilidades lógico-científicas por carrera."}
        )

        aptitudes_data = {
            # ── MATEMÁTICA — transversal ──────────────────────────────────────
            "MAT": {
                "nombre": "Matemática",
                "descripcion": "Evaluación de razonamiento numérico transversal para todas las carreras.",
                "preguntas": [
                    {
                        "text": "Un producto cuesta 240 Bs y recibe un descuento del 25%. ¿Cuál es el precio final?",
                        "options": {"a": "160 Bs", "b": "180 Bs", "c": "190 Bs", "d": "200 Bs"},
                        "correct": "b"
                    },
                    {
                        "text": "Si 5 cuadernos cuestan 35 Bs, ¿cuánto costarán 8 cuadernos al mismo precio?",
                        "options": {"a": "48 Bs", "b": "54 Bs", "c": "56 Bs", "d": "64 Bs"},
                        "correct": "c"
                    },
                    {
                        "text": "La raíz cuadrada de un número es 12. ¿Cuál es el número?",
                        "options": {"a": "24", "b": "72", "c": "124", "d": "144"},
                        "correct": "d"
                    },
                    {
                        "text": "Un estudiante obtuvo las notas 70, 80 y 90. ¿Cuál es su promedio?",
                        "options": {"a": "75", "b": "80", "c": "85", "d": "90"},
                        "correct": "b"
                    },
                    {
                        "text": "Pedro tenía cierta cantidad de monedas. Después de recibir 7 monedas más y gastar 2, ahora tiene 18 monedas. ¿Cuántas tenía al inicio?",
                        "options": {"a": "11", "b": "12", "c": "13", "d": "14"},
                        "correct": "c"
                    },
                    {
                        "text": "Un automóvil recorre 180 km en 3 horas. ¿Cuál es su velocidad promedio?",
                        "options": {"a": "50 km/h", "b": "55 km/h", "c": "60 km/h", "d": "65 km/h"},
                        "correct": "c"
                    },
                    {
                        "text": "Si una persona ahorra el 10% de 500 Bs cada mes, ¿cuánto ahorra mensualmente?",
                        "options": {"a": "25 Bs", "b": "40 Bs", "c": "50 Bs", "d": "60 Bs"},
                        "correct": "c"
                    },
                    {
                        "text": "Un tanque se llena completamente en 4 horas usando 2 bombas iguales. ¿Cuánto tardará en llenarse usando 4 bombas iguales?",
                        "options": {"a": "1 hora", "b": "2 horas", "c": "3 horas", "d": "4 horas"},
                        "correct": "b"
                    },
                    {
                        "text": "Si el promedio de 4 números es 8 y tres de ellos son 5, 7 y 6, ¿cuál es el cuarto número?",
                        "options": {"a": "8", "b": "10", "c": "12", "d": "14"},
                        "correct": "c"
                    },
                    {
                        "text": "Un estudiante respondió correctamente el 80% de 50 preguntas. ¿Cuántas respondió correctamente?",
                        "options": {"a": "35", "b": "50", "c": "45", "d": "40"},
                        "correct": "d"
                    },
                ]
            },
            # ── FÍSICA — solo Sistemas ────────────────────────────────────────
            "FIS": {
                "nombre": "Física",
                "descripcion": "Evaluación de cinemática y dinámica para Ingeniería de Sistemas.",
                "preguntas": [
                    {
                        "text": "¿Qué magnitud física relaciona distancia y tiempo?",
                        "options": {"a": "Masa", "b": "Velocidad", "c": "Energía", "d": "Temperatura"},
                        "correct": "b"
                    },
                    {
                        "text": "¿Qué estudia la mecánica en física?",
                        "options": {"a": "El comportamiento de la luz", "b": "El movimiento y las fuerzas que actúan sobre los cuerpos", "c": "La estructura de las células", "d": "La composición química de la materia"},
                        "correct": "b"
                    },
                    {
                        "text": "¿Qué ocurre cuando una fuerza actúa sobre un objeto?",
                        "options": {"a": "Siempre desaparece", "b": "Detiene el tiempo", "c": "Reduce su masa", "d": "Puede cambiar su movimiento"},
                        "correct": "d"
                    },
                    {
                        "text": "¿Qué propiedad física permite que un objeto mantenga su estado de reposo o movimiento?",
                        "options": {"a": "Elasticidad", "b": "Inercia", "c": "Densidad", "d": "Presión"},
                        "correct": "b"
                    },
                    {
                        "text": "¿Qué tipo de energía posee un objeto en movimiento?",
                        "options": {"a": "Energía térmica", "b": "Energía química", "c": "Energía cinética", "d": "Energía nuclear"},
                        "correct": "c"
                    },
                    {
                        "text": "Una fuerza de 10 N actúa sobre un objeto de 2 kg. ¿Cuál es su aceleración?",
                        "options": {"a": "2 m/s²", "b": "5 m/s²", "c": "10 m/s²", "d": "20 m/s²"},
                        "correct": "b"
                    },
                    {
                        "text": "Un objeto de 5 kg tiene una aceleración de 2 m/s². ¿Qué fuerza recibe?",
                        "options": {"a": "5 N", "b": "7 N", "c": "10 N", "d": "15 N"},
                        "correct": "c"
                    },
                    {
                        "text": "Un ciclista recorre 30 km en 3 horas. ¿Cuál es su velocidad?",
                        "options": {"a": "5 km/h", "b": "10 km/h", "c": "15 km/h", "d": "30 km/h"},
                        "correct": "b"
                    },
                    {
                        "text": "Un aparato consume 90 J en 9 segundos. ¿Cuál es su potencia?",
                        "options": {"a": "5 W", "b": "10 W", "c": "15 W", "d": "20 W"},
                        "correct": "b"
                    },
                    {
                        "text": "Un automóvil viaja a 50 km/h durante 2 horas. ¿Qué distancia recorre?",
                        "options": {"a": "25 km", "b": "50 km", "c": "100 km", "d": "150 km"},
                        "correct": "c"
                    },
                ]
            },
            # ── BIOLOGÍA — solo Agropecuaria ─────────────────────────────────
            "BIO": {
                "nombre": "Biología",
                "descripcion": "Evaluación del reino vivo y células para Agropecuaria.",
                "preguntas": [
                    {
                        "text": "¿Qué proceso realizan las plantas para producir su propio alimento?",
                        "options": {"a": "Respiración", "b": "Fotosíntesis", "c": "Digestión", "d": "Fermentación"},
                        "correct": "b"
                    },
                    {
                        "text": "¿Cuál es una característica de la reproducción asexual en animales?",
                        "options": {"a": "Intervienen dos individuos", "b": "Hay unión de gametos", "c": "Un solo individuo origina descendencia", "d": "Siempre ocurre en mamíferos"},
                        "correct": "c"
                    },
                    {
                        "text": "¿Qué tipo de reproducción presentan la mayoría de los mamíferos?",
                        "options": {"a": "Ovípara", "b": "Fragmentación", "c": "Asexual", "d": "Vivípara"},
                        "correct": "d"
                    },
                    {
                        "text": "¿Qué estructura de la célula vegetal realiza la fotosíntesis?",
                        "options": {"a": "Mitocondria", "b": "Cloroplasto", "c": "Ribosoma", "d": "Núcleo"},
                        "correct": "b"
                    },
                    {
                        "text": "¿Cuál de los siguientes grupos incluye únicamente microorganismos?",
                        "options": {"a": "Bacterias, hongos y levaduras", "b": "Plantas, hongos y animales", "c": "Protozoos, plantas y bacterias", "d": "Animales, bacterias y algas"},
                        "correct": "a"
                    },
                    {
                        "text": "¿Qué característica es común en la mayoría de las bacterias?",
                        "options": {"a": "Son pluricelulares complejas", "b": "Tienen núcleo definido", "c": "Solo viven en ambientes secos", "d": "Son organismos unicelulares"},
                        "correct": "d"
                    },
                    {
                        "text": "¿Cuál es la principal característica de los animales ovíparos?",
                        "options": {"a": "Se desarrollan dentro del cuerpo materno", "b": "Nacen a partir de huevos", "c": "No se reproducen", "d": "Nacen por división celular"},
                        "correct": "b"
                    },
                    {
                        "text": "¿Qué condición permite la reproducción rápida de microorganismos?",
                        "options": {"a": "Coordinar respuestas del cuerpo mediante señales nerviosas", "b": "Realizar digestión de alimentos en estómago e intestino", "c": "Producir energía mediante transformación de alimentos en células", "d": "Transportar oxígeno, nutrientes y sustancias por el organismo"},
                        "correct": "c"
                    },
                    {
                        "text": "¿Qué grupo pertenece a organismos unicelulares eucariotas?",
                        "options": {"a": "Bacterias", "b": "Protozoos", "c": "Virus", "d": "Plantas"},
                        "correct": "b"
                    },
                ]
            },
            # ── QUÍMICA — solo Industrialización ─────────────────────────────
            "QUI": {
                "nombre": "Química",
                "descripcion": "Evaluación de materia y soluciones para Industrialización de Alimentos.",
                "preguntas": [
                    {
                        "text": "¿Qué ocurre cuando el agua pasa de líquido a gas?",
                        "options": {"a": "Condensación", "b": "Evaporación", "c": "Solidificación", "d": "Fusión"},
                        "correct": "b"
                    },
                    {
                        "text": "¿Qué tipo de enlace se forma cuando un átomo cede electrones y otro los recibe?",
                        "options": {"a": "Iónico", "b": "Covalente", "c": "Metálico", "d": "Nuclear"},
                        "correct": "a"
                    },
                    {
                        "text": "Si una sustancia pasa de estado líquido a sólido, ocurre:",
                        "options": {"a": "Evaporación", "b": "Condensación", "c": "Solidificación", "d": "Sublimación"},
                        "correct": "c"
                    },
                    {
                        "text": "Una solución contiene 20 g de azúcar en 100 mL de agua. Si se agrega más agua, la solución:",
                        "options": {"a": "Será más concentrada", "b": "Mantendrá la misma concentración", "c": "Será más diluida", "d": "Se solidificará"},
                        "correct": "c"
                    },
                    {
                        "text": "Un gas ocupa 10 L a cierta presión. Si la presión disminuye y la temperatura permanece constante, el volumen:",
                        "options": {"a": "Disminuye", "b": "Aumenta", "c": "No cambia", "d": "Desaparece"},
                        "correct": "b"
                    },
                    {
                        "text": "Si reaccionan CO₂ + C. El producto correcto es:",
                        "options": {"a": "CO", "b": "CO₂", "c": "2CO", "d": "C₂O"},
                        "correct": "c"
                    },
                    {
                        "text": "Calcula la masa molecular de CO2 (Datos: C = 12, O = 16)",
                        "options": {"a": "44", "b": "42", "c": "40", "d": "28"},
                        "correct": "a"
                    },
                    {
                        "text": "Calcula la masa molecular de H2O (Datos: H = 1, O = 16)",
                        "options": {"a": "16", "b": "18", "c": "17", "d": "20"},
                        "correct": "b"
                    },
                    {
                        "text": "¿Qué partícula tiene carga negativa?",
                        "options": {"a": "Protón", "b": "Neutrón", "c": "Electrón", "d": "Núcleo"},
                        "correct": "c"
                    },
                    {
                        "text": "¿Qué mide el pH?",
                        "options": {"a": "La masa", "b": "La acidez", "c": "La densidad", "d": "La temperatura"},
                        "correct": "b"
                    },
                ]
            },
            # ── RAZONAMIENTO ABSTRACTO (Matrices Progresivas) — transversal ───
            # Las 12 preguntas se generan dinámicamente como matrices visuales
            # (SVG original, sin reproducir ningún test comercial existente).
            # Cada pregunta incluye image_svg (la matriz 3x3 con la celda "?")
            # y options con un ícono SVG por cada alternativa de respuesta.
            "RAZ": {
                "nombre": "Razonamiento Abstracto",
                "descripcion": "Matrices progresivas — evalúa capacidad de razonamiento lógico-visual.",
                "preguntas": [
                    {
                        "text": rq["text"],
                        "image_svg": rq["image_svg"],
                        "options": rq["options"],
                        "correct": rq["correct"],
                    }
                    for rq in (build_raven_question(i) for i in range(1, 13))
                ]
            },
        }

        for codigo, info in aptitudes_data.items():
            try:
                area_obj, _ = Area.objects.get_or_create(
                    test_type=test_aptitudes,
                    code=codigo,
                    defaults={"name": info["nombre"], "description": info["descripcion"]}
                )

                if codigo == "RAZ":
                    # Las preguntas de Razonamiento Abstracto se regeneran por
                    # completo en cada corrida (el texto, las imágenes y las
                    # opciones cambian). No se borran con .delete() porque
                    # Response.question usa on_delete=PROTECT: si algún
                    # postulante ya respondió esas preguntas, un borrado real
                    # rompería el seed. En su lugar se desactivan
                    # (is_active=False) para que dejen de mostrarse a nuevos
                    # postulantes, sin perder el historial de respuestas ya
                    # guardadas.
                    desactivadas = Question.objects.filter(area=area_obj, is_active=True).update(is_active=False)
                    if desactivadas:
                        self.stdout.write(self.style.WARNING(
                            f'  ⚠ Se desactivaron {desactivadas} preguntas anteriores de RAZ (se reemplazan por las nuevas con imagen).'
                        ))

                creadas = 0
                for p in info["preguntas"]:
                    Question.objects.update_or_create(
                        test_type=test_aptitudes,
                        area=area_obj,
                        text=p["text"],
                        dimension='APTITUDE',
                        defaults={
                            "options_json": p["options"],
                            "correct_answer": p["correct"],
                            "image_svg": p.get("image_svg"),
                            "is_active": True,  # reactiva la fila si coincidía con una pregunta
                                                 # previamente desactivada (mismo texto/área/tipo);
                                                 # sin esto, update_or_create la deja inactiva.
                        }
                    )
                    creadas += 1

                self.stdout.write(self.style.SUCCESS(f'  ✔ {codigo}: {creadas} preguntas procesadas.'))

            except Exception as e:
                # IMPORTANTE: si un área falla (ej. falta la migración de
                # image_svg, o un import roto), NO se detiene todo el
                # comando — se informa claramente cuál área falló y por qué,
                # y se sigue con las demás.
                self.stdout.write(self.style.ERROR(
                    f'  ✗ ERROR al procesar el área "{codigo}": {type(e).__name__}: {e}'
                ))

        # ── RESUMEN FINAL: cuántas preguntas ACTIVAS quedaron por área ─────
        # Esto es lo que realmente va a ver el postulante en el test, así
        # que es la forma más directa de confirmar si Razonamiento
        # Abstracto (RAZ) quedó cargado correctamente.
        self.stdout.write('')
        self.stdout.write(self.style.WARNING('── Resumen de preguntas de Aptitud (activas) por área ──'))
        for codigo, info in aptitudes_data.items():
            total_activas = Question.objects.filter(
                test_type=test_aptitudes,
                area__code=codigo,
                dimension='APTITUDE',
                is_active=True
            ).count()
            etiqueta = f'  {codigo} ({info["nombre"]}): {total_activas} preguntas activas'
            if total_activas == 0:
                self.stdout.write(self.style.ERROR(etiqueta + '  ⚠ VACÍO — esta materia NO va a aparecer en el test'))
            else:
                self.stdout.write(self.style.SUCCESS(etiqueta))

        self.stdout.write(self.style.SUCCESS('\n¡Datos vocacionales cargados!'))
