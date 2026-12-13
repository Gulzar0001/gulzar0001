#!/usr/bin/env python3
"""
today.py — regenerates dark_mode.svg / light_mode.svg for the GitHub profile README.
Style inspired by the neofetch-style profile READMEs (ASCII portrait + info panel).
Uses only the public GitHub REST API — no token needed for public stats.
Run manually, or let the included GitHub Action run it daily.
"""
import json
import os
import urllib.request
from datetime import date, datetime, timezone

USERNAME = "gulzar0001"
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- fetch live stats (public REST API, no auth) ----------
def api(path):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": USERNAME},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def fetch_stats():
    user = api(f"/users/{USERNAME}")
    repos = api(f"/users/{USERNAME}/repos?per_page=100")
    stars = sum(r["stargazers_count"] for r in repos)
    try:
        commits = api(f"/search/commits?q=author:{USERNAME}")["total_count"]
    except Exception:
        commits = 0
    added = deleted = 0
    for r in repos:
        if r["fork"]:
            continue
        try:
            freq = api(f"/repos/{USERNAME}/{r['name']}/stats/code_frequency")
            for _week, a, d in freq:
                added += a
                deleted += abs(d)
        except Exception:
            pass  # GitHub returns 202 while computing; next run fills it in
    created = datetime.fromisoformat(user["created_at"].replace("Z", "+00:00")).date()
    days = (date.today() - created).days
    years, rem = divmod(days, 365)
    months, d = divmod(rem, 30)
    uptime = f"{years} years, {months} months, {d} days"
    return {
        "repos": user["public_repos"],
        "followers": user["followers"],
        "stars": stars,
        "commits": commits,
        "loc": added - deleted,
        "loc_add": added,
        "loc_del": deleted,
        "uptime": uptime,
    }

# ---------- info panel ----------
WIDTH = 55  # characters per info line

def line(key, value):
    dots = "." * max(1, WIDTH - len(key) - len(value) - 3)
    return (key, dots, value)

def info_lines(s):
    return [
        ("header", f"{USERNAME}@github"),
        ("dashes", "-" * WIDTH),
        line("OS", "Windows 11, Linux"),
        line("Uptime", s["uptime"] + " on GitHub"),
        line("Host", "Lahore, Pakistan"),
        line("Kernel", "BSCS Graduate"),
        line("IDE", "VS Code, Jupyter"),
        line("Motto", '"Praying my code works"'),
        None,
        line("Languages.Programming", "JavaScript, Python, Java, C++"),
        line("Languages.Web", "React, HTML, CSS, Tailwind"),
        line("Languages.Database", "SQL, MongoDB"),
        line("Languages.Real", "English, Urdu"),
        None,
        line("Focus.ML-AI", "Computer Vision, YOLO, Deep Learning"),
        line("Focus.Software", "Web Apps, Scraping, Automation"),
        line("Focus.SEO", "Technical, Local & AI Search (GEO)"),
        None,
        line("Projects.FYP", "Smart Traffic Detection (AI + Web)"),
        line("Projects.ML", "Safety Gear AI, Cancer Detection CNN"),
        line("Projects.CV", "Person Detection (YOLO)"),
        line("Projects.Web", "Cineverse, Store King, SCA Auction"),
        line("Projects.Tools", "Amazon Scraper, Hostel Mgmt System"),
        None,
        line("Contact.GitHub", f"github.com/{USERNAME}"),
        line("Contact.LinkedIn", "muhammad-gulzar-yahya"),
        None,
        ("header", "GitHub Stats:"),
        ("stat2", "Repos", str(s["repos"]), "Stars", str(s["stars"])),
        ("stat2", "Commits", f"{s['commits']:,}", "Followers", str(s["followers"])),
        line("Lines of Code", f"{s['loc']:,} ( {s['loc_add']:,}++, {s['loc_del']:,}-- )"),
    ]

