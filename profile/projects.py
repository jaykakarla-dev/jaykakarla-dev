"""Build project case sheets from the public project catalogue."""

import json
import re
from dataclasses import dataclass
from textwrap import wrap
from urllib.parse import urlsplit

from artwork import (
    MEDIA,
    MONO,
    PAPER,
    PROFILE,
    SIGNAL,
    SOFT,
    arrow,
    box,
    chips,
    dot,
    grid,
    group,
    image,
    label,
    line,
    text,
    title,
    write_svg,
)
from panels import file_name


@dataclass(frozen=True)
class Project:
    slug: str
    title: str
    category: str
    image: str
    window: str
    url: str
    action: str
    summary: str
    stack: list[str]
    stages: list[str]
    detail: str


def load_projects():
    rows = json.loads((PROFILE / "projects.json").read_text(encoding="utf-8"))
    projects = [Project(**row) for row in rows]
    if len({p.slug for p in projects}) != len(projects):
        raise ValueError("Each project needs a unique slug.")
    for p in projects:
        url = urlsplit(p.url)
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError(f"{p.slug} needs a public HTTPS destination.")
        if not re.fullmatch(r"[a-z0-9-]+", p.slug) or not re.fullmatch(r"[a-z0-9-]+\.webp", p.image):
            raise ValueError("Use a lowercase filename for the project and its image.")
        if not (MEDIA / p.image).is_file() or len(p.stages) != 3:
            raise ValueError(f"Check the screenshot and workflow stages for {p.slug}.")
    return projects


def project_window(p, x, y, w, h):
    bar = 32
    parts = [
        box(x + 8, y - 8, w, h + 3, "#331721", 9, 'stroke="#934454"'),
        box(x, y, w, h, "#21181d", 9, 'stroke="#ad6570"'),
        box(x + 1, y + 1, w - 2, bar, "#302029", 8),
    ]
    for i, color in enumerate(["#ff5661", "#a44e60", "#68414c"]):
        parts.append(dot(x + 16 + 12 * i, y + 16, 3.2, color))
    parts.append(text(x + w - 13, y + 21, p.window, 15, "#efd9d8", face=MONO, anchor="end"))
    defs = f'<clipPath id="screen"><rect x="{x + 2}" y="{y + bar}" width="{w - 4}" height="{h - bar - 2}" rx="3"/></clipPath>'
    contents = [image(p.image, x + 2, y + bar, w - 4, h - bar - 2, "xMidYMin slice")]
    parts.append(group(contents, 'clip-path="url(#screen)"'))
    parts.append(line(x + 1, y + bar, x + w - 1, y + bar, "#865360"))
    return parts, defs


def stages(p, x, y, w, small):
    start = x + 18
    end = x + w - 18
    middle = (start + end) / 2
    parts = [line(start, y, end, y, "#71434d", 1.6)]
    for i, (cx, name) in enumerate(zip([start, middle, end], p.stages)):
        align = ["start", "middle", "end"][i]
        parts.extend(
            [
                dot(cx, y, 4, "#32151f", 'stroke="#de737c" stroke-width="1.6"'),
                text(cx + [-3, 0, 3][i], y + 27, name, 17 if small else 16, SOFT, face=MONO, anchor=align),
            ]
        )
    parts.append(
        group([dot(start, y, 7, SIGNAL, 'opacity=".25"'), dot(start, y, 3.5, "#ffe8cc")], 'class="progress"')
    )
    dist = end - start
    css = (
        f"@keyframes process{{0%,9%{{transform:translateX(0);opacity:1}}36%,47%{{transform:translateX({dist / 2}px);opacity:1}}"
        f"76%,89%{{transform:translateX({dist}px);opacity:1}}95%{{transform:translateX({dist}px);opacity:0}}"
        f"96%{{transform:translateX(0);opacity:0}}100%{{transform:translateX(0);opacity:1}}}}"
        ".progress{animation:process 7.5s ease-in-out infinite}"
    )
    return parts, css


def case_sheet(p, small):
    w = 480 if small else 1080
    title_lines = wrap(p.title, width=22 if small else 24, break_long_words=False)
    summary_lines = wrap(p.summary, width=38 if small else 49, break_long_words=False)
    fs = 50 if small else 58
    body_size = 22 if small else 23
    title_y = 88 if small else 112
    title_step = 48 if small else 56
    para_y = title_y + (len(title_lines) - 1) * title_step + (44 if small else 47)
    last = para_y + (len(summary_lines) - 1) * 29
    ix, iy, iw, ih = (30, last + 28, 412, 194) if small else (618, 38, 421, 207)
    phase_y = iy + ih + 22
    rule_y = phase_y + 47 if small else max(last + 32, phase_y + 50)
    footer_height = 99 if small else 71
    h = int(rule_y + footer_height)
    x = 28 if small else 40
    parts = [
        grid(
            0 if small else 586, iy - 21 if small else 0, w if small else 494, (ih + 60) if small else rule_y
        ),
        label(x, 36 if small else 46, p.category.upper(), 16 if small else 17),
    ]
    for i, s in enumerate(title_lines):
        parts.append(title(x - 2, title_y + i * title_step, s, fs))
    for i, s in enumerate(summary_lines):
        parts.append(text(x, para_y + i * 29, s, body_size, SOFT))
    visual, defs = project_window(p, ix, iy, iw, ih)
    parts.extend(visual)
    flow, css = stages(p, ix, phase_y, iw, small)
    parts.extend(flow)
    parts.extend(
        [
            line(x, rule_y, w - x, rule_y, "#75404b"),
            chips(x, rule_y + (30 if small else 43), p.stack, 16 if small else 17),
        ]
    )
    ay = rule_y + (78 if small else 44)
    parts.extend(
        [
            text(w - x - 28, ay, p.action, 21 if small else 22, PAPER, weight=600, anchor="end"),
            arrow(w - x - 15, ay - 9),
        ]
    )
    write_svg(
        file_name("project-" + p.slug, small),
        w,
        h,
        p.title,
        parts,
        definitions=defs,
        css=css,
        description=p.summary + " " + " → ".join(p.stages) + ". " + p.action + ".",
    )
