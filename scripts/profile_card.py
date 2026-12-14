"""Draw the profile images from live GitHub data.

  dist/profile-<theme>.svg      the terminal card from assets/ on top, then a rotating
                                galaxy of the pinned repos and a 3D contribution city
  dist/repo-<name>-<theme>.svg  one glass card per pinned repo, linked from the README
  README.md                     the block between the pinned-cards markers is rewritten
                                to match the current pins

Usage: GITHUB_TOKEN=... python scripts/profile_card.py <login> [out_dir]
assets/ is only read, never written.
"""
import datetime as dt
import json
import math
import os
import random
import re
import sys
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGIN = sys.argv[1] if len(sys.argv) > 1 else "shoonya0"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "dist"
CENTER_NAME = "Shoonya0"

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
W = 880

THEMES = {
    "dark": dict(bg0="#0d1117", bg1="#121822", frame="#21262d", text="#e6edf3", muted="#7d8590",
                 dim="#484f58", glass="#161b22", glass_op=0.62, glass_stroke="#ffffff", glass_stroke_op=0.10,
                 sheen_op=0.06, accent="#3fb950", core="#fff4d6", star_op=0.55, orb_op=0.22, pill="#21262d",
                 ground="#243029", grid="#0b0f14",
                 levels=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]),
    "light": dict(bg0="#f6f8fa", bg1="#ffffff", frame="#d0d7de", text="#1f2328", muted="#57606a",
                  dim="#8c959f", glass="#ffffff", glass_op=0.62, glass_stroke="#1f2328", glass_stroke_op=0.10,
                  sheen_op=0.5, accent="#1a7f37", core="#ffd36b", star_op=0.35, orb_op=0.16, pill="#eef1f4",
                  ground="#e6ebef", grid="#c4ccd4",
                  levels=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]),
}
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

QUERY = """query($login:String!){user(login:$login){
  pinnedItems(first:6,types:REPOSITORY){nodes{... on Repository{
    name description url stargazerCount pushedAt
    primaryLanguage{name color}
    repositoryTopics(first:3){nodes{topic{name}}}
    languages(first:6,orderBy:{field:SIZE,direction:DESC}){totalSize edges{size node{name color}}}}}}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{contributionCount contributionLevel weekday}}}}}}"""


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


def lang_color(repo, t):
    return (repo["primaryLanguage"] or {}).get("color") or t["muted"]


def defs(t):
    return f'''<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg0']}"/><stop offset="1" stop-color="{t['bg1']}"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="{t['sheen_op']}"/><stop offset="0.35" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<filter id="blur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.5"/></filter>'''


def glass(x, y, w, h, t, label="", sub=""):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{t["glass"]}" fill-opacity="{t["glass_op"]}" '
         f'stroke="{t["glass_stroke"]}" stroke-opacity="{t["glass_stroke_op"]}"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="url(#sheen)"/>')
    if label:
        s += f'<text x="{x+20}" y="{y+28}" font-size="10" letter-spacing="2" fill="{t["accent"]}">{label}</text>'
    if sub:
        s += f'<text x="{x+w-20}" y="{y+28}" font-size="10" fill="{t["muted"]}" text-anchor="end">{sub}</text>'
    return s


def card_body(theme):
    """Everything inside assets/card-<theme>.svg except its root, defs and outer frame."""
    s = (ROOT / "assets" / f"card-{theme}.svg").read_text(encoding="utf-8")
    s = re.sub(r"^.*?<svg[^>]*>", "", s, flags=re.S)
    s = s.replace("</svg>", "")
    s = re.sub(r"<defs>.*?</defs>", "", s, flags=re.S)
    s = re.sub(r'<rect x="0\.5" y="0\.5"[^>]*/>', "", s, count=1)
    return s.strip()


