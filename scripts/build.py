#!/usr/bin/env python3
"""Generate the SVG cards used by the profile README.

Reads public data from the GitHub GraphQL API (token from GH_TOKEN or
GITHUB_TOKEN) and writes assets/*.svg. Standard library only.
"""
import datetime as dt
import json
import os
import urllib.request
from html import escape
from pathlib import Path

USER = "naughty00shortie"
NAME = "Albertus van der Walt"
OUT = Path(__file__).resolve().parent.parent / "assets"

# palette
BG, BAR, LINE = "#141321", "#0f0e1a", "#2b2940"
TEXT, MUTED, DIM = "#e4e2f5", "#8b88a8", "#1e1c30"
PINK, CYAN, YELLOW, GREEN, RED = "#fe428e", "#a9fef7", "#f8d847", "#7ee787", "#ff6b6b"
HEAT = ["#1e1c30", "#5a1f3d", "#8f2a5a", "#c93578", "#fe428e"]
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
LANG_COLOR = {"PowerShell": "#5391fe", "GDScript": "#478cbf"}  # too dark on this background otherwise

ICON_BRANCH = "M9.5 3.25a2.25 2.25 0 1 1 3 2.122V6A2.5 2.5 0 0 1 10 8.5H6a1 1 0 0 0-1 1v1.128a2.251 2.251 0 1 1-1.5 0V5.372a2.25 2.25 0 1 1 1.5 0v1.836A2.493 2.493 0 0 1 6 7h4a1 1 0 0 0 1-1v-.628A2.25 2.25 0 0 1 9.5 3.25Zm-6 0a.75.75 0 1 0 1.5 0 .75.75 0 0 0-1.5 0Zm8.25-.75a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5ZM4.25 12a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Z"

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

QUERY = """
{ user(login: "%s") {
    createdAt
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes { name
              languages(first: 12, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
    contributionsCollection { contributionCalendar {
      totalContributions weeks { contributionDays { date contributionCount } } } }
} }""" % USER


def fetch():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("set GH_TOKEN or GITHUB_TOKEN")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-build"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


# ---------- svg helpers ----------

def mono(x, y, s, size=13, fill=TEXT, weight=400, anchor="start", extra=""):
    """Monospace text with a forced width, so layout is the same in every font."""
    w = round(len(s) * size * 0.6, 1)
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" textLength="{w}" lengthAdjust="spacingAndGlyphs" {extra}>{escape(s)}</text>'), w


def icon(path, x, y, fill, scale=1.0):
    return f'<path transform="translate({x} {y}) scale({scale})" fill="{fill}" d="{path}"/>'


def svg(w, h, body, style="", label=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label)}"><title>{escape(label)}</title><style>{style}{REDUCED}</style>{body}</svg>\n')


def frame(w, h, rx=12):
    return f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{BG}" stroke="{LINE}"/>'


def eyebrow(x, y, s, fill=PINK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="11" font-weight="600" letter-spacing="1.4" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(s.upper())}</text>')


# ---------- header ----------

