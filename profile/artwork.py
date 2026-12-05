"""Shared drawing primitives for the profile README's self-contained SVG images."""

from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
from pathlib import Path

PROFILE = Path(__file__).resolve().parent
ROOT = PROFILE.parent
MEDIA = PROFILE / "media"
ART = ROOT / "assets" / "studio"
INK, PAPER, SOFT = "#120f13", "#fff4e9", "#d6c7c5"
RED, SIGNAL, BLUSH, RULE = "#da202a", "#ff4c50", "#ff928a", "#633437"
DISPLAY = "Instrument,Georgia,serif"
SANS = "Arial,Helvetica,sans-serif"
MONO = "Consolas,Menlo,monospace"


@lru_cache
def data_uri(name: str) -> str:
    kind = {".woff2": "font/woff2", ".webp": "image/webp", ".png": "image/png"}
    file = MEDIA / name
    return "data:" + kind[file.suffix] + ";base64," + base64.b64encode(file.read_bytes()).decode("ascii")


def text(
    x,
    y,
    value,
    size=23,
    color=PAPER,
    *,
    face=SANS,
    weight=400,
    italic=False,
    anchor="start",
    spacing=None,
    css="",
):
    attrs = 'font-style="italic"' if italic else ""
    if spacing is not None:
        attrs += f' letter-spacing="{spacing}"'
    return (
        f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{color}" class="{css}" {attrs}>{escape(value)}</text>'
    )


def title(x, y, value, size=60, italic=False, color=PAPER):
    return text(x, y, value, size, color, face=DISPLAY, italic=italic)


def label(x, y, value, size=16, color=BLUSH, *, anchor="start"):
    return text(x, y, value, size, color, face=MONO, weight=600, spacing=1.25, anchor=anchor)


def box(x, y, w, h, color, radius=0, attrs=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}" {attrs}/>'


def path(d, color=RULE, width=1, attrs=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" {attrs}/>'


def line(x, y, endx, endy, color=RULE, width=1, attrs=""):
    return path(f"M{x} {y}L{endx} {endy}", color, width, attrs)


def dot(x, y, r, color, attrs=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" {attrs}/>'


def image(name, x, y, w, h, fit="xMidYMid meet"):
    return (
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
        f'preserveAspectRatio="{fit}" xlink:href="{data_uri(name)}"/>'
    )


def group(parts, attrs=""):
    return f"<g {attrs}>\n" + "\n".join(parts) + "\n</g>"


def grid(x, y, w, h, step=32):
    return box(x, y, w, h, f"url(#grid{step})")


def chips(x, baseline, values, size=17):
    parts = []
    for value in values:
        width = round(len(value) * size * 0.61 + 22)
        parts += [
            box(x, baseline - size - 5, width, size + 14, "#29171c", 5, 'stroke="#704047"'),
            text(x + 11, baseline, value, size, "#f2d7d3", face=MONO),
        ]
        x += width + 8
    return group(parts)


def arrow(x, y, color=BLUSH):
    return path(f"M{x} {y + 8}l12-12m-9 0h9v9", color, 2.4, 'stroke-linecap="round" stroke-linejoin="round"')


BASE_DEFS = """
<linearGradient id="matte" x2="1" y2=".6"><stop stop-color="#171416"/><stop offset=".50" stop-color="#1d1013"/><stop offset="1" stop-color="#420e14"/></linearGradient>
<linearGradient id="edge"><stop stop-color="#ff4d53"/><stop offset=".53" stop-color="#9c2738"/><stop offset="1" stop-color="#3c1822"/></linearGradient>
<radialGradient id="lamp" cx=".59" cy=".42" r=".72"><stop stop-color="#aa1b25"/><stop offset=".45" stop-color="#63151c"/><stop offset="1" stop-color="#1a1014"/></radialGradient>
<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#160e12" stop-opacity="0"/><stop offset=".42" stop-color="#170f13" stop-opacity=".02"/><stop offset="1" stop-color="#170d13" stop-opacity=".96"/></linearGradient>
<linearGradient id="runner"><stop stop-color="#792238" stop-opacity="0"/><stop offset=".83" stop-color="#fb435d"/><stop offset="1" stop-color="#ffd4bb"/></linearGradient>
<pattern id="grid32" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#cc6370" stroke-opacity=".13" stroke-width=".8"/></pattern>
"""

MOTION = """
@keyframes glow {0%,100%{opacity:.36}50%{opacity:1}}
@keyframes turn {from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes typecursor {0%,42%{opacity:1}60%,90%{opacity:.18}100%{opacity:1}}
@keyframes trace {0%{stroke-dashoffset:18;opacity:0}12%{opacity:.96}83%{opacity:.96}100%{stroke-dashoffset:-100;opacity:0}}
.pulse{animation:glow 4s ease-in-out infinite}
.caret{animation:typecursor 2.2s ease-in-out infinite}
.orbit{animation:turn 27s linear infinite}
.trace{animation:trace 7.2s linear infinite;stroke-dasharray:15 85}
"""


def write_svg(name, w, h, caption, parts, *, definitions="", css="", fonts=True, frame=True, description=""):
    faces = ""
    if fonts:
        for filename, style in [
            ("instrument-serif.woff2", "normal"),
            ("instrument-serif-italic.woff2", "italic"),
        ]:
            faces += (
                f"@font-face{{font-family:Instrument;font-style:{style};font-weight:400;"
                f"src:url('{data_uri(filename)}') format('woff2')}}\n"
            )
    style = (
        faces
        + MOTION
        + css
        + "\n@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"
    )
    contents = list(parts)
    if frame:
        contents = [
            box(0, 0, w, h, "url(#matte)"),
            *contents,
            box(0.65, 0.65, w - 1.3, h - 1.3, "none", 16, 'stroke="#63303a" stroke-width="1.3"'),
        ]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{escape(caption)}</title><desc id="desc">{escape(description or caption)}</desc>\n'
        f"<defs>\n<style>{style}</style>\n{BASE_DEFS}{definitions}\n"
        f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="{16 if frame else 0}"/></clipPath></defs>\n'
        + group(contents, 'clip-path="url(#frame)"')
        + "\n</svg>\n"
    )
    ART.mkdir(exist_ok=True, parents=True)
    (ART / (name + ".svg")).write_text(svg, encoding="utf-8", newline="\n")
    if any(f'class="{cls}"' in svg for cls in ("orbit", "trace", "caret", "progress", "pulse")):
        # Image documents do not consistently inherit the embedding page's motion setting.
        # The README selects this intrinsically still version with a <picture> media query.
        still = svg.replace("</style>", "\n*{animation:none!important;transition:none!important}</style>")
        (ART / (name + "-still.svg")).write_text(still, encoding="utf-8", newline="\n")
