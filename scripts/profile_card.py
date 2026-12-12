"""Build the profile hero card: the terminal card from assets/ on top, then a
rotating repo galaxy, a 3D contribution city and a snake trail, all on one
glass card. Writes dist/profile-dark.svg and dist/profile-light.svg.

Usage: GITHUB_TOKEN=... python scripts/profile_card.py <login> [out_dir]
assets/ is only read, never written.
"""
import json
import math
import os
import random
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGIN = sys.argv[1] if len(sys.argv) > 1 else "shoonya0"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "dist"

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
W = 880

LANG_COLOR = {"Go": "#00ADD8", "Kotlin": "#A97BFF", "JavaScript": "#f1e05a", "TypeScript": "#3178c6",
              "Python": "#3572A5", "Java": "#b07219", "C++": "#f34b7d", "C": "#555555",
              "HTML": "#e34c26", "Blade": "#f7523f", "Rust": "#dea584"}

THEMES = {
    "dark": dict(bg0="#0d1117", bg1="#121822", frame="#21262d", bar="#161b22", text="#e6edf3", muted="#7d8590",
                 dim="#484f58", glass="#161b22", glass_op=0.62, glass_stroke="#ffffff", glass_stroke_op=0.10,
                 sheen_op=0.06, accent="#3fb950", core="#fff4d6", star_op=0.55, orb_op=0.22,
                 levels=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"], snake="#3fb950"),
    "light": dict(bg0="#f6f8fa", bg1="#ffffff", frame="#d0d7de", bar="#eef1f4", text="#1f2328", muted="#57606a",
                  dim="#8c959f", glass="#ffffff", glass_op=0.62, glass_stroke="#1f2328", glass_stroke_op=0.10,
                  sheen_op=0.5, accent="#1a7f37", core="#ffd36b", star_op=0.35, orb_op=0.16,
                  levels=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"], snake="#1a7f37"),
}
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

QUERY = """query($login:String!){user(login:$login){
  pinnedItems(first:6,types:REPOSITORY){nodes{... on Repository{name}}}
  repositories(first:100,privacy:PUBLIC,isFork:false,ownerAffiliations:OWNER,orderBy:{field:PUSHED_AT,direction:DESC}){
    nodes{name stargazerCount primaryLanguage{name} languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{contributionCount contributionLevel weekday date}}}}}}"""


def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
                                 headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                                          "Content-Type": "application/json", "User-Agent": "profile-card"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def shade(hex_color, f):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


def card_body(theme):
    """Everything inside assets/card-<theme>.svg except its root, defs and outer frame."""
    s = (ROOT / "assets" / f"card-{theme}.svg").read_text(encoding="utf-8")
    s = re.sub(r"^.*?<svg[^>]*>", "", s, flags=re.S)
    s = s.replace("</svg>", "")
    s = re.sub(r"<defs>.*?</defs>", "", s, flags=re.S)
    s = re.sub(r'<rect x="0\.5" y="0\.5"[^>]*/>', "", s, count=1)
    return s.strip()


def glass(x, y, w, h, t, label, sub=""):
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{t['glass']}" fill-opacity="{t['glass_op']}" stroke="{t['glass_stroke']}" stroke-opacity="{t['glass_stroke_op']}"/>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="url(#sheen)"/>
<text x="{x+20}" y="{y+28}" font-size="10" letter-spacing="2" fill="{t['accent']}">{label}</text>
<text x="{x+w-20}" y="{y+28}" font-size="10" fill="{t['muted']}" text-anchor="end">{sub}</text>'''


# ------------------------------------------------------------------ galaxy
def galaxy(user, t, y0):
    repos = user["repositories"]["nodes"]
    pinned = [n["name"] for n in user["pinnedItems"]["nodes"]]
    langs = {}  # weighted by bytes of code, so many tiny old repos do not outweigh the real work
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    ranked = sorted(langs.items(), key=lambda kv: -kv[1])
    arms = [l for l, _ in ranked[:5]] or ["Go"]
    total_lang = sum(langs.values()) or 1
    stars = sum(r["stargazerCount"] for r in repos)

    H = 330
    out = [glass(12, y0, W - 24, H, t, "REPO GALAXY", "planets turn slowly · each star is a public repo")]
    out.append(f'<text x="32" y="{y0+70}" font-size="24" font-weight="800" fill="{t["text"]}" font-family="{SANS}">@{LOGIN}</text>')
    out.append(f'<text x="32" y="{y0+94}" font-size="12" fill="{t["muted"]}">{stars} stars · {len(repos)} public repos</text>')
    out.append(f'<text x="32" y="{y0+112}" font-size="10.5" fill="{t["muted"]}">brightest stars are the repos I pinned</text>')
    out.append(f'<text x="32" y="{y0+150}" font-size="10" letter-spacing="2" fill="{t["muted"]}">ARMS</text>')
    for i, (lang, n) in enumerate(ranked[:5]):
        yy = y0 + 172 + i * 22
        c = LANG_COLOR.get(lang, t["dim"])
        out.append(f'<circle cx="38" cy="{yy-4}" r="4.5" fill="{c}"/>')
        out.append(f'<text x="52" y="{yy}" font-size="11.5" fill="{t["text"]}" font-weight="600" font-family="{SANS}">{lang}</text>')
        out.append(f'<text x="230" y="{yy}" font-size="11" fill="{c}" text-anchor="end">{round(100*n/total_lang)}%</text>')

    cx, cy, R, ry = 585, y0 + 182, 245, 0.48
    D = "240s"
    rnd = random.Random(7)
    # dust: spiral arms, rotated inside a flattened group
    dust = []
    for _ in range(650):
        ai = rnd.randrange(len(arms))
        rr = R * (0.12 + 0.88 * rnd.random() ** 0.8)
        th = 2 * math.pi * ai / len(arms) + rr / R * 2.6 + rnd.gauss(0, 0.22)
        x, y = rr * math.cos(th), rr * math.sin(th)
        c = LANG_COLOR.get(arms[ai], t["dim"])
        dust.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.choice((0.7, 0.9, 1.1, 1.4))}" fill="{c}" opacity="{rnd.uniform(0.25, 0.85):.2f}"/>')
    out.append(f'<g transform="translate({cx},{cy}) scale(1,{ry})">'
               f'<circle r="{R*0.9}" fill="url(#disc)"/>'
               f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{D}" repeatCount="indefinite"/>'
               + "".join(dust) + '</g></g>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="url(#core)"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{t["core"]}"/>')

    # repo stars: pinned first, on elliptical orbits (labels stay upright)
    order = sorted(repos, key=lambda r: (r["name"] not in pinned, -r["stargazerCount"]))
    for i, r in enumerate(order):
        lang = r["primaryLanguage"]["name"] if r["primaryLanguage"] else None
        ai = arms.index(lang) if lang in arms else i % len(arms)
        bright = r["name"] in pinned
        rr = R * (0.30 + 0.62 * ((i * 0.618) % 1)) if not bright else R * (0.28 + 0.16 * pinned.index(r["name"]))
        th = 2 * math.pi * ai / len(arms) + rr / R * 2.6 + (0.35 if bright else 0)
        a, b = rr, rr * ry

        def pt(ang):
            return cx + a * math.cos(ang), cy + b * math.sin(ang)
        (x0, yy0), (x1, yy1) = pt(th), pt(th + math.pi)
        # relative path from the start point, so a renderer without SMIL still shows the star in place
        path = f"M0,0 A{a:.1f},{b:.1f} 0 1 1 {x1-x0:.1f},{yy1-yy0:.1f} A{a:.1f},{b:.1f} 0 1 1 0,0"
        c = LANG_COLOR.get(lang, t["muted"])
        size = 2.2 + 2.0 * math.sqrt(r["stargazerCount"]) + (1.6 if bright else 0)
        g = [f'<circle r="{size*3:.1f}" fill="{c}" opacity="{0.28 if bright else 0.12}" filter="url(#blur)"/>',
             f'<circle r="{size:.1f}" fill="{c}"/>', f'<circle r="{size*0.45:.1f}" fill="#ffffff" opacity="0.9"/>']
        if bright:
            g.append(f'<text x="{size+6:.1f}" y="4" font-size="11" font-weight="700" fill="{t["text"]}" font-family="{SANS}">{r["name"]}'
                     f'<tspan fill="{t["muted"]}" font-weight="400"> ★{r["stargazerCount"]}</tspan></text>')
        out.append(f'<g transform="translate({x0:.1f},{yy0:.1f})"><g>{"".join(g)}<animateMotion path="{path}" dur="{D}" repeatCount="indefinite"/></g></g>')
    return "\n".join(out), H


# ------------------------------------------------------------------ city
def city(days, total, t, y0):
    H = 362
    active = sum(1 for d in days if d["count"] > 0)
    busiest = max((d["count"] for d in days), default=0)
    out = [glass(12, y0, W - 24, H, t, "CONTRIBUTION CITY", "every building is a day · taller means more commits")]
    total_s = f"{total/1000:.1f}K" if total >= 1000 else str(total)
    out.append(f'<text x="32" y="{y0+92}" font-size="40" font-weight="800" fill="{t["text"]}" font-family="{SANS}">{total_s}</text>')
    out.append(f'<text x="32" y="{y0+114}" font-size="11.5" fill="{t["muted"]}">contributions in the last year</text>')
    out.append(f'<text x="32" y="{y0+150}" font-size="11.5" fill="{t["text"]}"><tspan fill="{t["accent"]}" font-weight="700">{active}</tspan> active days</text>')
    out.append(f'<text x="32" y="{y0+170}" font-size="11.5" fill="{t["text"]}">busiest day <tspan fill="{t["accent"]}" font-weight="700">{busiest}</tspan></text>')

    a, b, hmax = 8.4, 3.9, 54
    ox, oy = 330 + 7 * a, y0 + 44 + hmax
    lv = t["levels"]
    weeks = {}
    for d in days:
        weeks.setdefault(d["w"], []).append(d)
    for w in sorted(weeks):
        cells = []
        for d in sorted(weeks[w], key=lambda d: d["d"]):
            X, Y = ox + (w - d["d"]) * a, oy + (w + d["d"]) * b
            h = 1.5 if d["count"] == 0 else 3 + (hmax - 3) * math.sqrt(d["count"] / max(busiest, 1))
            top = lv[d["level"]] if d["count"] else lv[0]
            cells.append(f'<polygon points="{X-a:.1f},{Y+b:.1f} {X:.1f},{Y+2*b:.1f} {X:.1f},{Y+2*b-h:.1f} {X-a:.1f},{Y+b-h:.1f}" fill="{shade(top,0.72)}"/>'
                         f'<polygon points="{X:.1f},{Y+2*b:.1f} {X+a:.1f},{Y+b:.1f} {X+a:.1f},{Y+b-h:.1f} {X:.1f},{Y+2*b-h:.1f}" fill="{shade(top,0.52)}"/>'
                         f'<polygon points="{X:.1f},{Y-h:.1f} {X+a:.1f},{Y+b-h:.1f} {X:.1f},{Y+2*b-h:.1f} {X-a:.1f},{Y+b-h:.1f}" fill="{top}"/>')
        delay = 0.3 + w * 0.045
        k = delay / (delay + 0.6)  # starts at 0s so a renderer without SMIL still shows the city
        out.append(f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1" dur="{delay+0.6:.2f}s" fill="freeze"/>'
                   f'<animateTransform attributeName="transform" type="translate" values="0 18;0 18;0 0" keyTimes="0;{k:.3f};1" dur="{delay+0.6:.2f}s" fill="freeze"/>'
                   + "".join(cells) + "</g>")
    return "\n".join(out), H


# ------------------------------------------------------------------ snake
def snake(days, total, t, y0):
    H = 170
    out = [glass(12, y0, W - 24, H, t, "SNAKE TRAIL", f"{total:,} contributions, one continuous run")]
    step, size = 14, 11
    nweeks = max(d["w"] for d in days) + 1
    gx, gy = (W - nweeks * step + (step - size)) / 2, y0 + 48
    T, MOVE = 30, 0.88
    order = sorted(days, key=lambda d: (d["w"], d["d"] if d["w"] % 2 == 0 else -d["d"]))
    n = len(order)
    lv = t["levels"]
    pts = []
    for i, d in enumerate(order):
        x, y = gx + d["w"] * step, gy + d["d"] * step
        pts.append((x + size / 2, y + size / 2))
        if d["count"]:
            ti = i / (n - 1) * MOVE
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{size}" height="{size}" rx="2.5" fill="{lv[d["level"]]}">'
                       f'<animate attributeName="fill" values="{lv[d["level"]]};{lv[0]};{lv[d["level"]]}" keyTimes="0;{ti:.4f};0.97" '
                       f'calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></rect>')
        else:
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{size}" height="{size}" rx="2.5" fill="{lv[0]}"/>')
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    for k, (r, op) in enumerate(((5.2, 1), (4.4, 0.85), (3.8, 0.7), (3.2, 0.55), (2.6, 0.4))):
        lag = k * 0.0045
        extra = f'<circle r="{r*2.2:.1f}" fill="{t["snake"]}" opacity="0.35" filter="url(#blur)"/>' if k == 0 else ""
        out.append(f'<g>{extra}<circle r="{r}" fill="{t["snake"]}" opacity="{op}"/>'
                   f'<animateMotion path="{path}" keyPoints="0;0;1;1" keyTimes="0;{lag:.4f};{MOVE+lag:.4f};1" calcMode="linear" dur="{T}s" repeatCount="indefinite"/></g>')
    return "\n".join(out), H


# ------------------------------------------------------------------ page
def build(user, theme):
    t = THEMES[theme]
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [dict(w=w, d=d["weekday"], count=d["contributionCount"], level=LEVEL[d["contributionLevel"]])
            for w, wk in enumerate(cal["weeks"]) for d in wk["contributionDays"]]
    total = cal["totalContributions"]

    y = 612
    g_svg, gh = galaxy(user, t, y); y += gh + 14
    c_svg, ch = city(days, total, t, y); y += ch + 14
    s_svg, sh = snake(days, total, t, y); y += sh + 12
    H = y

    rnd = random.Random(3)
    sky = "".join(f'<circle cx="{rnd.uniform(4, W-4):.0f}" cy="{rnd.uniform(44, H-4):.0f}" r="{rnd.choice((0.6, 0.8, 1.1))}" fill="{t["text"]}" opacity="{rnd.uniform(0.15, t["star_op"]):.2f}">'
                  + (f'<animate attributeName="opacity" values="0.1;{t["star_op"]};0.1" dur="{rnd.uniform(3, 7):.1f}s" repeatCount="indefinite"/>' if rnd.random() < 0.25 else "")
                  + "</circle>" for _ in range(140))
    orbs = "".join(
        f'<circle cx="{x}" cy="{y_}" r="{r}" fill="url(#orb{i})">'
        f'<animate attributeName="cx" values="{x};{x+dx};{x}" dur="{d}s" repeatCount="indefinite"/></circle>'
        for i, (x, y_, r, dx, d) in enumerate(((140, 700, 260, 90, 38), (760, 1020, 300, -110, 46), (420, 1400, 280, 120, 52), (700, 260, 240, -80, 44))))
    orb_defs = "".join(
        f'<radialGradient id="orb{i}"><stop offset="0" stop-color="{c}" stop-opacity="{t["orb_op"]}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
        for i, c in enumerate(("#3fb950", "#00ADD8", "#a371f7", "#58a6ff")))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{MONO}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg0']}"/><stop offset="1" stop-color="{t['bg1']}"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="{t['sheen_op']}"/><stop offset="0.35" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<radialGradient id="core"><stop offset="0" stop-color="{t['core']}" stop-opacity="0.9"/><stop offset="0.4" stop-color="{t['core']}" stop-opacity="0.25"/><stop offset="1" stop-color="{t['core']}" stop-opacity="0"/></radialGradient>
<radialGradient id="disc"><stop offset="0" stop-color="#a371f7" stop-opacity="0.18"/><stop offset="1" stop-color="#a371f7" stop-opacity="0"/></radialGradient>
<filter id="blur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.5"/></filter>
{orb_defs}
<clipPath id="frame"><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12"/></clipPath>
</defs>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="url(#bg)"/>
<g clip-path="url(#frame)">{orbs}{sky}</g>
{card_body(theme)}
{g_svg}
{c_svg}
{s_svg}
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{t['frame']}"/>
</svg>
'''


def main():
    user = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        p = OUT / f"profile-{theme}.svg"
        p.write_text(build(user, theme), encoding="utf-8")
        print("wrote", p, p.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
