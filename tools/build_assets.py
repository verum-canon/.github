"""Genera los SVG del perfil de la organización (profile/assets/*.svg).

Todo el texto se convierte a trazados con Geist (la tipografía de la marca), así los SVG no dependen
de fuentes instaladas ni de recursos externos. Las animaciones son CSS dentro del SVG y respetan
«reducir movimiento»: sin animación, cada imagen muestra su estado final.

Uso (desde la raíz de este repositorio, con Docker; las fuentes vienen de verum-web):

    docker run --rm -v "$PWD:/repo" -v "$PWD/../verum-web/node_modules/geist/dist/fonts:/fonts:ro" \
      -w /repo python:3.12-slim sh -c \
      "pip install -q fonttools==4.55.3 uharfbuzz==0.43.0 && python tools/build_assets.py"

Colores y tipografía: verum-web/brand/README.md.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

# Paleta de la marca (modo oscuro).
BG, SURFACE, LINE = "#09090B", "#121215", "#27272A"
TEXT, MUTED = "#FAFAFA", "#A1A1AA"
ACTION, TRUTH, REVIEW = "#3B82F6", "#10B981", "#F59E0B"


def num(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


class Font:
    """Una fuente TrueType: mide texto y lo convierte en un trazado SVG."""

    def __init__(self, path: Path):
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        self.hb_font = hb.Font(hb.Face(path.read_bytes()))

    def _shape(self, text: str):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {"kern": True, "liga": False})
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        shaped = self._shape(text)
        return sum(p.x_advance for _, p in shaped) * size / self.upm + tracking * len(shaped)

    def path(self, text: str, size: float, x: float, y: float, tracking: float = 0.0) -> str:
        """Trazado del texto con la línea base en (x, y). `tracking` va en píxeles."""
        scale = size / self.upm
        cursor = x
        parts = []
        for info, pos in self._shape(text):
            pen = SVGPathPen(self.glyphs, ntos=num)
            transform = (scale, 0, 0, -scale, cursor + pos.x_offset * scale, y - pos.y_offset * scale)
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, transform))
            commands = pen.getCommands()
            if commands:
                parts.append(commands)
            cursor += pos.x_advance * scale + tracking
        return " ".join(parts)


def icon_path(icons: Path, slug: str) -> str:
    return re.search(r'<path d="([^"]+)"', (icons / f"{slug}.svg").read_text(encoding="utf-8")).group(1)


# Cilindro de base de datos (Dolt no tiene logo en simple-icons), en una cuadrícula de 24.
DATABASE_ICON = (
    "M12 3c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3Zm8 5.5v4c0 1.7-3.6 3-8 3s-8-1.3-8-3v-4"
    "c0 1.7 3.6 3 8 3s8-1.3 8-3Zm0 6.5v3c0 1.7-3.6 3-8 3s-8-1.3-8-3v-3c0 1.7 3.6 3 8 3s8-1.3 8-3Z"
)

REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def svg(width: int, height: int, title: str, desc: str, body: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-labelledby="t d"><title id="t">{title}</title>'
        f'<desc id="d">{desc}</desc><style>{style}{REDUCED_MOTION}</style>{body}</svg>\n'
    )


# --------------------------------------------------------------------------------------------
# Encabezado: marca «Vértice» + nombre + lema, con la red de preguntas que converge en el punto.
# --------------------------------------------------------------------------------------------


def build_header(fonts: dict[str, Font]) -> str:
    w, h = 880, 270
    semibold, medium, regular, mono = fonts["semibold"], fonts["medium"], fonts["regular"], fonts["mono"]

    word = "verum"
    word_size = 104
    word_d = semibold.path(word, word_size, 196, 132, tracking=-0.035 * word_size)

    line1 = "Que una cifra de negocio no la improvise un modelo."
    line2 = "Definiciones versionadas, aprobadas por personas"
    line3 = "y consultables por agentes de IA."
    assert medium.width(line1, 23) < 590, "el lema se sale hacia la red"
    assert regular.width(line2, 15) < 590
    l1 = medium.path(line1, 23, 56, 196)
    l2 = regular.path(line2, 15, 56, 226)
    l3 = regular.path(line3, 15, 56, 247)

    tag = "DEFINICIONES GOBERNADAS"
    tag_d = mono.path(tag, 11, 56, 40, tracking=1.6)

    # La red: cinco consultas que convergen en el punto verde (la verdad aprobada).
    ax, ay = 776, 135
    sources = [(668, 40), (640, 108), (640, 170), (668, 232), (776, 252)]
    lines = ""
    for i, (sx, sy) in enumerate(sources):
        d = f"M{sx} {sy} L{ax} {ay}"
        lines += (
            f'<path d="{d}" stroke="{LINE}" stroke-width="1.5" fill="none"/>'
            f'<circle cx="{sx}" cy="{sy}" r="3.5" fill="{BG}" stroke="#3F3F46" stroke-width="1.5"/>'
            f'<path class="travel" style="animation-delay:{i * 0.55:.2f}s" d="{d}" pathLength="100" '
            f'stroke="{ACTION}" stroke-width="2.5" fill="none"/>'
        )

    style = f"""
