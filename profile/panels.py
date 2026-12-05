"""Artwork for the portrait, profile notes, professional record, and section titles."""

from math import cos, pi, sin
from random import Random

from artwork import (
    BLUSH,
    DISPLAY,
    MONO,
    PAPER,
    SIGNAL,
    SOFT,
    box,
    dot,
    grid,
    group,
    image,
    label,
    line,
    path,
    text,
    title,
    write_svg,
)

SECTIONS = {
    "about": ("About", "Jay.", "FALCONOVA  /  TIRUPATI"),
    "work": ("Selected", "projects.", "PUBLIC WEBSITES & SOURCE"),
    "experience": ("Career", "notes.", "EXPERIENCE  /  EDUCATION"),
    "toolkit": ("Inside my", "toolkit.", "ENGINEERING  /  OPERATIONS"),
    "activity": ("On", "GitHub.", "PUBLIC CONTRIBUTIONS"),
    "contact": ("Get in", "touch.", "PROJECT ENQUIRIES"),
}

HISTORY = [
    (
        "JAN 2024 – PRESENT",
        "Jubilant International",
        "IT Support Specialist",
        "Websites, reporting, and ERP workflows.",
    ),
    ("OCT 2022 – PRESENT", "Falconova", "Founder", "Business software, AI, and digital marketing."),
    (
        "MAY – SEP 2022",
        "Thyrocare Technologies",
        "Business Development Team Lead",
        "Led a team of 12 sales executives.",
    ),
    (
        "2016 – 2022",
        "Lenskart",
        "Sales Associate to Store Manager",
        "Trained colleagues on POS billing and inventory.",
    ),
]

TOOLS = [
    ("code", "Languages", "TypeScript · JavaScript", "Java · Python"),
    ("window", "Web interfaces", "React · Next.js", "WordPress · HTML · CSS"),
    ("database", "APIs & data", "Node.js · Express", "SQLite · REST APIs"),
    ("nodes", "AI workflows", "Agents · tool use", "Automation · human review"),
    ("receipt", "Business systems", "ERP · CRM · point of sale", "Billing · inventory"),
    ("signal", "Campaigns", "Google Ads · Meta Ads", "Budget planning · reporting"),
]


def file_name(base, small):
    return base + ("-mobile" if small else "")


def headings(small):
    w, h = (480, 78) if small else (1080, 96)
    theme = """
.heading-main{fill:#29151d}.heading-accent{fill:#aa2037}.heading-note{fill:#73505c}
@media(prefers-color-scheme:dark){.heading-main{fill:#fff2e5}.heading-accent{fill:#ff8686}.heading-note{fill:#d7a8ac}}
"""
    for slug, (roman, italic, note) in SECTIONS.items():
        x, y, fs = (10, 57, 47) if small else (12, 68, 60)
        heading_text = (
            f'<text x="{x}" y="{y}" font-size="{fs}" font-family="{DISPLAY}">'
            f'<tspan class="heading-main">{roman} </tspan><tspan class="heading-accent" font-style="italic">{italic}</tspan></text>'
        )
        parts = [heading_text]
        if not small:
            parts.append(
                text(w - 16, y - 4, note, 15, SOFT, face=MONO, spacing=1.5, anchor="end", css="heading-note")
            )
        parts.extend(
            [
                line(x, h - 5, w - 8, h - 5, "#81303c", 1.3),
                path(f"M{x} {h - 5}H{w - 8}", SIGNAL, 2.2, 'pathLength="100" class="trace"'),
            ]
        )
        write_svg(
            file_name("section-" + slug, small), w, h, roman + " " + italic, parts, css=theme, frame=False
        )


def corner(x, y, dx, dy):
    return path(f"M{x + dx * 21} {y}H{x}v{dy * 21}", "#eab5a9", 1.8)