# ------------------------------------------------------------------ galaxy (pinned repos only)
def galaxy(pinned, t, y0):
    langs, total_size = {}, 0
    for r in pinned:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or t["dim"]])[0] += e["size"]
            total_size += e["size"]
    ranked = [kv for kv in sorted(langs.items(), key=lambda kv: -kv[1][0])
              if kv[1][0] >= 0.03 * max(total_size, 1)][:5]  # hide languages under 3%
    arms = [(n, c) for n, (_, c) in ranked] or [("Go", "#00ADD8")]
    stars = sum(r["stargazerCount"] for r in pinned)

    H = 330
    out = [glass(12, y0, W - 24, H, t, "REPO GALAXY", "turns slowly · one star per pinned repo")]
    out.append(f'<text x="32" y="{y0+72}" font-size="26" font-weight="800" fill="{t["text"]}" font-family="{SANS}">Pinned work</text>')
    out.append(f'<text x="32" y="{y0+96}" font-size="12" fill="{t["muted"]}">{len(pinned)} repos · {stars} stars</text>')
    out.append(f'<text x="32" y="{y0+114}" font-size="10.5" fill="{t["muted"]}">bigger star, more stargazers</text>')
    out.append(f'<text x="32" y="{y0+150}" font-size="10" letter-spacing="2" fill="{t["muted"]}">ARMS · BY CODE SIZE</text>')
    for i, (lang, (size, c)) in enumerate(ranked):
        yy = y0 + 172 + i * 22
        out.append(f'<circle cx="38" cy="{yy-4}" r="4.5" fill="{c}"/>')
        out.append(f'<text x="52" y="{yy}" font-size="11.5" fill="{t["text"]}" font-weight="600" font-family="{SANS}">{lang}</text>')
        out.append(f'<text x="230" y="{yy}" font-size="11" fill="{c}" text-anchor="end">{round(100*size/max(total_size,1))}%</text>')

    cx, cy, R, ry = 585, y0 + 182, 245, 0.48
    D = "240s"
    rnd = random.Random(7)
    dust = []
    for _ in range(650):
        ai = rnd.randrange(len(arms))
        rr = R * (0.12 + 0.88 * rnd.random() ** 0.8)
        th = 2 * math.pi * ai / len(arms) + rr / R * 2.6 + rnd.gauss(0, 0.22)
        dust.append(f'<circle cx="{rr*math.cos(th):.1f}" cy="{rr*math.sin(th):.1f}" r="{rnd.choice((0.7, 0.9, 1.1, 1.4))}" '
                    f'fill="{arms[ai][1]}" opacity="{rnd.uniform(0.25, 0.85):.2f}"/>')
    out.append(f'<g transform="translate({cx},{cy}) scale(1,{ry})"><circle r="{R*0.9}" fill="url(#disc)"/>'
               f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{D}" repeatCount="indefinite"/>'
               + "".join(dust) + '</g></g>')
    # core with the name in the middle
    out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="78" ry="40" fill="url(#core)"/>')
    out.append(f'<text x="{cx}" y="{cy+6}" font-size="17" font-weight="800" fill="{t["text"]}" text-anchor="middle" '
               f'font-family="{SANS}" letter-spacing="0.5">{CENTER_NAME}'
               f'<animate attributeName="opacity" values="0.85;1;0.85" dur="4s" repeatCount="indefinite"/></text>')

    # pinned repos on elliptical orbits, spread out so labels do not meet
    n = len(pinned)
    for i, r in enumerate(pinned):
        rr = R * (0.52 + 0.42 * i / max(n - 1, 1))
        th = 2 * math.pi * i / n + 0.6
        a, b = rr, rr * ry
        x0, yy0 = cx + a * math.cos(th), cy + b * math.sin(th)
        x1, yy1 = cx + a * math.cos(th + math.pi), cy + b * math.sin(th + math.pi)
        path = f"M0,0 A{a:.1f},{b:.1f} 0 1 1 {x1-x0:.1f},{yy1-yy0:.1f} A{a:.1f},{b:.1f} 0 1 1 0,0"
        c = lang_color(r, t)
        size = 4.2 + 2.0 * math.sqrt(r["stargazerCount"])
        g = (f'<circle r="{size*3.2:.1f}" fill="{c}" opacity="0.3" filter="url(#blur)"/>'
             f'<circle r="{size:.1f}" fill="{c}"/><circle r="{size*0.45:.1f}" fill="#ffffff" opacity="0.9"/>'
             f'<text x="{size+6:.1f}" y="4" font-size="11.5" font-weight="700" fill="{t["text"]}" font-family="{SANS}">{escape(r["name"])}'
             f'<tspan fill="{t["muted"]}" font-weight="400"> ★{r["stargazerCount"]}</tspan></text>')
        out.append(f'<g transform="translate({x0:.1f},{yy0:.1f})"><g>{g}'
                   f'<animateMotion path="{path}" dur="{D}" repeatCount="indefinite"/></g></g>')
    return "\n".join(out), H


