"""Generate Jay's GitHub profile. Run from any directory with Python 3.10+."""

import argparse
import json
from datetime import date
from html import escape

from activity import SNAPSHOT, calendar_panel, refresh
from artwork import ART, BLUSH, PAPER, ROOT, box, path, text, write_svg
from panels import HISTORY, TOOLS, about, career, cover, headings, signature, toolkit
from projects import case_sheet, load_projects

ACCOUNT = "jaykakarla-dev"
REPO = f"https://github.com/{ACCOUNT}/{ACCOUNT}"
RAW = f"https://raw.githubusercontent.com/{ACCOUNT}/{ACCOUNT}/main/assets/studio/"
DESTINATIONS = [
    ("company", "Falconova", "https://falconova.com/", 151),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/jagadeesh-kakarla/", 146),
    ("repos", "Repositories", f"https://github.com/{ACCOUNT}?tab=repositories&type=source", 176),
    ("mail", "Email Jay", "mailto:info@falconova.com", 147),
]
ICONS = {
    "company": '<path d="M10 20L25 6H14l-7 7h7l-4 7Z" fill="#ff7778"/>',
    "linkedin": '<text x="4" y="21" font-family="Arial,sans-serif" font-weight="bold" font-size="23" fill="#ffd9d2">in</text>',
    "repos": path("M10 6l-7 7 7 7m9-14 7 7-7 7", BLUSH, 2),
    "mail": path("M2 5h23v16H2zM3 7l10.5 8L24 7", BLUSH, 1.8),
}


def button(name, title, width):
    layers = [
        box(1, 1, width - 2, 40, "#25131b", 7, 'stroke="#8a424f"'),
        '<g transform="translate(9 8)">' + ICONS[name] + "</g>",
        text(48, 27, title, 16, PAPER, weight=600),
    ]
    write_svg("link-" + name, width, 42, title, layers, fonts=False, frame=False)


def picture(name, alt, url=None):
    alt = escape(alt, quote=True)
    # GitHub resolves README img paths but a picture source needs an absolute URL.
    parts = ["<picture>"]
    if (ART / (name + "-still.svg")).exists():
        parts.append(
            f'  <source media="(max-width: 980px) and (prefers-reduced-motion: reduce)" srcset="{RAW}{name}-mobile-still.svg">'
        )
        parts.append(f'  <source media="(prefers-reduced-motion: reduce)" srcset="{RAW}{name}-still.svg">')
    parts.extend(
        [
            f'  <source media="(max-width: 980px)" srcset="{RAW}{name}-mobile.svg">',
            f'  <img src="./assets/studio/{name}.svg" width="100%" alt="{alt}">',
            "</picture>",
        ]
    )
    if url:
        parts = ['<a href="' + escape(url, quote=True) + '">', *parts, "</a>"]
    return "\n".join(parts)


def bar():
    links = ['<p align="center">']
    for slug, name, url, w in DESTINATIONS:
        links.append(
            f'  <a href="{escape(url, quote=True)}"><img src="./assets/studio/link-{slug}.svg" width="{w}" height="42" alt="{escape(name)}"></a>'
        )
    return "\n".join([*links, "</p>"])


def header(slug, name):
    return f'<a name="studio-{slug}"></a>\n<h2>\n' + picture("section-" + slug, name) + "\n</h2>"


def disclosure(summary, html):
    return "<details>\n<summary>" + escape(summary) + "</summary>\n\n" + html + "\n\n</details>"


def project_index(projects):
    # GitHub prefixes custom block IDs in its rendered HTML. The profile page
    # needs that exact fragment so a jump scrolls to the top of the artwork.
    items = [
        f'<li><a href="#user-content-case-{p.slug}">{escape(p.title)}</a> · {escape(p.category)}</li>' for p in projects
    ]
    return disclosure(f"Project index · {len(projects)} entries", "<ul>\n" + "\n".join(items) + "\n</ul>")


def build_readme(projects, data):
    count = sum(row[0] for row in data["active_days"].values())
    as_of = date.fromisoformat(data["as_of"]).strftime("%d %B %Y")
    content = [
        picture(
            "cover", "Jay Kakarla, AI and full-stack developer and founder of Falconova in Tirupati, India."
        ),
        bar(),
        header("about", "About Jay"),
        picture(
            "about",
            "I’m Jagadeesh “Jay” Kakarla. I build business software and AI workflows at Falconova. My experience on the sales floor shapes how I design software for the people using it.",
        ),
        header("work", "Selected projects"),
        project_index(projects),
    ]
    for p in projects:
        alt = p.title + ". " + p.summary + " " + ", ".join(p.stack) + ". " + p.action + "."
        content.extend(
            [
                f'<div id="case-{p.slug}">\n'
                + picture("project-" + p.slug, alt, p.url)
                + "\n</div>",
                disclosure(
                    p.title + " · project notes",
                    f'<p>{escape(p.detail)}</p>\n<p><a href="{escape(p.url, quote=True)}">{escape(p.action)} →</a></p>',
                ),
            ]
        )
    content.extend(
        [
            "[Browse my public repositories on GitHub →](https://github.com/jaykakarla-dev?tab=repositories&type=source)",
            header("experience", "Career notes"),
            picture(
                "career",
                " ".join(f"{when}. {org}, {role}. {detail}" for when, org, role, detail in HISTORY)
                + " Bachelor of Commerce, Gayathri Degree College, 2014–2017. Telugu, English, Hindi and Tamil.",
            ),
            header("toolkit", "Inside my toolkit"),
            picture("toolkit", " ".join(f"{name}. {a}. {b}." for kind, name, a, b in TOOLS)),
            header("activity", "On GitHub"),
            picture(
                "activity",
                f"GitHub public calendar through {as_of}. {count} contributions across {len(data['active_days'])} active days.",
            ),
            "[See the current contribution calendar on GitHub →](https://github.com/jaykakarla-dev?tab=overview#js-contribution-activity)",
            header("contact", "Get in touch"),
            "Have a storefront, billing workflow, or campaign you want to improve? Tell me how it works today and what you’d like to change.",
            bar(),
            picture(
                "signature", "Jay Kakarla · Founder of Falconova · Tirupati, India", "https://falconova.com/"
            ),
        ]
    )
    (ROOT / "README.md").write_text("\n\n".join(content) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh-activity",
        action="store_true",
        help="Fetch the current public GitHub calendar before rendering.",
    )
    args = parser.parse_args()
    projects = load_projects()
    if args.refresh_activity:
        refresh()
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    for small in [False, True]:
        cover(small)
        headings(small)
        about(small)
        for project in projects:
            case_sheet(project, small)
        career(small)
        toolkit(small)
        calendar_panel(data, small)
        signature(small)
    for slug, name, _, width in DESTINATIONS:
        button(slug, name, width)
    build_readme(projects, data)


if __name__ == "__main__":
    main()