def portrait_frame(small):
    if small:
        x, y, w, h = 201, 80, 252, 256
        cx, cy, r = 333, 205, 147
    else:
        x, y, w, h = 650, 51, 344, 324
        cx, cy, r = 816, 209, 191
    parts = []
    # The thin calibration ring sits behind the print and stays clear of the face.
    for rr, col in [(r + 17, "#7f3343"), (r, "#a7525d"), (r - 8, "#673746")]:
        parts.append(dot(cx, cy, rr, "none", f'stroke="{col}" stroke-width="1" opacity=".65"'))
    marks = []
    for i in range(50):
        a = 2 * pi * i / 50
        length = 7 if i % 5 == 0 else 3
        marks.append(
            line(
                round(cx + (r + 17) * cos(a), 2),
                round(cy + (r + 17) * sin(a), 2),
                round(cx + (r + 17 - length) * cos(a), 2),
                round(cy + (r + 17 - length) * sin(a), 2),
                "#e3898d",
                1.2,
            )
        )
    marks.extend([dot(cx, cy - r - 17, 3, "#ffe5c8"), dot(cx + r + 17, cy, 2.4, SIGNAL)])
    parts.append(group(marks, f'class="orbit" style="transform-origin:{cx}px {cy}px"'))
    # A photographic gate with clipped opposing corners. The portrait keeps its original rim light.
    shape = f"M{x + 22} {y}H{x + w}V{y + h - 24}l-24 24H{x}V{y + 22}Z"
    definitions = f'<clipPath id="photo-gate"><path d="{shape}"/></clipPath>'
    parts.append(
        group(
            [
                box(x, y, w, h, "url(#lamp)"),
                grid(x, y, w, h),
                image("jay.webp", x - 4, y - 11, w + 14, h * 1.42, "xMidYMin meet"),
                box(x, y + h * 0.67, w, h * 0.34, "url(#glass)"),
            ],
            'clip-path="url(#photo-gate)"',
        )
    )
    parts.extend(
        [path(shape, "#b66e70", 1.4), corner(x - 6, y - 6, 1, 1), corner(x + w + 6, y + h + 6, -1, -1)]
    )
    return parts, definitions


def cover(small):
    w, h = (480, 523) if small else (1080, 437)
    defs = (
        f'<radialGradient id="studio-light" cx="{0.78 if small else 0.72}" cy=".44" r=".75">'
        '<stop stop-color="#ad1b24"/><stop offset=".42" stop-color="#51141a"/>'
        '<stop offset="1" stop-color="#100e13"/></radialGradient>'
    )
    parts = [box(0, 0, w, h, "url(#studio-light)"), grid(w * 0.35, 0, w * 0.65, h)]
    rng = Random(19)
    for _ in range(100):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        parts.append(
            dot(
                round(x, 1),
                round(y, 1),
                round(rng.uniform(0.45, 1.1), 1),
                "#ffccc1",
                f'opacity="{rng.uniform(0.08, 0.35):.2f}"',
            )
        )
    px = 27 if small else 50
    parts.extend([line(px, 39, px + 29, 39, SIGNAL, 3), label(px + 41, 45, "FALCONOVA", 17, PAPER)])
    if not small:
        parts.extend([line(228, 28, 228, 51, "#8c4651"), label(248, 45, "TIRUPATI, INDIA", 15, "#dfbebf")])
    route = (
        "M118 270C183 272 167 248 199 238L261 202"
        if small
        else "M383 254C497 254 485 261 544 230S601 207 663 193L724 167"
    )
    parts.extend(
        [
            path(route, "#a64750", 1.3, 'opacity=".56"'),
            path(route, "#ff9d87", 2, 'pathLength="100" class="trace"'),
        ]
    )
    portrait, d = portrait_frame(small)
    parts.extend(portrait)
    defs += d
    if small:
        parts.extend(
            [
                title(22, 150, "Jay", 99),
                title(20, 240, "Kakarla.", 75, True),
                label(28, 286, "FOUNDER", 15, BLUSH),
                text(27, 316, "Falconova", 24),
                line(27, 352, 453, 352, "#913345", 1.3),
                title(26, 405, "AI & full-stack developer.", 42),
                text(28, 445, "I build business software and AI workflows.", 21, SOFT),
                label(28, 491, "TIRUPATI, INDIA", 16),
                label(454, 491, "@JAYKAKARLA-DEV", 15, SOFT, anchor="end"),
            ]
        )
    else:
        parts.extend(
            [
                title(45, 157, "Jay", 118),
                title(43, 283, "Kakarla.", 133, True),
                text(51, 330, "AI & full-stack developer", 33, PAPER, weight=600),
                text(52, 370, "Founder of Falconova", 26, SOFT),
                line(50, 395, 1027, 395, "#88414d", 1.3),
                label(52, 420, "BUSINESS SOFTWARE   /   AI WORKFLOWS   /   COMMERCE", 15, BLUSH),
                label(1028, 420, "@JAYKAKARLA-DEV", 15, SOFT, anchor="end"),
            ]
        )
        parts.extend(
            [
                label(609, 182, "AI", 13, "#d6a3a5"),
                line(613, 190, 646, 190, "#bb6a76"),
                label(1012, 272, "ERP", 13, "#e2acad"),
                line(992, 251, 1012, 251, "#bb6a76"),
            ]
        )
    write_svg(
        file_name("cover", small),
        w,
        h,
        "Jay Kakarla · AI and full-stack developer at Falconova",
        parts,
        definitions=defs,
    )