# ------------------------------------------------------------------ city
def city(days, total, t, y0):
    """Isometric city laid out like GitHub's graph turned on its side: weeks run up to the
    right, so the newest week is at the top, and inside a week Sunday is at the back and
    Saturday at the front.
    Every day is a tile, so empty days still show as a grid. Buildings rise in slowly,
    then their heights move in a wave that travels across the weeks."""
    H = 390
    active = sum(1 for d in days if d["count"] > 0)
    busiest = max((d["count"] for d in days), default=0)
    out = [glass(12, y0, W - 24, H, t, "CONTRIBUTION CITY", "every tile is a day · taller means more commits")]
    total_s = f"{total/1000:.1f}K" if total >= 1000 else str(total)
    out.append(f'<text x="32" y="{y0+92}" font-size="40" font-weight="800" fill="{t["text"]}" font-family="{SANS}">{total_s}</text>')
    out.append(f'<text x="32" y="{y0+114}" font-size="11.5" fill="{t["muted"]}">contributions in the last year</text>')
    out.append(f'<text x="32" y="{y0+150}" font-size="11.5" fill="{t["text"]}"><tspan fill="{t["accent"]}" font-weight="700">{active}</tspan> active days</text>')
    out.append(f'<text x="32" y="{y0+170}" font-size="11.5" fill="{t["text"]}">busiest day <tspan fill="{t["accent"]}" font-weight="700">{busiest}</tspan></text>')

    a, b, hmax, slab = 8.4, 4.2, 50, 2.2
    ox, oy = 320, y0 + 125  # oy is the top of the newest week; tall buildings rise above it
    lv = t["levels"]
    WAVE, AMP = 4.0, 0.38  # seconds per wave, height swing

    def faces(X, Y, h):
        """Left, bottom and right corners of the footprint; the building's three visible faces."""
        L, B, R, T = (X, Y), (X + a, Y + b), (X + 2 * a, Y), (X + a, Y - b)
        up = lambda p: f"{p[0]:.1f},{p[1]-h:.1f}"
        dn = lambda p: f"{p[0]:.1f},{p[1]:.1f}"
        return (f"{dn(L)} {dn(B)} {up(B)} {up(L)}",            # front-left face
                f"{dn(B)} {dn(R)} {up(R)} {up(B)}",            # front-right face
                f"{up(L)} {up(T)} {up(R)} {up(B)}")            # top

    weeks = {}
    for d in days:
        weeks.setdefault(d["w"], []).append(d)
    last = max(weeks, default=0)
    for w in sorted(weeks, reverse=True):  # newest week is furthest back, so it is drawn first
        cells = []
        for d in sorted(weeks[w], key=lambda d: d["d"]):  # Sunday (back) to Saturday (front)
            X, Y = ox + (w + d["d"]) * a, oy + (last - w + d["d"]) * b
            if d["count"] == 0:
                fl, fr, tp = faces(X, Y, slab)
                g = t["ground"]
                cells.append(f'<polygon points="{fl}" fill="{shade(g,0.75)}"/><polygon points="{fr}" fill="{shade(g,0.6)}"/>'
                             f'<polygon points="{tp}" fill="{g}" stroke="{t["grid"]}" stroke-width="0.7"/>')
                continue
            top = lv[d["level"]]
            h = slab + 3 + (hmax - 3) * math.sqrt(d["count"] / max(busiest, 1))
            hs = [h, h * (1 + AMP), h, h * (1 - AMP * 0.6), h]
            polys = []
            for idx, col in ((0, shade(top, 0.72)), (1, shade(top, 0.52)), (2, top)):
                vals = ";".join(faces(X, Y, hh)[idx] for hh in hs)
                stroke = f' stroke="{shade(top,0.45)}" stroke-width="0.5"' if idx == 2 else ""
                polys.append(f'<polygon points="{faces(X, Y, h)[idx]}" fill="{col}"{stroke}>'
                             f'<animate attributeName="points" values="{vals}" dur="{WAVE}s" begin="{-((w*0.11)%WAVE):.2f}s" '
                             f'calcMode="spline" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" '
                             f'repeatCount="indefinite"/></polygon>')
            cells.append("".join(polys))
        delay = 0.6 + w * 0.11  # slower rise: the whole city is up after about 7 s
        k = delay / (delay + 1.2)  # starts at 0s so a renderer without SMIL still shows the city
        out.append(f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1" dur="{delay+1.2:.2f}s" fill="freeze"/>'
                   f'<animateTransform attributeName="transform" type="translate" values="0 24;0 24;0 0" keyTimes="0;{k:.3f};1" '
                   f'dur="{delay+1.2:.2f}s" calcMode="spline" keySplines="0 0 1 1;0.2 0.7 0.3 1" fill="freeze"/>'
                   + "".join(cells) + "</g>")
    return "\n".join(out), H


