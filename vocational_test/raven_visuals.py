"""
raven_visuals.py
-----------------
Generador de matrices visuales de razonamiento abstracto (estilo "matrices
progresivas") en SVG puro, 100% original (no reproduce las imágenes con
copyright de ningún test comercial existente).

Cada matriz es una grilla 3x3 donde 8 celdas muestran figuras geométricas
que siguen una regla (forma / tamaño / relleno / rotación) y la 9na celda
está vacía con un "?". Se generan 8 opciones de respuesta (íconos SVG
pequeños), una de las cuales es la que completa correctamente el patrón.

Uso:
    from raven_visuals import build_question
    data = build_question(index=1)
    data["image_svg"]      -> SVG de la matriz (con la celda "?")
    data["options"]        -> dict {"1": "<svg>...</svg>", ...}
    data["correct"]        -> "3"  (key del dict options)
"""

import random
import math

# ---------------------------------------------------------------------------
# PALETA / ESTILO
# ---------------------------------------------------------------------------

INK = "#1a2540"        # color principal (líneas / relleno sólido)
GRAY_FILL = "#aab2c0"   # relleno "gris"
BG = "#ffffff"

SIZE_PALETTE = {"sm": 16, "md": 24, "lg": 32}  # radio aproximado en viewBox 0..100, centro 50,50


# ---------------------------------------------------------------------------
# PRIMITIVAS DE FORMA
# ---------------------------------------------------------------------------

def _fill_stroke(fill_key):
    if fill_key == "solid":
        return INK, INK, 2
    if fill_key == "outline":
        return BG, INK, 3
    if fill_key == "gray":
        return GRAY_FILL, INK, 2
    raise ValueError(f"fill_key desconocido: {fill_key}")