def header(user, days):
    W, H = 840, 330
    total = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    repos = user["repositories"]["totalCount"]
    since = user["createdAt"][:4]
    css, b = [], [frame(W, H)]
    css.append("@keyframes on{from{opacity:0}to{opacity:1}}@keyframes off{to{opacity:0}}"
               "@keyframes blink{50%{opacity:0}}"
               ".k,.o{animation:on .01s both}.o{animation-duration:.25s}")

    # window chrome
    b.append(f'<path d="M.5 38.5H{W - .5}" stroke="{LINE}"/>')
    for i, c in enumerate((PINK, YELLOW, GREEN)):
        b.append(f'<circle cx="{24 + i * 18}" cy="19.5" r="5.5" fill="{c}"/>')
    b.append(mono(W / 2, 24, f"{USER}: ~", 12, MUTED, anchor="middle")[0])

    def prompt(y, at):
        return (f'<path class="o" style="animation-delay:{at}s" d="M33 {y - 10}l5 5-5 5" fill="none" '
                f'stroke="{PINK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')

    def typed(n, y, cmd, at, step=0.07, cw=9):
        x0 = 50
        spans = "".join(
            f'<tspan class="k" x="{x0 + i * cw}" style="animation-delay:{at + i * step:.2f}s">{escape(ch)}</tspan>'
            for i, ch in enumerate(cmd) if ch != " ")
        end = at + len(cmd) * step
        css.append(f"@keyframes c{n}{{to{{transform:translateX({len(cmd) * cw}px)}}}}"
                   f".c{n}{{opacity:0;animation:on .01s {at - .3:.2f}s both,"
                   f"c{n} {len(cmd) * step:.2f}s steps({len(cmd)}) {at:.2f}s both,off .01s {end + .15:.2f}s forwards}}")
        b.append(f'<text y="{y}" font-family="{MONO}" font-size="15" fill="{TEXT}">{spans}</text>')
        b.append(f'<rect class="c{n}" x="{x0}" y="{y - 13}" width="8" height="17" fill="{TEXT}"/>')
        return end

    # $ whoami
    b.append(prompt(72, 0.1))
    t = typed(1, 72, "whoami", 0.4)
    b.append(f'<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="0">'
             f'<stop offset="0" stop-color="{PINK}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient></defs>')
    b.append(f'<g class="o" style="animation-delay:{t + .2:.2f}s">'
             f'<text x="31" y="120" font-family="{SANS}" font-size="36" font-weight="800" letter-spacing="-.5" '
             f'fill="url(#g)">{escape(NAME)}</text>'
             + mono(32, 146, f"developer · South Africa · on GitHub since {since}", 14, MUTED)[0] + "</g>")

    # $ ls ~/building
    t2 = t + 0.7
    b.append(prompt(186, t2))
    t = typed(2, 186, "ls ~/building", t2 + 0.2)
    x, row = 32, []
    for d in ("claude-code-mods", "3d-printing", "self-hosted", "game-jams"):
        s, w = mono(x, 214, d, 15, CYAN, 600)
        row.append(s)
        row.append(mono(x + w, 214, "/", 15, MUTED)[0])
        x += w + 9 * 4
    b.append(f'<g class="o" style="animation-delay:{t + .2:.2f}s">{"".join(row)}</g>')

    # final prompt + cursor
    t3 = t + 0.7
    b.append(prompt(252, t3))
    css.append(f".cur{{animation:on .01s {t3:.2f}s both,blink 1.1s steps(1) {t3:.2f}s infinite}}")
    b.append(f'<rect class="cur" x="50" y="239" width="8" height="17" fill="{TEXT}"/>')

    # status line
    y0, yb = 284, 312
    b.append(f'<path d="M1 {y0}H{W - 1}V{H - 12}a11 11 0 0 1-11 11H12a11 11 0 0 1-11-11Z" fill="{BAR}"/>'
             f'<path d="M.5 {y0}.5H{W - .5}" stroke="{LINE}"/>')
    x = 30

    def sep():
        nonlocal x
        b.append(f'<path d="M{x + 14}.5 {y0 + 14}V{H - 14}" stroke="{LINE}"/>')
        x += 29

    def put(s, fill=TEXT, weight=400, gap=7):
        nonlocal x
        el, w = mono(x, yb, s, 13, fill, weight)
        b.append(el)
        x += w + gap

    b.append(icon(ICON_BRANCH, x, yb - 12, CYAN, 0.9))
    x += 20
    put("main", CYAN, 600, 0)
    sep()
    put(str(repos), TEXT, 600)
    put("public repos", MUTED, gap=0)
    sep()
    put(f"{total:,}", TEXT, 600)
    put("contributions this year", MUTED, gap=0)
    sep()
    put("7d", MUTED, gap=9)
    week = days[-7:]
    hi = max(1, max(c for _, c in days))
    for _, c in week:
        b.append(f'<rect x="{x}" y="{yb - 11}" width="9" height="13" rx="2" fill="{HEAT[level(c, hi)]}"/>')
        x += 12
    x += 5
    put(str(sum(c for _, c in week)), TEXT, 600)
    today = dt.date.fromisoformat(days[-1][0])
    b.append(mono(W - 30, yb, f"updated {today.day} {today:%b}", 13, MUTED, anchor="end")[0])

    label = (f"{NAME}, developer in South Africa. Builds Claude Code mods, 3D-printing tools, self-hosted "
             f"services and game-jam games. {repos} public repos, {total:,} contributions this year.")
    return svg(W, H, "".join(b), "".join(css), label)


# ---------- languages ----------