# ------------------------------------------------------------------ page
def build_profile(user, pinned, theme):
    t = THEMES[theme]
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [dict(w=w, d=d["weekday"], count=d["contributionCount"], level=LEVEL[d["contributionLevel"]])
            for w, wk in enumerate(cal["weeks"]) for d in wk["contributionDays"]]
    total = cal["totalContributions"]

    y = 612
    g_svg, gh = galaxy(pinned, t, y); y += gh + 14
    c_svg, ch = city(days, total, t, y); y += ch + 12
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
{defs(t)}
<radialGradient id="core"><stop offset="0" stop-color="{t['core']}" stop-opacity="0.55"/><stop offset="0.5" stop-color="{t['core']}" stop-opacity="0.18"/><stop offset="1" stop-color="{t['core']}" stop-opacity="0"/></radialGradient>
<radialGradient id="disc"><stop offset="0" stop-color="#a371f7" stop-opacity="0.18"/><stop offset="1" stop-color="#a371f7" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" x2="1"><stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0.95"/></linearGradient>
{orb_defs}
<clipPath id="frame"><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12"/></clipPath>
</defs>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="url(#bg)"/>
<g clip-path="url(#frame)">{orbs}{sky}</g>
{card_body(theme)}
{g_svg}
{c_svg}
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{t['frame']}"/>
</svg>
'''


# ------------------------------------------------------------------ repo cards
def wrap(text, width, lines):
    words, out, cur = (text or "").split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > width:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    if cur:
        out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][: width - 1].rstrip(" ,.") + "…"
    return out


def ago(iso):
    days = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    if days < 1:
        return "pushed today"
    if days < 30:
        return f"pushed {days}d ago"
    return f"pushed {days // 30}mo ago"


def build_repo_card(repo, theme):
    t = THEMES[theme]
    w, h = 430, 196
    c = lang_color(repo, t)
    langs = repo["languages"]
    top = langs["edges"][0] if langs["edges"] else None
    pct = round(100 * top["size"] / max(langs["totalSize"], 1)) if top else 0
    lname = top["node"]["name"] if top else "n/a"
    rr, circ = 27, 2 * math.pi * 27
    arc = circ * pct / 100

    desc = "".join(f'<text x="20" y="{96+i*16}" font-size="10.5" fill="{t["muted"]}">{escape(l)}</text>'
                   for i, l in enumerate(wrap(repo["description"], 44, 2)))
    tags, tx = [], 20
    for node in repo["repositoryTopics"]["nodes"]:
        name = node["topic"]["name"]
        tw = 12 + len(name) * 6.2
        tags.append(f'<rect x="{tx}" y="{136}" width="{tw:.0f}" height="18" rx="9" fill="{t["pill"]}" stroke="{c}" stroke-opacity="0.35"/>'
                    f'<text x="{tx+tw/2:.0f}" y="{148.5}" font-size="9.5" fill="{t["text"]}" text-anchor="middle">{escape(name)}</text>')
        tx += tw + 6

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{MONO}">
<defs>
{defs(t)}
<radialGradient id="orb" cx="0.12" cy="0.1" r="0.7"><stop offset="0" stop-color="{c}" stop-opacity="{t['orb_op']+0.08}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>
<radialGradient id="orb2" cx="0.95" cy="1" r="0.6"><stop offset="0" stop-color="#58a6ff" stop-opacity="{t['orb_op']}"/><stop offset="1" stop-color="#58a6ff" stop-opacity="0"/></radialGradient>
</defs>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#bg)"/>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#orb)"/>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#orb2)"/>
{glass(8.5, 8.5, w-17, h-17, t)}
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="none" stroke="{c}" stroke-opacity="0.45"/>
<circle cx="22" cy="28" r="3" fill="{c}"/>
<text x="32" y="32" font-size="10" fill="{t['muted']}">{LOGIN}/{escape(repo['name'])}</text>
<circle cx="{w-24}" cy="28" r="3.5" fill="{t['accent']}"><animate attributeName="opacity" values="1;0.3;1" dur="2.4s" repeatCount="indefinite"/></circle>
<line x1="9" y1="44" x2="{w-9}" y2="44" stroke="{t['glass_stroke']}" stroke-opacity="0.08"/>
<text x="20" y="74" font-size="17" font-weight="700" fill="{t['text']}">{escape(repo['name'])}<tspan fill="{c}"> _<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.55;1" dur="1.1s" repeatCount="indefinite"/></tspan></text>
{desc}
{"".join(tags)}
<text x="20" y="178" font-size="10.5" fill="{t['muted']}"><tspan fill="{c}">★</tspan> {repo['stargazerCount']}   ·   {ago(repo['pushedAt'])}</text>
<g transform="translate({w-62},96)">
<circle r="{rr}" fill="none" stroke="{t['pill']}" stroke-width="7"/>
<circle r="{rr}" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round" stroke-dasharray="{arc:.1f} {circ:.1f}" transform="rotate(-90)">
<animate attributeName="stroke-dasharray" values="0 {circ:.1f};{arc:.1f} {circ:.1f}" dur="1.4s" calcMode="spline" keyTimes="0;1" keySplines="0.3 0 0.2 1"/></circle>
<text y="4" font-size="12" font-weight="700" fill="{t['text']}" text-anchor="middle">{pct}%</text>
<text y="{rr+20}" font-size="9.5" fill="{t['muted']}" text-anchor="middle">{escape(lname)}</text>
</g>
</svg>
'''