def about(small):
    w, h = (480, 650) if small else (1080, 319)
    bx, by, bw, bh = (22, 23, 436, 314) if small else (31, 30, 552, 259)
    parts = [
        box(bx, by, bw, bh, "#100f13", 10, 'stroke="#623541"'),
        box(bx + 1, by + 1, bw - 2, 41, "#24161e", 9),
        line(bx, by + 41, bx + bw, by + 41, "#673341"),
    ]
    for i, col in enumerate([SIGNAL, "#a94454", "#71313f"]):
        parts.append(dot(bx + 19 + 15 * i, by + 21, 4.2, col))
    parts.append(text(bx + bw - 17, by + 27, "jay@falconova  ~/studio", 16, SOFT, face=MONO, anchor="end"))
    rows = [
        ("cat name.txt", "Jagadeesh “Jay” Kakarla"),
        ("cat location.txt", "Tirupati, India"),
        ("cat focus.txt", "AI workflows & business software"),
    ]
    for i, (cmd, result) in enumerate(rows):
        yy = by + (76 if small else 66) + i * (82 if small else 65)
        parts.extend(
            [
                text(bx + 20, yy, "$", 19, SIGNAL, face=MONO),
                text(bx + 42, yy, cmd, 19, BLUSH, face=MONO),
                text(bx + 21, yy + 29, result, 22 if small else 23, PAPER, face=MONO),
            ]
        )
    parts.append(box(bx + 23, by + bh - 20, 9, 10, SIGNAL, 1, 'class="caret"'))
    px, py = (28, 395) if small else (623, 76)
    parts.extend(
        [
            label(px, py, "FROM THE SALES FLOOR", 16),
            title(px - 2, py + 59, "It starts at", 48),
            title(px - 2, py + 108, "the counter.", 54, True),
        ]
    )
    notes = ["A return at the till should make sense", "to the person balancing the books."]
    for i, note in enumerate(notes):
        parts.append(text(px, py + 157 + i * 29, note, 21, SOFT))
    write_svg(
        file_name("about", small), w, h, "Jay’s profile and the retail experience behind his software", parts
    )


def career(small):
    w, h = (480, 770) if small else (1080, 483)
    parts = []
    for i, (when, org, role, detail) in enumerate(HISTORY):
        y = (31 + i * 151) if small else (38 + i * 83)
        if i:
            parts.append(line(28, y - 19, w - 27, y - 19))
        if small:
            parts.extend(
                [
                    label(28, y + 4, when, 16),
                    title(26, y + 46, org, 37),
                    text(28, y + 79, role, 22, PAPER, weight=600),
                    text(28, y + 111, detail, 18, SOFT),
                ]
            )
        else:
            parts.extend(
                [
                    label(34, y + 11, when, 16),
                    title(283, y + 17, org, 38),
                    text(662, y + 4, role, 21, PAPER, weight=600),
                    text(662, y + 33, detail, 17, SOFT),
                ]
            )
    sy = 613 if small else 351
    parts.extend(
        [
            box(1, sy, w - 2, h - sy - 1, "#25151d"),
            line(0, sy, w, sy, "#81404e"),
            label(29, sy + 34, "EDUCATION", 16),
            title(28, sy + 77, "Bachelor of Commerce", 32 if small else 38),
            text(29, sy + 110, "Gayathri Degree College · 2014–2017", 19 if small else 22, SOFT),
        ]
    )
    if small:
        parts.append(text(29, sy + 138, "Telugu · English · Hindi · Tamil", 18, BLUSH))
    else:
        parts.extend(
            [
                label(662, sy + 38, "LANGUAGES", 16),
                text(662, sy + 83, "Telugu · English · Hindi · Tamil", 24, PAPER),
            ]
        )
    write_svg(
        file_name("career", small),
        w,
        h,
        "Jay’s career at Jubilant, Falconova, Thyrocare and Lenskart, and education",
        parts,
    )