.draw{{stroke-dasharray:1;animation:draw .9s cubic-bezier(.65,0,.35,1) .15s backwards}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
.drop{{animation:drop .7s cubic-bezier(.34,1.56,.64,1) 1s backwards}}
@keyframes drop{{from{{transform:translateY(-22px);opacity:0}}to{{transform:none;opacity:1}}}}
.ring{{opacity:0;transform-box:fill-box;transform-origin:center;animation:ring 4.4s ease-out 1.9s infinite}}
@keyframes ring{{0%{{opacity:.7;transform:scale(1)}}35%,100%{{opacity:0;transform:scale(3.2)}}}}
.name{{animation:rise .8s ease-out .5s backwards}}
@keyframes rise{{from{{opacity:0;transform:translateX(-10px)}}to{{opacity:1;transform:none}}}}
.fade{{animation:fade .9s ease-out 1.1s backwards}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
.travel{{stroke-dasharray:9 100;stroke-linecap:butt;animation:travel 3.3s ease-in-out infinite}}
@keyframes travel{{0%{{stroke-dashoffset:9;opacity:1}}38%{{stroke-dashoffset:-100;opacity:1}}39%,100%{{stroke-dashoffset:-100;opacity:0}}}}
.core{{animation:core 3.3s ease-out 1.3s infinite;transform-box:fill-box;transform-origin:center}}
@keyframes core{{0%,30%{{transform:scale(1)}}40%{{transform:scale(1.35)}}55%,100%{{transform:scale(1)}}}}
"""

    # La marca, a escala 1.75 (viewBox original de 64): dos líneas que convergen y un punto.
    mark = f"""
<g transform="translate(60 56) scale(1.9)">
  <path class="draw" pathLength="1" d="M11 10 32 45" stroke="{TEXT}" stroke-width="7" stroke-linecap="round" fill="none"/>
  <path class="draw" pathLength="1" d="M53 10 32 45" stroke="{TEXT}" stroke-width="7" stroke-linecap="round" fill="none"/>
  <circle class="ring" cx="32" cy="52" r="8" fill="none" stroke="{TRUTH}" stroke-width="2"/>
  <circle class="drop" cx="32" cy="52" r="8" fill="{TRUTH}"/>
</g>"""

    body = f"""
<defs>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{LINE}"/></pattern>
  <radialGradient id="glow" cx="{ax}" cy="{ay}" r="190" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{TRUTH}" stop-opacity=".22"/><stop offset="1" stop-color="{TRUTH}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glow2" cx="60" cy="0" r="380" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{ACTION}" stop-opacity=".14"/><stop offset="1" stop-color="{ACTION}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="fadeLeft" x1="0" x2="1"><stop offset=".25" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <mask id="dotmask"><rect width="{w}" height="{h}" fill="url(#fadeLeft)"/></mask>
  <clipPath id="card"><rect width="{w}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#card)">
  <rect width="{w}" height="{h}" fill="{BG}"/>
  <rect width="{w}" height="{h}" fill="url(#dots)" mask="url(#dotmask)" opacity=".8"/>
  <rect width="{w}" height="{h}" fill="url(#glow2)"/>
  <rect width="{w}" height="{h}" fill="url(#glow)"/>
  <g class="fade">{lines}</g>
  <circle class="core" cx="{ax}" cy="{ay}" r="9" fill="{TRUTH}"/>
  <circle cx="{ax}" cy="{ay}" r="15" fill="none" stroke="{TRUTH}" stroke-opacity=".35" stroke-width="1.5"/>
</g>
<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="17.5" fill="none" stroke="{LINE}" stroke-width="1.5"/>
<path class="fade" d="{tag_d}" fill="{MUTED}"/>
{mark}
<path class="name" d="{word_d}" fill="{TEXT}"/>
<path class="fade" d="{l1}" fill="{TEXT}"/>
<path class="fade" d="{l2} {l3}" fill="{MUTED}"/>
"""
    return svg(
        w, h,
        "verum",
        "El logo de Verum, dos líneas que convergen en un punto verde, junto al nombre verum y el lema: "
        "que una cifra de negocio no la improvise un modelo.",
        body, style,
    )


# --------------------------------------------------------------------------------------------
# Flujo: gobernar (proponer, aprobar, publicar) y consultar (preguntar, leer, calcular, responder).
# --------------------------------------------------------------------------------------------

GLYPHS = {
    "plus": "M0 -5.5V5.5M-5.5 0H5.5",
    "pause": "M-3 -5V5M3 -5V5",
    "check": "M-5.5 0.5L-1.8 4.2L5.5 -4",
    "arrow": "M-5.5 0H5.5M1 -4.5L5.5 0L1 4.5",
    "rows": "M-5.5 -4H5.5M-5.5 0H5.5M-5.5 4H5.5",
    "equal": "M-5 -2.6H5M-5 2.6H5",
}


def build_flow(fonts: dict[str, Font]) -> str:
    w, h = 880, 300
    semibold, regular, mono = fonts["semibold"], fonts["regular"], fonts["mono"]
    left, right = 40, 840
    node_h = 68

    rows = [
        {
            "label": "GOBERNAR", "hint": "cambiar una definición", "y": 58, "width": 200,
            "nodes": [
                ("Propone", "una persona", ACTION, "plus"),
                ("Aprueba", "otra persona", REVIEW, "pause"),
                ("Publica", "versión nueva", TRUTH, "check"),
            ],
        },
        {
            "label": "CONSULTAR", "hint": "responder una pregunta", "y": 188, "width": 176,
            "nodes": [
                ("Pregunta", "el agente", ACTION, "arrow"),
                ("Lee", "datos reales", ACTION, "rows"),
                ("Calcula", "decimal exacto", ACTION, "equal"),
                ("Responde", "versión + recibo", TRUTH, "check"),
            ],
        },
    ]

    body = ""
    for r_i, row in enumerate(rows):
        y, nw, nodes = row["y"], row["width"], row["nodes"]
        gap = (right - left - nw * len(nodes)) / (len(nodes) - 1)
        label = semibold.path(row["label"], 12.5, left, y - 18, tracking=1.8)
        hint = regular.path("·  " + row["hint"], 12.5, left + semibold.width(row["label"], 12.5, 1.8) + 8, y - 18)
        body += f'<path d="{label}" fill="{TEXT}"/><path d="{hint}" fill="{MUTED}"/>'

        for i, (title, sub, color, glyph) in enumerate(nodes):
            x = left + i * (nw + gap)
            cy = y + node_h / 2
            assert semibold.width(title, 16) < nw - 66, title
            assert regular.width(sub, 13) < nw - 66, sub
            last = i == len(nodes) - 1
            flash = f' class="settle" style="animation-delay:{(len(nodes) - 1) * 0.8:.1f}s"' if last else ""
            body += f"""
<g>
  <rect x="{x}" y="{y}" width="{nw}" height="{node_h}" rx="14" fill="{SURFACE}" stroke="{LINE}" stroke-width="1.5"{flash}/>
  <circle cx="{x + 32}" cy="{cy}" r="16" fill="{color}" fill-opacity=".14"/>
  <path d="{GLYPHS[glyph]}" transform="translate({x + 32} {cy})" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  <path d="{semibold.path(title, 16, x + 58, cy - 3)}" fill="{TEXT}"/>
  <path d="{regular.path(sub, 13, x + 58, cy + 17)}" fill="{MUTED}"/>
</g>"""
            if not last:
                x1, x2 = x + nw + 6, x + nw + gap - 6
                d = f"M{num(x1)} {cy} H{num(x2)}"
                head = f"M{num(x2 - 6)} {cy - 5} L{num(x2)} {cy} L{num(x2 - 6)} {cy + 5}"
                body += (
                    f'<path d="{d}" stroke="#3F3F46" stroke-width="1.5" fill="none"/>'
                    f'<path d="{head}" stroke="#3F3F46" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
                    f'<path class="pulse" style="animation-delay:{i * 0.8:.1f}s" d="{d}" pathLength="100" '
                    f'stroke="{nodes[i + 1][2] if nodes[i + 1][2] != ACTION else ACTION}" stroke-width="3" fill="none"/>'
                )

    style = f"""
.pulse{{stroke-dasharray:22 100;animation:pulse 4.4s ease-in-out infinite}}
@keyframes pulse{{0%{{stroke-dashoffset:22;opacity:1}}15%{{stroke-dashoffset:-100;opacity:1}}16%,100%{{stroke-dashoffset:-100;opacity:0}}}}
.settle{{animation:settle 4.4s ease-out infinite}}
@keyframes settle{{0%{{stroke:{LINE}}}4%{{stroke:{TRUTH}}}22%,100%{{stroke:{LINE}}}}}
"""
    # `settle` empieza cuando la ficha llega al último nodo: el retraso se calcula por fila.
    return svg(
        w, h,
        "Cómo funciona Verum",
        "Gobernar: una persona propone, otra persona aprueba y se publica una versión nueva. "
        "Consultar: el agente pregunta, Verum lee los datos reales, calcula con decimales exactos y "
        "responde con la versión y un recibo.",
        body, style,
    )


# --------------------------------------------------------------------------------------------
# Stack: las tecnologías por capa, con su logo.
# --------------------------------------------------------------------------------------------

STACK = [
    ("Núcleo", "gateway, API y MCP", [("Rust", "rust", "#DEA584"), ("MCP", "modelcontextprotocol", "#FAFAFA")]),
    ("Datos", "definiciones y consultas", [("Dolt", None, "#29E3C1"), ("PostgreSQL", "postgresql", "#6B93E8"), ("Supabase", "supabase", "#3FCF8E")]),
    ("Web", "cliente de gobernanza", [("Next.js", "nextdotjs", "#FAFAFA"), ("React", "react", "#61DAFB"), ("TypeScript", "typescript", "#4A90E2"), ("Vercel", "vercel", "#FAFAFA")]),
    ("Agentes", "conexión y pruebas", [("Claude", "anthropic", "#D97757"), ("Gemini", "googlegemini", "#9B86C8")]),
    ("Herramientas", "todo corre en contenedores", [("Docker", "docker", "#4C8DFF"), ("Python", "python", "#4B8BBE"), ("GitHub Actions", "githubactions", "#5AA2FF")]),
]


def build_stack(fonts: dict[str, Font], icons: Path) -> str:
    w = 880
    semibold, medium, regular = fonts["semibold"], fonts["medium"], fonts["regular"]
    row_h, top, chip_h = 64, 28, 38
    h = top * 2 + row_h * len(STACK) - 14
    left, chips_x, right = 40, 232, 840

    body = ""
    order = 0
    for r_i, (name, hint, chips) in enumerate(STACK):
        y = top + r_i * row_h
        cy = y + chip_h / 2
        accent = [ACTION, TRUTH, TEXT, REVIEW, MUTED][r_i]
        body += (
            f'<rect x="{left}" y="{cy - 14}" width="3" height="28" rx="1.5" fill="{accent}"/>'
            f'<path d="{semibold.path(name, 16, left + 16, cy - 1)}" fill="{TEXT}"/>'
            f'<path d="{regular.path(hint, 12.5, left + 16, cy + 17)}" fill="{MUTED}"/>'
        )
        x = chips_x
        for label, slug, color in chips:
            text_w = medium.width(label, 14.5)
            chip_w = 14 + 18 + 10 + text_w + 18
            assert x + chip_w <= right + 1, f"{label} no cabe en la fila {name}"
            d_icon = DATABASE_ICON if slug is None else icon_path(icons, slug)
            body += f"""
<g class="chip" style="animation-delay:{0.15 + order * 0.07:.2f}s">
  <rect x="{num(x)}" y="{y}" width="{num(chip_w)}" height="{chip_h}" rx="11" fill="{SURFACE}" stroke="{LINE}" stroke-width="1.5"/>
  <path d="{d_icon}" transform="translate({num(x + 14)} {y + (chip_h - 18) / 2}) scale(.75)" fill="{color}"/>
  <path d="{medium.path(label, 14.5, x + 42, cy + 5)}" fill="{TEXT}"/>
</g>"""
            x += chip_w + 10
            order += 1
        if r_i < len(STACK) - 1:
            body += f'<path d="M{left} {y + row_h - 13} H{right}" stroke="{LINE}" stroke-opacity=".6" stroke-width="1"/>'

    style = """
.chip{animation:chip .6s cubic-bezier(.2,.8,.2,1) backwards}
@keyframes chip{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
"""
    names = ", ".join(c[0] for _, _, chips in STACK for c in chips)
    return svg(
        w, h,
        "El stack de Verum",
        f"Tecnologías de Verum por capa: {names}.",
        body, style,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fonts", type=Path, default=Path("/fonts"), help="carpeta dist/fonts de Geist")
    parser.add_argument("--icons", type=Path, default=Path("tools/icons"))
    parser.add_argument("--out", type=Path, default=Path("profile/assets"))
    args = parser.parse_args()

    fonts = {
        "semibold": Font(args.fonts / "geist-sans" / "Geist-SemiBold.ttf"),
        "medium": Font(args.fonts / "geist-sans" / "Geist-Medium.ttf"),
        "regular": Font(args.fonts / "geist-sans" / "Geist-Regular.ttf"),
        "mono": Font(args.fonts / "geist-mono" / "GeistMono-Medium.ttf"),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    outputs = {
        "header.svg": build_header(fonts),
        "flow.svg": build_flow(fonts),
        "stack.svg": build_stack(fonts, args.icons),
    }
    for name, content in outputs.items():
        (args.out / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"{name}: {len(content) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
