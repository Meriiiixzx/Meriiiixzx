"""Gumagawa ng terminal-style SVG cards para sa GitHub profile README."""
import datetime as dt
import io
import json
import os
import random
import re
import sys
import urllib.request
from html import escape
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

USER = os.getenv("GH_USER") or os.getenv("GITHUB_REPOSITORY_OWNER") or "your-username"
SAMPLE = "--sample" in sys.argv
OUT = Path("assets")
BG, PANEL, LINE, TEXT, MUTED, GREEN = "#0d1117", "#10151d", "#30363d", "#e6edf3", "#8b949e", "#3fb950"
LEVELS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]


def fetch():
    """Ibinabalik: (listahan ng (date, count, level), avatar bytes o None)."""
    if SAMPLE:
        random.seed(7)
        today = dt.date.today()
        start = today - dt.timedelta(days=364 + (today.weekday() + 1) % 7)
        days = []
        for i in range((today - start).days + 1):
            n = random.choice([0, 0, 0, 1, 2, 4, 7, 12])
            level = 0 if n == 0 else 1 if n < 3 else 2 if n < 5 else 3 if n < 10 else 4
            days.append((start + dt.timedelta(days=i), n, level))
        return days, None

    query = """query($u:String!){user(login:$u){avatarUrl(size:400)
      contributionsCollection{contributionCalendar{weeks{contributionDays{
      date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"},
    )
    result = json.load(urllib.request.urlopen(req, timeout=30))
    if result.get("errors") or not result["data"]["user"]:
        sys.exit(f"GitHub API error: {result.get('errors') or 'walang ganyang user'}")
    user = result["data"]["user"]
    names = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    days = [
        (dt.date.fromisoformat(d["date"]), d["contributionCount"], names.index(d["contributionLevel"]))
        for w in user["contributionsCollection"]["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    ]
    return days, urllib.request.urlopen(user["avatarUrl"], timeout=30).read()


def stats(days):
    longest = run = 0
    for _, n, _ in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    # Hindi pa tapos ang araw ngayon, kaya hindi nito pinuputol ang streak.
    tail = days[:-1] if days[-1][1] == 0 else days
    current = 0
    for _, n, _ in reversed(tail):
        if not n:
            break
        current += 1
    total = sum(n for _, n, _ in days)
    active = sum(1 for _, n, _ in days if n)
    return [
        ("CURRENT STREAK", f"{current} days", GREEN),
        ("LONGEST STREAK", f"{longest} days", TEXT),
        ("CONTRIBUTIONS", f"{total:,}", TEXT),
        ("ACTIVE DAYS", str(active), TEXT),
        ("BEST DAY", str(max(n for _, n, _ in days)), TEXT),
        ("AVG / ACTIVE DAY", f"{total / active if active else 0:.1f}", TEXT),
    ]


def text(x, y, s, size=12, fill=TEXT, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'


def window(w, h, title, body):
    dots = "".join(f'<circle cx="{20 + i * 16}" cy="18" r="5" fill="{c}"/>'
                   for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">'
        "<style>.in{animation:f .6s ease both}@keyframes f{from{opacity:0}to{opacity:1}}"
        ".bar{transform-box:fill-box;transform-origin:bottom;animation:g 1s ease-out both}"
        "@keyframes g{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
        ".n{opacity:0;animation:s .1s steps(1,end)}@keyframes s{from,to{opacity:1}}"
        ".last{animation:f .01s 1.8s both}</style>"
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{LINE}"/>'
        f'{dots}{text(w / 2, 23, title, 13, TEXT, "text-anchor=\'middle\' font-weight=\'bold\'")}'
        f'<line x1="0" y1="36" x2="{w}" y2="36" stroke="{LINE}"/>{body}</svg>'
    )


def contributions(days):
    first = days[0][0]
    offset = (first.weekday() + 1) % 7  # Linggo ang unang row
    body, month, last_x = [], None, -99
    for i, (date, n, level) in enumerate(days):
        col, row = divmod(i + offset, 7)
        x, y = 50 + col * 14.5, 70 + row * 14.5
        if date.month != month and row == 0:
            month = date.month
            if x - last_x > 30:
                body.append(text(x, 60, date.strftime("%b"), 10, MUTED))
                last_x = x
        body.append(f'<rect class="in" style="animation-delay:{col * .06:.2f}s" x="{x}" y="{y}" '
                    f'width="11.5" height="11.5" rx="2" fill="{LEVELS[level]}"><title>{date}: {n}</title></rect>')
    for row, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        body.append(text(16, 80 + row * 14.5, name, 10, MUTED))
    total = sum(n for _, n, _ in days)
    body.append(text(50, 192, f"{total:,} contributions in the last year", 12))
    return window(840, 210, f"{USER}@github ~ $ ./contributions.sh", "".join(body))


def count_up(x, y, value, color):
    """Nagbibilang mula 0 hanggang sa totoong value."""
    found = re.match(r"([\d,.]+)(.*)", value)
    number, suffix = found.groups()
    target = float(number.replace(",", ""))
    places = len(number.split(".")[1]) if "." in number else 0
    style = "font-weight='bold'"
    frames = [
        text(x, y, f"{target * (1 - (1 - i / 18) ** 3):,.{places}f}{suffix}", 22, color,
             f"{style} class='n' style='animation-delay:{i * .1:.1f}s'")
        for i in range(18)
    ]
    return "".join(frames) + text(x, y, value, 22, color, f"{style} class='last'")


def portrait(avatar):
    """ASCII art mula sa photo.png / photo.jpg, o sa GitHub avatar."""
    local = next((p for p in (Path("photo.png"), Path("photo.jpg")) if p.exists()), None)
    if local:
        img = Image.open(local)
    elif avatar:
        img = Image.open(io.BytesIO(avatar))
    else:  # sample mode: simpleng bilog na may shading
        img = Image.radial_gradient("L").point(lambda v: max(0, 255 - int(v * 1.4)))
    img = ImageOps.exif_transpose(img).convert("RGBA")
    flat = Image.new("RGBA", img.size, "black")
    flat.alpha_composite(img)
    cols, rows = 110, 66
    small = ImageOps.autocontrast(ImageOps.fit(flat.convert("L"), (660, 634)).resize((cols, rows)), cutoff=1)
    small = small.filter(ImageFilter.UnsharpMask(radius=1.5, percent=160))
    ramp = " .:-=+*#%@"
    out = []
    for r in range(rows):
        line = "".join(ramp[small.getpixel((c, r)) * (len(ramp) - 1) // 255] for c in range(cols))
        out.append(f'<text class="in" style="animation-delay:{r * .05:.2f}s" x="22" y="{56 + r * 4.8:.1f}" '
                   f'font-size="5" fill="#c9d1d9" textLength="330" lengthAdjust="spacingAndGlyphs" '
                   f'xml:space="preserve">{escape(line)}</text>')
    return "".join(out)


def whoami(days, avatar):
    body = [portrait(avatar)]
    for i, (label, value, color) in enumerate(stats(days)):
        x, y = 380 + (i % 2) * 222, 52 + (i // 2) * 68
        body.append(f'<rect x="{x}" y="{y}" width="214" height="60" rx="6" fill="{PANEL}" stroke="{LINE}"/>')
        body.append(text(x + 12, y + 20, label, 10, MUTED))
        body.append(count_up(x + 12, y + 48, value, color))
    months = {}
    for date, n, _ in days:
        key = (date.year, date.month)
        months[key] = months.get(key, 0) + n
    months = list(months.items())[-12:]
    peak = max(n for _, n in months) or 1
    for i, ((year, month), n) in enumerate(months):
        x, h = 384 + i * 36, 76 * n / peak
        body.append(f'<rect class="bar" style="animation-delay:{1 + i * .08:.2f}s" x="{x}" y="{352 - h:.1f}" '
                    f'width="26" height="{h:.1f}" rx="2" fill="{GREEN}"/>')
        body.append(text(x + 13, 347 - h, str(n), 9, MUTED, "text-anchor='middle'"))
        body.append(text(x + 13, 368, dt.date(year, month, 1).strftime("%b"), 9, MUTED, "text-anchor='middle'"))
    return window(840, 384, f"{USER}@github ~ $ whoami", "".join(body))


def links():
    headline = os.getenv("HEADLINE") or "Fullstack Developer • AI Builder • Instructor"
    body = text(420, 70, headline, 15, TEXT, "text-anchor='middle' font-weight='bold' class='in'")
    return window(840, 92, f"{USER}@github ~ $ ./links.sh", body)


if __name__ == "__main__":
    days, avatar = fetch()
    OUT.mkdir(exist_ok=True)
    (OUT / "contributions.svg").write_text(contributions(days), encoding="utf-8")
    (OUT / "whoami.svg").write_text(whoami(days, avatar), encoding="utf-8")
    (OUT / "links.svg").write_text(links(), encoding="utf-8")
    print(f"OK: {len(days)} araw para kay {USER}")