def symbol(kind, x, y):
    shapes = {
        "code": ["M8 5l-6 6 6 6m9-12 6 6-6 6m-3-16-4 20"],
        "window": ["M2 3h21v17H2zM2 8h21"],
        "database": ["M2 5c0-5 20-5 20 0s-20 5-20 0zm0 0v12c0 5 20 5 20 0V5M2 11c0 5 20 5 20 0"],
        "nodes": ["M4 6l9 6 8-8m-8 8 7 7", "M2 4h4v4H2zM11 10h4v4h-4zM19 2h4v4h-4zM18 17h4v4h-4z"],
        "receipt": ["M3 2h17v19l-3-2-3 2-3-2-3 2-5-2zM7 7h9M7 12h8"],
        "signal": ["M2 20v-6h4v6zM10 20V9h4v11zM18 20V2h4v18z"],
    }
    return group(
        [path(d, BLUSH, 1.45, 'stroke-linecap="round" stroke-linejoin="round"') for d in shapes[kind]],
        f'transform="translate({x} {y})"',
    )


def toolkit(small):
    w, h = (480, 695) if small else (1080, 336)
    parts = []
    for i, (kind, name, first, second) in enumerate(TOOLS):
        if small:
            x = 23
            y = 18 + i * 111
            cw = 434
            ch = 102
            parts.extend(
                [
                    box(x, y, cw, ch, "#20151c", 7, 'stroke="#58303b"'),
                    symbol(kind, x + 15, y + 14),
                    title(x + 52, y + 35, name, 32),
                    text(x + 53, y + 64, first, 21, PAPER),
                    text(x + 53, y + 88, second, 19, SOFT),
                ]
            )
        else:
            x = 19 + (i % 3) * 350
            y = 18 + (i // 3) * 152
            parts.extend(
                [
                    box(x, y, 341, 144, "#20151c", 8, 'stroke="#58303b"'),
                    symbol(kind, x + 18, y + 16),
                    title(x + 18, y + 69, name, 34),
                    text(x + 18, y + 99, first, 21, PAPER),
                    text(x + 18, y + 125, second, 19, SOFT),
                ]
            )
    write_svg(
        file_name("toolkit", small),
        w,
        h,
        "Jay’s languages, web interfaces, APIs, AI workflows, business systems and campaigns",
        parts,
    )


def signature(small):
    w, h = (480, 205) if small else (1080, 182)
    parts = [grid(w * 0.59, 0, w * 0.41, h), box(w * 0.49, 0, w * 0.51, h, "url(#glass)")]
    for i in range(7):
        parts.append(
            path(
                f"M{w * 0.40} {h + 12 + i * 5}Q{w * 0.63} {-h * 0.16 + i * 5} {w + 34} {h * 0.52 + i * 5}",
                "#9e364d",
                1.3,
            )
        )
    parts.append(image("signature.png", 30, 30 if small else 45, 300 if small else 374, 68))
    if small:
        parts.extend(
            [text(32, 137, "Founder of Falconova", 24, PAPER), label(32, 174, "TIRUPATI, INDIA", 16)]
        )
    else:
        parts.extend(
            [
                label(646, 77, "FALCONOVA  /  TIRUPATI, INDIA", 17),
                text(646, 118, "info@falconova.com", 26, PAPER),
            ]
        )
    write_svg(file_name("signature", small), w, h, "Jay Kakarla · Falconova", parts, fonts=False)
