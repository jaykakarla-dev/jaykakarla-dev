"""Read GitHub's public calendar for this account and render a dated activity panel."""

import json
import re
from datetime import UTC, date, datetime, timedelta
from html.parser import HTMLParser
from urllib.request import Request, urlopen

from artwork import (
    BLUSH,
    MONO,
    PAPER,
    PROFILE,
    SOFT,
    box,
    label,
    text,
    title,
    write_svg,
)
from panels import file_name

ACCOUNT = "jaykakarla-dev"
SNAPSHOT = PROFILE / "activity.json"
COLORS = ["#33242c", "#853141", "#bc334b", "#ec4052", "#ff8c86"]


class PublicCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.labels = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs:
            self.cells[attrs["id"]] = (attrs["data-date"], int(attrs["data-level"]))
        if tag == "tool-tip":
            self.tooltip = attrs.get("for")

    def handle_data(self, data):
        if self.tooltip:
            self.labels[self.tooltip] = self.labels.get(self.tooltip, "") + data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tooltip = None


def refresh(as_of=None):
    today = as_of or datetime.now(UTC).date()
    first = today.replace(month=1, day=1)
    url = f"https://github.com/users/{ACCOUNT}/contributions?from={first}&to={today}"
    req = Request(url, headers={"User-Agent": "GitHub public profile artwork", "Accept-Language": "en-US"})
    parser = PublicCalendar()
    with urlopen(req, timeout=30) as response:
        parser.feed(response.read().decode("utf-8"))
    data = {}
    for key, (d, level) in parser.cells.items():
        if first.isoformat() <= d <= today.isoformat():
            match = re.match(
                r"(No|[\d,]+) contributions? on ", parser.labels.get(key, "").strip(), re.IGNORECASE
            )
            if not match or not 0 <= level <= 4:
                raise ValueError(f"Cannot verify the public calendar cell for {d}. Snapshot retained.")
            number = match.group(1)
            data[d] = [0 if number.lower() == "no" else int(number.replace(",", "")), level]
    if len(data) != (today - first).days + 1:
        raise ValueError("GitHub returned an incomplete calendar. Snapshot retained.")
    info = {
        "as_of": str(today),
        "source": url,
        "active_days": {d: v for d, v in sorted(data.items()) if v[0] > 0},
    }
    temp = SNAPSHOT.with_suffix(".tmp")
    temp.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    temp.replace(SNAPSHOT)


def calendar_panel(data, small):
    today = date.fromisoformat(data["as_of"])
    first = today.replace(month=1, day=1)
    sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    active = data["active_days"]
    total = sum(values[0] for values in active.values())
    w, h = (480, 391) if small else (1080, 267)
    x = 28 if small else 38
    parts = [
        label(x, 38, "PUBLIC CONTRIBUTIONS", 16),
        title(x - 1, 97 if small else 108, str(total), 65 if small else 79),
        text(
            x + 87 if small else x + 104,
            87 if small else 92,
            "across " + str(len(active)) + " active " + ("day" if len(active) == 1 else "days"),
            23 if small else 28,
            PAPER,
        ),
    ]
    description = f"Public contributions from {first} to {today}. {total} contributions across {len(active)} active days."
    if not small:
        parts.extend(
            [
                label(1036, 52, "SNAPSHOT", 15, anchor="end"),
                text(1036, 83, today.strftime("%d %b %Y"), 22, SOFT, face=MONO, anchor="end"),
            ]
        )
    # Split mobile into half-years; each month is placed using its actual first day.
    if small:
        for half, start_month in enumerate([1, 7]):
            start = date(today.year, start_month, 1)
            if start > today:
                break
            finish = min(today, date(today.year, 6 if half == 0 else 12, 30 if half == 0 else 31))
            base = start - timedelta(days=(start.weekday() + 1) % 7)
            parts.extend(
                heatmap(
                    start,
                    finish,
                    base,
                    x,
                    151 + half * 111,
                    15.3,
                    10,
                    [start_month, start_month + 2, start_month + 4],
                    active,
                )
            )
        parts.append(text(x, h - 23, "Snapshot · " + today.strftime("%d %b %Y"), 18, SOFT, face=MONO))
    else:
        parts.extend(heatmap(first, today, sunday, x, 151, 18.5, 11, [1, 3, 5, 7, 9, 11], active))
        parts.append(text(x, h - 18, "Source  /  github.com/" + ACCOUNT, 17, SOFT, face=MONO))
    write_svg(file_name("activity", small), w, h, "Public GitHub activity", parts, description=description)


def heatmap(start, finish, base, x, y, pitch, row_pitch, months, active):
    parts = []
    for month in months:
        d = date(start.year, month, 1)
        if d <= finish:
            parts.append(
                label(x + ((d - base).days // 7) * pitch, y - 12, d.strftime("%b").upper(), 14, BLUSH)
            )
    for i in range((finish - start).days + 1):
        day = start + timedelta(days=i)
        row = (day.weekday() + 1) % 7
        col = (day - base).days // 7
        level = active.get(str(day), [0, 0])[1]
        parts.append(
            box(round(x + col * pitch, 1), y + row * row_pitch, pitch - 3, row_pitch - 2, COLORS[level], 2)
        )
    return parts