def _poly_points(cx, cy, r, n, rotation_deg, inner_r=None):
    pts = []
    for i in range(n * (2 if inner_r else 1)):
        ang = math.radians(rotation_deg - 90 + i * (360 / (n * (2 if inner_r else 1))))
        rad = r if (inner_r is None or i % 2 == 0) else inner_r
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def shape_svg(shape, size_key, fill_key, rotation=0, cx=50, cy=50):
    """Devuelve un fragmento <g> con la figura solicitada, centrada en (cx,cy)."""
    r = SIZE_PALETTE[size_key]
    fill, stroke, sw = _fill_stroke(fill_key)
    g_open = f'<g transform="rotate({rotation} {cx} {cy})">'
    g_close = "</g>"

    if shape == "circle":
        body = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    elif shape == "square":
        x, y = cx - r, cy - r
        body = f'<rect x="{x:.1f}" y="{y:.1f}" width="{2*r}" height="{2*r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    elif shape == "triangle":
        pts = _poly_points(cx, cy, r * 1.15, 3, 0)
        body = f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    elif shape == "rhombus":
        pts = f"{cx},{cy-r} {cx+r},{cy} {cx},{cy+r} {cx-r},{cy}"
        body = f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    elif shape == "star5":
        pts = _poly_points(cx, cy, r * 1.15, 5, 0, inner_r=r * 0.5)
        body = f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    elif shape == "cross":
        t = r * 0.42
        body = (
            f'<rect x="{cx-t:.1f}" y="{cy-r:.1f}" width="{2*t:.1f}" height="{2*r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            f'<rect x="{cx-r:.1f}" y="{cy-t:.1f}" width="{2*r:.1f}" height="{2*t:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
    elif shape == "hexagon":
        pts = _poly_points(cx, cy, r, 6, 0)
        body = f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    elif shape == "pentagon":
        pts = _poly_points(cx, cy, r * 1.05, 5, 0)
        body = f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    elif shape == "ring":
        # Anillo: dos círculos concéntricos (no es el ítem de Raven, es un
        # "donut" geométrico simple).
        hole_r = r * 0.45
        body = (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{hole_r:.1f}" fill="{BG}" stroke="{stroke}" stroke-width="{max(sw*0.8,1.5):.1f}"/>'
        )
    elif shape == "clover4":
        # Flor de 4 lóbulos construida con círculos superpuestos (NO usa la
        # curva de pétalo entrelazado de ningún test comercial).
        lobe_r = r * 0.6
        off = r * 0.55
        lobes = [(cx, cy - off), (cx + off, cy), (cx, cy + off), (cx - off, cy)]
        body = "".join(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{lobe_r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            for x, y in lobes
        )
        body += f'<circle cx="{cx}" cy="{cy}" r="{lobe_r*0.5:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    elif shape == "halfmoon":
        # Media luna: un círculo al que se le "muerde" un trozo con un
        # segundo círculo del color de fondo.
        bite_r = r * 0.86
        bite_cx = cx + r * 0.5
        body = (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            f'<circle cx="{bite_cx:.1f}" cy="{cy}" r="{bite_r:.1f}" fill="{BG}" stroke="{BG}" stroke-width="{sw}"/>'
        )
    elif shape == "dots3":
        # Tres puntos en arreglo triangular (forma propia, no presente en
        # el test de referencia).
        dot_r = max(r * 0.24, 3)
        pts = _poly_points(cx, cy, r * 0.62, 3, 0)
        coords = [tuple(map(float, p.split(','))) for p in pts.split(' ')]
        body = "".join(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot_r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            for x, y in coords
        )
    else:
        raise ValueError(f"shape desconocida: {shape}")

    return g_open + body + g_close


# ---------------------------------------------------------------------------
# REGLAS DE ATRIBUTOS POR FILA/COLUMNA
# ---------------------------------------------------------------------------

def _pick(rule, palette, row, col):
    if rule == "const":
        return palette[0]
    if rule == "row":
        return palette[row % len(palette)]
    if rule == "col":
        return palette[col % len(palette)]
    if rule == "latin":
        return palette[(row + col) % len(palette)]
    if rule == "latin2":
        return palette[(row + 2 * col) % len(palette)]
    raise ValueError(f"rule desconocida: {rule}")


def _cell_attrs(cfg, row, col):
    shape = _pick(cfg["shape_rule"], cfg["shape_palette"], row, col)
    size = _pick(cfg["size_rule"], cfg["size_palette"], row, col)
    fill = _pick(cfg["fill_rule"], cfg["fill_palette"], row, col)
    rot_cfg = cfg.get("rotation", None)
    if rot_cfg is None:
        rotation = 0
    else:
        rotation = (rot_cfg.get("base", 0) + row * rot_cfg.get("row_step", 0) + col * rot_cfg.get("col_step", 0)) % 360
    return {"shape": shape, "size": size, "fill": fill, "rotation": rotation}


# ---------------------------------------------------------------------------
# RENDER: CELDA / ICONO / MATRIZ COMPLETA
# ---------------------------------------------------------------------------

def render_icon(attrs, dim=96):
    """SVG independiente (para usar como ícono de opción de respuesta)."""
    inner = shape_svg(attrs["shape"], attrs["size"], attrs["fill"], attrs["rotation"])
    return (
        f'<svg viewBox="0 0 100 100" width="{dim}" height="{dim}" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<rect x="1" y="1" width="98" height="98" rx="8" fill="#ffffff" stroke="#d8dce4" stroke-width="2"/>'
        f'{inner}'
        f'</svg>'
    )


def render_matrix(cells, cell_px=110, gap=10):
    """cells: lista de 9 dicts de attrs (row-major). La celda índice 8 (fila3,col3)
    se dibuja como un signo de interrogación."""
    n = 3
    total = n * cell_px + (n - 1) * gap + 2 * gap
    parts = [
        f'<svg viewBox="0 0 {total} {total}" width="{total}" height="{total}" '
        f'xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="0" y="0" width="{total}" height="{total}" fill="#ffffff"/>',
    ]
    for idx in range(9):
        row, col = divmod(idx, 3)
        x = gap + col * (cell_px + gap)
        y = gap + row * (cell_px + gap)
        parts.append(
            f'<rect x="{x}" y="{y}" width="{cell_px}" height="{cell_px}" '
            f'fill="#fbfbfd" stroke="#2a3550" stroke-width="2.5"/>'
        )
        if idx == 8:
            parts.append(
                f'<text x="{x + cell_px/2}" y="{y + cell_px/2 + 14}" '
                f'font-size="46" font-family="Arial, sans-serif" font-weight="700" '
                f'fill="#2a3550" text-anchor="middle">?</text>'
            )
        else:
            attrs = cells[idx]
            scale = cell_px / 100
            parts.append(
                f'<g transform="translate({x},{y}) scale({scale})">'
                f'{shape_svg(attrs["shape"], attrs["size"], attrs["fill"], attrs["rotation"])}'
                f'</g>'
            )
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# DISTRACTORES
# ---------------------------------------------------------------------------

FULL_SHAPES = ["circle", "square", "triangle", "rhombus", "star5", "cross",
               "hexagon", "pentagon", "ring", "clover4", "halfmoon", "dots3"]
FULL_SIZES = list(SIZE_PALETTE.keys())
FULL_FILLS = ["solid", "outline", "gray"]
FULL_ROTATIONS = [0, 30, 45, 90, 135, 180, 225, 270, 315]

# Periodo de simetría rotacional de cada forma, en grados: si una figura
# rota un múltiplo de su periodo, se ve EXACTAMENTE igual (ej. un cuadrado
# rotado 90° es indistinguible de uno sin rotar). Se usa para que el
# generador de distractores nunca produzca dos opciones que, aunque tengan
# atributos "distintos" en el código, se vean idénticas en pantalla.
SHAPE_SYMMETRY_PERIOD = {
    "circle": 1,     # cualquier rotación se ve igual
    "ring": 1,       # ídem (es un círculo con un agujero)
    "square": 90,
    "rhombus": 90,
    "cross": 90,
    "clover4": 90,
    "hexagon": 60,
    "pentagon": 72,
    "star5": 72,
    "triangle": 120,
    "dots3": 120,
    "halfmoon": 360,  # no tiene simetría rotacional
}


def _visual_key(attrs):
    """Firma "visual" de una figura: dos figuras con la misma firma se ven
    idénticas en pantalla, sin importar si sus atributos internos difieren
    (por ejemplo, rotation=0 y rotation=180 en un cuadrado)."""
    period = SHAPE_SYMMETRY_PERIOD.get(attrs["shape"], 360)
    norm_rotation = 0 if period <= 1 else attrs["rotation"] % period
    return (attrs["shape"], attrs["size"], attrs["fill"], norm_rotation)


def _other(value, palette):
    opts = [p for p in palette if p != value]
    return opts


def _generate_distractors(cfg, correct_attrs, n=7, rng=None):
    """Genera distractores visualmente distintos. Prioriza cambiar las
    dimensiones que sí varían dentro de la regla de la matriz (para que el
    distractor sea "razonable"), pero recurre al set completo de formas /
    tamaños / rellenos / rotaciones si no alcanzan combinaciones únicas."""
    rng = rng or random.Random()

    priority_dims = []
    if cfg["shape_rule"] != "const":
        priority_dims.append("shape")
    if cfg["size_rule"] != "const":
        priority_dims.append("size")
    if cfg["fill_rule"] != "const":
        priority_dims.append("fill")
    if cfg.get("rotation"):
        priority_dims.append("rotation")

    all_dims = ["shape", "size", "fill", "rotation"]
    full_palettes = {
        "shape": FULL_SHAPES,
        "size": FULL_SIZES,
        "fill": FULL_FILLS,
    }

    seen = {_visual_key(correct_attrs)}
    distractors = []

    attempts = 0
    max_attempts = 500
    while len(distractors) < n and attempts < max_attempts:
        attempts += 1
        new_attrs = dict(correct_attrs)

        # En los primeros intentos, preferir las dimensiones "relevantes" de
        # la regla; si ya se agotaron combinaciones razonables, usar todas.
        pool = priority_dims if (attempts < max_attempts * 0.4 and priority_dims) else all_dims
        n_changes = rng.choice([1, 1, 2, 2, 3])
        k = min(n_changes, len(pool))
        chosen_dims = rng.sample(pool, k=k) if k > 0 else []
        if not chosen_dims:
            chosen_dims = [rng.choice(all_dims)]

        for d in chosen_dims:
            if d == "rotation":
                choices = _other(correct_attrs["rotation"], FULL_ROTATIONS)
                new_attrs["rotation"] = rng.choice(choices)
            else:
                choices = _other(correct_attrs[d], full_palettes[d])
                if choices:
                    new_attrs[d] = rng.choice(choices)

        key = _visual_key(new_attrs)
        if key not in seen:
            seen.add(key)
            distractors.append(new_attrs)

    return distractors


# ---------------------------------------------------------------------------
# CONFIGURACIÓN DE LAS 12 MATRICES (dificultad progresiva)
# ---------------------------------------------------------------------------

MATRICES = [
    dict(  # 1 — más fácil: solo cambia el tamaño por columna y el relleno por fila
        text="Observa cómo cambian las figuras en la cuadrícula siguiendo un patrón. ¿Qué figura completa correctamente la serie?",
        shape_palette=["circle"], shape_rule="const",
        size_palette=["sm", "md", "lg"], size_rule="col",
        fill_palette=["outline", "gray", "solid"], fill_rule="row",
    ),
    dict(  # 2 — cuadrado latino de formas
        text="Cada fila y columna combina las mismas tres figuras en distinto orden. ¿Cuál es la figura faltante?",
        shape_palette=["circle", "square", "triangle"], shape_rule="latin",
        size_palette=["md"], size_rule="const",
        fill_palette=["solid"], fill_rule="const",
    ),
    dict(  # 3 — formas en latino + relleno por columna
        text="Las figuras cambian de forma y de relleno siguiendo dos reglas distintas. ¿Qué figura completa el patrón?",
        shape_palette=["square", "rhombus", "star5"], shape_rule="latin",
        size_palette=["md"], size_rule="const",
        fill_palette=["outline", "gray", "solid"], fill_rule="col",
    ),
    dict(  # 4 — tamaño en cuadrado latino + relleno por fila
        text="El tamaño de la figura cambia según una regla de filas y columnas, y el relleno varía por fila. ¿Cuál completa la serie?",
        shape_palette=["triangle"], shape_rule="const",
        size_palette=["sm", "md", "lg"], size_rule="latin",
        fill_palette=["solid", "gray", "outline"], fill_rule="row",
    ),
    dict(  # 5 — rotación progresiva
        text="La figura rota progresivamente siguiendo un patrón geométrico en la matriz 3x3. ¿Cuál figura completa la serie?",
        shape_palette=["triangle"], shape_rule="const",
        size_palette=["md"], size_rule="const",
        fill_palette=["solid"], fill_rule="const",
        rotation=dict(base=0, row_step=90, col_step=90),
    ),
    dict(  # 6 — dos reglas de forma/relleno independientes (latin y latin2)
        text="Cada figura combina una forma y un relleno que cambian según dos reglas distintas y simultáneas. ¿Cuál es la figura correcta?",
        shape_palette=["hexagon", "clover4", "star5"], shape_rule="latin",
        size_palette=["md"], size_rule="const",
        fill_palette=["solid", "outline", "gray"], fill_rule="latin2",
    ),
    dict(  # 7 — forma por columna + tamaño por fila
        text="Cada columna usa una figura distinta y el tamaño crece según la fila. ¿Qué figura falta?",
        shape_palette=["dots3", "ring", "pentagon"], shape_rule="col",
        size_palette=["sm", "md", "lg"], size_rule="row",
        fill_palette=["solid"], fill_rule="const",
    ),
    dict(  # 8 — tamaño latino + relleno latino2
        text="El tamaño y el relleno de los cuadrados cambian siguiendo dos progresiones distintas. ¿Cuál es la figura correcta?",
        shape_palette=["square"], shape_rule="const",
        size_palette=["sm", "md", "lg"], size_rule="latin",
        fill_palette=["outline", "gray", "solid"], fill_rule="latin2",
    ),
    dict(  # 9 — forma latino + tamaño por columna + relleno constante
        text="La forma cambia según filas y columnas, y el tamaño crece de izquierda a derecha. ¿Cuál es la respuesta correcta?",
        shape_palette=["clover4", "ring", "hexagon"], shape_rule="latin",
        size_palette=["sm", "md", "lg"], size_rule="col",
        fill_palette=["gray"], fill_rule="const",
    ),
    dict(  # 10 — forma latino2 + relleno por fila
        text="Cada figura cambia de forma siguiendo una progresión cruzada, y el relleno varía por fila. ¿Cuál completa la serie?",
        shape_palette=["dots3", "hexagon", "halfmoon"], shape_rule="latin2",
        size_palette=["md"], size_rule="const",
        fill_palette=["solid", "outline", "gray"], fill_rule="row",
    ),
    dict(  # 11 — tamaño por fila + relleno por columna + rotación leve
        text="El tamaño, el relleno y la orientación de la figura cambian de forma combinada. ¿Cuál es la figura que falta?",
        shape_palette=["rhombus"], shape_rule="const",
        size_palette=["sm", "md", "lg"], size_rule="row",
        fill_palette=["outline", "gray", "solid"], fill_rule="col",
        rotation=dict(base=0, row_step=45, col_step=0),
    ),
    dict(  # 12 — la más difícil: forma latino + tamaño latino2 + relleno por columna + rotación
        text="Esta es la matriz más compleja: la figura combina forma, tamaño, relleno y rotación siguiendo varias reglas a la vez. ¿Cuál es la figura que completa correctamente el patrón?",
        shape_palette=["clover4", "ring", "pentagon"], shape_rule="latin",
        size_palette=["sm", "md", "lg"], size_rule="latin2",
        fill_palette=["solid", "gray", "outline"], fill_rule="col",
        rotation=dict(base=0, row_step=30, col_step=30),
    ),
]


# ---------------------------------------------------------------------------
# API PRINCIPAL
# ---------------------------------------------------------------------------

def build_question(index, seed=None):
    """index: 1..12 (posición dentro de MATRICES). Devuelve dict con
    text, image_svg, options (dict ordenado "1".."8") y correct (key)."""
    cfg = MATRICES[index - 1]
    rng = random.Random(seed if seed is not None else index * 97 + 13)

    cells = [_cell_attrs(cfg, row, col) for row in range(3) for col in range(3)]
    correct_attrs = cells[8]  # fila3,col3 -> la celda "faltante" de la matriz

    distractors = _generate_distractors(cfg, correct_attrs, n=7, rng=rng)
    all_options = [correct_attrs] + distractors
    rng.shuffle(all_options)

    options = {}
    correct_key = None
    for i, attrs in enumerate(all_options, start=1):
        key = str(i)
        options[key] = render_icon(attrs)
        if attrs == correct_attrs:
            correct_key = key

    matrix_svg = render_matrix(cells)

    return {
        "text": f"Matriz {index}: {cfg['text']}",
        "image_svg": matrix_svg,
        "options": options,
        "correct": correct_key,
    }


def build_all_questions():
    return [build_question(i) for i in range(1, 13)]


if __name__ == "__main__":
    qs = build_all_questions()
    for q in qs:
        print(q["text"], "-> correct:", q["correct"], "| n options:", len(q["options"]))