# ---------- SVG builder ----------
THEMES = {
    "dark_mode.svg": {"ascii": "#c9d1d9", "key": "#ffa657", "value": "#a5d6ff",
                      "dots": "#616e7f", "text": "#c9d1d9"},
    "light_mode.svg": {"ascii": "#c9d1d9", "key": "#ffa657", "value": "#a5d6ff",
                       "dots": "#616e7f", "text": "#c9d1d9"},
}
RAMP = " .`',:;-~+=!/(|ilI1tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
INVERT = {c: RAMP[len(RAMP) - 1 - i] for i, c in enumerate(RAMP)}
INVERT[" "] = " "  # background stays empty

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def build_svg(ascii_lines, infos, theme):
    lh = 20            # info line height
    top = 30
    ascii_x, info_x = 10, 560
    info_height = top + len(infos) * lh + 15
    a_lh = 9.6          # ascii line height (smaller font = more detail)
    ascii_height = len(ascii_lines) * a_lh
    height = max(info_height, ascii_height + 30)
    a_top = (height - ascii_height) // 2 + 9
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="985" height="{height}" '
        f'viewBox="0 0 985 {height}" font-family="Consolas,Menlo,monospace" font-size="12px">',
        "<style>",
        f'.ascii{{fill:{theme["ascii"]}}} .key{{fill:{theme["key"]}}} '
        f'.value{{fill:{theme["value"]}}} .dots{{fill:{theme["dots"]}}} '
        f'.text{{fill:{theme["text"]}}}',
        "</style>",
        f'<rect width="985" height="{height}" rx="10" fill="#0d1117"/>',
    ]
    # typing animation: each info line is revealed by a widening clip rect
    out.append("<defs>")
    for i, item in enumerate(infos):
        if item is None:
            continue
        y = top + i * lh
        begin = 0.4 + i * 0.38
        out.append(
            f'<clipPath id="line{i}"><rect x="{info_x - 2}" y="{y - 15}" '
            f'width="0" height="20">'
            f'<animate attributeName="width" from="0" to="420" dur="0.45s" '
            f'begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>'
        )
    out.append("</defs>")
    out.append('<text xml:space="preserve" font-size="8px">')
    for i, art in enumerate(ascii_lines):
        y = a_top + i * a_lh
        out.append(f'<tspan x="{ascii_x}" y="{y}" class="ascii">{esc(art)}</tspan>')
    out.append('</text>')
    for i, item in enumerate(infos):
        if item is None:
            continue
        y = top + i * lh
        if item[0] in ("header", "dashes"):
            body = f'<tspan x="{info_x}" y="{y}" class="text">{esc(item[1])}</tspan>'
        elif item[0] == "stat2":
            _, k1, v1, k2, v2 = item
            left_w = 28
            d1 = "." * max(1, left_w - len(k1) - len(v1) - 3)
            d2 = "." * max(1, WIDTH - left_w - 3 - len(k2) - len(v2) - 3)
            body = (
                f'<tspan x="{info_x}" y="{y}"><tspan class="key">{esc(k1)}</tspan>'
                f'<tspan class="text">: </tspan><tspan class="dots">{d1}</tspan>'
                f'<tspan class="text"> </tspan><tspan class="value">{esc(v1)}</tspan>'
                f'<tspan class="text"> | </tspan><tspan class="key">{esc(k2)}</tspan>'
                f'<tspan class="text">: </tspan><tspan class="dots">{d2}</tspan>'
                f'<tspan class="text"> </tspan><tspan class="value">{esc(v2)}</tspan></tspan>'
            )
        else:
            key, dots, value = item
            body = (
                f'<tspan x="{info_x}" y="{y}"><tspan class="key">{esc(key)}</tspan>'
                f'<tspan class="text">: </tspan><tspan class="dots">{dots}</tspan>'
                f'<tspan class="text"> </tspan><tspan class="value">{esc(value)}</tspan></tspan>'
            )
        out.append(f'<text xml:space="preserve" clip-path="url(#line{i})">{body}</text>')
    # blinking terminal cursor after the last line
    cursor_y = top + len(infos) * lh - 13
    cursor_begin = 0.4 + len(infos) * 0.38
    out.append(
        f'<rect x="{info_x}" y="{cursor_y}" width="9" height="16" '
        f'class="ascii" opacity="0">'
        f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;0.5;1" '
        f'dur="1s" begin="{cursor_begin:.2f}s" repeatCount="indefinite"/></rect>'
    )
    out += ["</svg>"]
    return "\n".join(out)

def main():
    with open(os.path.join(HERE, "ascii.txt")) as f:
        ascii_lines = [ln.rstrip("\n") for ln in f]
    stats = fetch_stats()
    infos = info_lines(stats)
    for fname, theme in THEMES.items():
        lines = ascii_lines
        if theme.get("ascii_file"):
            with open(os.path.join(HERE, theme["ascii_file"])) as f:
                lines = [ln.rstrip("\n") for ln in f]
        with open(os.path.join(HERE, fname), "w") as f:
            f.write(build_svg(lines, infos, theme))
    print("Updated SVGs with stats:", stats)

if __name__ == "__main__":
    main()