START, END = "<!-- pinned-cards:start -->", "<!-- pinned-cards:end -->"


def readme_cards(pinned):
    """Markdown for the pinned repo cards, two per row, each linked to its repo."""
    raw = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/output"
    cards = []
    for r in pinned:
        slug = r["name"].lower()
        alt = escape(f'{r["name"]}: {r["description"] or "repository"}', quote=True)
        cards.append(f'<a href="{r["url"]}"><picture><source media="(prefers-color-scheme: dark)" srcset="{raw}/repo-{slug}-dark.svg">'
                     f'<img src="{raw}/repo-{slug}-light.svg" width="49%" alt="{alt}"></picture></a>')
    rows = ["<p align=\"center\">\n  " + "\n  ".join(cards[i:i + 2]) + "\n</p>" for i in range(0, len(cards), 2)]
    return "\n\n".join(rows)


def sync_readme(pinned):
    """Rewrite the README block between the markers so it always matches the current pins."""
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    if START not in text or END not in text:
        return False
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{readme_cards(pinned)}\n{END}{tail}"
    if new != text:
        path.write_text(new, encoding="utf-8", newline="\n")
        print("README pinned cards updated")
        return True
    return False


def main():
    user = fetch()
    pinned = [n for n in user["pinnedItems"]["nodes"] if n]
    OUT.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        files = {f"profile-{theme}.svg": build_profile(user, pinned, theme)}
        for r in pinned:
            files[f"repo-{r['name'].lower()}-{theme}.svg"] = build_repo_card(r, theme)
        for name, svg in files.items():
            (OUT / name).write_text(svg, encoding="utf-8")
            print("wrote", OUT / name)
    sync_readme(pinned)


if __name__ == "__main__":
    main()