def lang_top(user):
    sizes, colors = {}, {}
    for r in user["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            sizes[n] = sizes.get(n, 0) + e["size"]
            colors[n] = LANG_COLOR.get(n, e["node"]["color"] or MUTED)
    ranked = sorted(sizes.items(), key=lambda kv: -kv[1])
    top, rest = ranked[:7], ranked[7:]
    if rest:
        top.append(("Other", sum(v for _, v in rest)))
        colors["Other"] = "#5c5a75"
    return top, colors, sum(v for _, v in top) or 1


def languages(user):
    W, H = 840, 132
    top, colors, total = lang_top(user)
    x0, bw = 32, W - 64
    b = [frame(W, H), eyebrow(x0, 34, "Languages"), eyebrow(W - 32, 34, "public repos, by bytes", MUTED, "end")]
    b.append(f'<clipPath id="r"><rect x="{x0}" y="50" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#r)">')
    x = x0
    for i, (n, v) in enumerate(top):
        w = bw * v / total
        b.append(f'<rect class="g" style="animation-delay:{i * .08:.2f}s" x="{x:.1f}" y="50" width="{max(w - 2, 1):.1f}" '
                 f'height="10" fill="{colors[n]}"/>')
        x += w
    b.append("</g>")
    col = bw / 4
    for i, (n, v) in enumerate(top):
        cx, cy = x0 + (i % 4) * col, 88 + (i // 4) * 24
        b.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{colors[n]}"/>')
        b.append(f'<text x="{cx + 18}" y="{cy}" font-family="{SANS}" font-size="13" fill="{TEXT}">{escape(n)}'
                 f'<tspan fill="{MUTED}" font-family="{MONO}" font-size="12" dx="8">{100 * v / total:.1f}%</tspan></text>')
    css = "@keyframes g{from{opacity:0}}.g{animation:g .5s both}"
    label = "Languages across public repos: " + ", ".join(f"{n} {100 * v / total:.0f}%" for n, v in top)
    return svg(W, H, "".join(b), css, label)


# ---------- activity ----------

def level(c, hi):
    if c <= 0:
        return 0
    return min(4, 1 + int(4 * c / (hi + 1)))


def streaks(days):
    best = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        best = max(best, run)
    cur, tail = 0, days[:]
    if tail and tail[-1][1] == 0:  # today may simply not have happened yet
        tail = tail[:-1]
    for _, c in reversed(tail):
        if not c:
            break
        cur += 1
    return cur, best


def activity(user):
    W, H = 840, 216
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    counts = sorted(c for _, c in days if c)
    hi = counts[int(len(counts) * .95)] if counts else 1  # cap so one huge day doesn't flatten the rest
    cell, gap = 11, 3
    step = cell + gap
    x0 = (W - (len(weeks) * step - gap)) / 2
    y0 = 70
    b = [frame(W, H), eyebrow(32, 34, "Contributions"), eyebrow(W - 32, 34, "last 12 months", MUTED, "end")]
    last_month = None
    for i, w in enumerate(weeks):
        first = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if first.month != last_month and first.day <= 7 and i < len(weeks) - 2:
            b.append(f'<text x="{x0 + i * step:.1f}" y="{y0 - 8}" font-family="{MONO}" font-size="10" fill="{MUTED}">'
                     f'{first.strftime("%b")}</text>')
        last_month = first.month
        col = []
        for d in w["contributionDays"]:
            wd = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7  # Sunday on top, like GitHub
            col.append(f'<rect x="{x0 + i * step:.1f}" y="{y0 + wd * step}" width="{cell}" height="{cell}" rx="2.5" '
                       f'fill="{HEAT[level(d["contributionCount"], hi)]}"/>')
        b.append(f'<g class="w" style="animation-delay:{i * .018:.3f}s">{"".join(col)}</g>')
    cur, best = streaks(days)
    busiest = max(days, key=lambda d: d[1])
    stats = [(f"{cal['totalContributions']:,}", "contributions"), (str(cur), "day streak"),
             (str(best), "longest streak"), (str(busiest[1]), "busiest day")]
    x = x0
    for v, k in stats:
        el, w = mono(x, H - 22, v, 15, TEXT, 700)
        b.append(el)
        b.append(f'<text x="{x + w + 7}" y="{H - 22}" font-family="{SANS}" font-size="12" fill="{MUTED}">{k}</text>')
        x += w + 7 + len(k) * 6.4 + 30
    lx = W - x0 - 5 * step - 62  # legend
    b.append(f'<text x="{lx - 6}" y="{H - 22}" font-family="{SANS}" font-size="11" fill="{MUTED}" text-anchor="end">less</text>')
    for i, c in enumerate(HEAT):
        b.append(f'<rect x="{lx + i * step}" y="{H - 32}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>')
    b.append(f'<text x="{lx + 5 * step + 4}" y="{H - 22}" font-family="{SANS}" font-size="11" fill="{MUTED}">more</text>')
    css = "@keyframes w{from{opacity:0;transform:translateY(4px)}}.w{animation:w .4s both}"
    label = (f"{cal['totalContributions']:,} contributions in the last 12 months. Current streak {cur} days, "
             f"longest {best} days, busiest day {busiest[1]}.")
    return svg(W, H, "".join(b), css, label), days


def main():
    user = fetch()
    OUT.mkdir(exist_ok=True)
    act, days = activity(user)
    files = {"activity.svg": act, "header.svg": header(user, days), "languages.svg": languages(user)}
    top, colors, total = lang_top(user)
    cur, best = streaks(days)
    files["data.json"] = json.dumps({
        "updated": days[-1][0],
        "since": user["createdAt"][:4],
        "repos": user["repositories"]["totalCount"],
        "contributions": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "streak": cur, "longestStreak": best,
        "languages": [{"name": n, "color": colors[n], "pct": round(100 * v / total, 1)} for n, v in top],
        "days": days,
    }, separators=(",", ":")) + chr(10)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"wrote assets/{name} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()
