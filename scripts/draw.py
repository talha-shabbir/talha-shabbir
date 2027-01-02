#!/usr/bin/env python3
"""
Draws every picture on my GitHub profile: the room, and the cards underneath it.

    GH_USER=you GH_TOKEN=... python scripts/draw.py --out pictures

Only public repositories are read, so private commit messages never appear.
Preview another moment with --time 2026-07-20T19:15 and --weather rain.
Standard library only, so there is nothing to install.
"""
import argparse
import datetime as dt
import json
import math
import os
import textwrap
import urllib.request
from html import escape

import room
from street import PKT, PRESETS, fetch_weather, get_json

INTRO = [
    ["I'm a developer in Islamabad who builds things around", "what I love: sports, films and Middle-earth."],
    ["I make web and mobile apps, from the database to the", "screen, mostly in TypeScript."],
    ["Currently exploring AI engineering."],
]
STATUS = "Open to software engineering roles"
TOOLS = [
    ("WHAT I USE MOST", ["TypeScript, React, React Native,", "NestJS, PostgreSQL"]),
    ("ALSO USED", ["JavaScript, Python, C++, SQL,", "Node.js, Prisma"]),
]
CARD, LINE, TEXT, MUTED, GREEN = "#161b22", "#30363d", "#f0f6fc", "#9198a1", "#56d364"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
PER_REPO = 4  # so one busy project does not fill the whole screen
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"

BAT = """
.............
..........hh.
.........hh..
........hh...
....bb.hh....
...bbbbh.....
..bbbbbb.....
.bbbbbb......
.bbbbb...rr..
.bbbb...rrrr.
..bb....rwwr.
........rrrr.
.........rr.."""
FILM = """
.............
.ww.ww.ww.ww.
..ww.ww.ww.w.
.yyyyyyyyyyy.
.ykkkkkkkkky.
.ykkkwkkkkky.
.ykkkwwkkkky.
.ykkkwwwkkky.
.ykkkwwkkkky.
.ykkkwkkkkky.
.ykkkkkkkkky.
.yyyyyyyyyyy.
............."""
RING = """
.............
....ggggg....
...gGGGGGg...
..gg.....gg..
.gg.......gg.
.gG.......Gg.
.gG.......Gg.
.gG.......Gg.
.gg.......gg.
..gg.....gg..
...gGGGGGg...
....ggggg....
............."""
SERVERS = """
.............
.sssssssssss.
.sa.a.kkkkks.
.sssssssssss.
.............
.sssssssssss.
.sa.e.kkkkks.
.sssssssssss.
.............
.sssssssssss.
.sa.a.kkkkks.
.sssssssssss.
............."""
# repo -> (name on the card, picture, background, colours)
PROJECTS = {
    "PitchUp": ("PitchUp", BAT, "#17452f", {"h": "#3a72c4", "b": "#e8c98f", "r": "#e0453d", "w": "#ffe9dc"}),
    "FilmFinder": ("FilmFinder", FILM, "#4a3f16", {"w": "#fff3d1", "y": "#f1d15a", "k": "#1d1a10"}),
    "lord-of-the-rings-timeline": ("The Third Age", RING, "#3a1d4d", {"g": "#f2b632", "G": "#ffe08a"}),
    "infra-monitor": ("Infra Monitor", SERVERS, "#173554", {"s": "#6ea8e8", "k": "#2b5c92", "a": "#56d364", "e": "#ff6b5e"}),
}
QUERY = """query($u:String!){user(login:$u){id
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
    totalCount nodes{name description primaryLanguage{name color}
      defaultBranchRef{target{...on Commit{history(first:12){nodes{messageHeadline committedDate author{user{login}}}}}}}}}
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
# every commit of mine that is in a public repository today, on its main branch
COUNT = """query($u:String!){user(login:$u){repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){
  nodes{defaultBranchRef{target{...on Commit{history(author:{id:"%s"}){totalCount}}}}}}}}"""


# ---------- live data ----------
def ask(query, user, token):
    data = get_json(urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"}))
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    return data["data"]["user"]


def fetch_profile(user, token):
    me = ask(QUERY, user, token)
    counted = ask(COUNT % me["id"], user, token)["repositories"]["nodes"]
    commit_count = sum(r["defaultBranchRef"]["target"]["history"]["totalCount"] for r in counted if r["defaultBranchRef"])
    repos = me["repositories"]["nodes"]
    commits = []
    for repo in repos:
        if repo["name"].lower() == user.lower() or not repo["defaultBranchRef"]:
            continue  # this profile's own commits are not interesting
        taken = 0
        for commit in repo["defaultBranchRef"]["target"]["history"]["nodes"]:
            author = (commit["author"] or {}).get("user") or {}
            if author.get("login") == user and not commit["messageHeadline"].startswith("Merge ") and taken < PER_REPO:
                taken += 1
                commits.append((commit["committedDate"], repo["name"], commit["messageHeadline"]))
    commits.sort(key=lambda x: x[0], reverse=True)
    activity = me["contributionsCollection"]
    weeks = [[day["contributionCount"] for day in week["contributionDays"]] for week in activity["contributionCalendar"]["weeks"]]
    # one year only: asked year by year, GitHub moves commits near midnight between days at random
    current, best = streaks([n for week in weeks for n in week])
    return {
        "repos": me["repositories"]["totalCount"],
        "projects": {r["name"]: r for r in repos},
        "commits": [(repo, message) for _, repo, message in commits[:12]],
        "commit_count": commit_count,
        "total": activity["contributionCalendar"]["totalContributions"], "weeks": weeks, "current": current, "best": best,
    }


def streaks(days):
    """Current and best run of days with contributions. A quiet today does not end a run yet."""
    best = run = 0
    for count in days:
        run = run + 1 if count else 0
        best = max(best, run)
    if days and not days[-1]:
        run = 0
        for count in reversed(days[:-1]):
            if not count:
                break
            run += 1
    return run, best


# ---------- drawing ----------
def sprite(x, y, size, lines, palette):
    """Pixel art, as one rectangle per run of the same colour."""
    out = []
    for j, line in enumerate(lines):
        i = 0
        while i < len(line):
            k = i
            while k < len(line) and line[k] == line[i]:
                k += 1
            if line[i] in palette:
                out.append(f'<rect x="{x + i * size:g}" y="{y + j * size:g}" width="{(k - i) * size:g}" height="{size:g}" fill="{palette[line[i]]}"/>')
            i = k
    return "".join(out)


def pixels(x, y, size, words, colour):
    out = []
    for ch in words.upper():
        if ch in room.BIG:
            out.append(sprite(x, y, size, room.BIG[ch].split(), {"1": colour}))
        x += 6 * size
    return "".join(out)


def text(x, y, words, size, colour=TEXT, font="sans", weight=400, extra=""):
    return f'<text class="{font}" x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{colour}"{extra}>{escape(str(words))}</text>'


def svg(width, height, label, body, card=True):
    panel = f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12" fill="{CARD}" stroke="{LINE}"/>' if card else ""
    label = escape(label)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">'
            f'<title>{label}</title><style>.sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}</style>{panel}'
            f'<g shape-rendering="crispEdges">{body}</g></svg>\n')


def plural(n, word):
    return f"{n:,} {word if n == 1 else word + 's'}"


def about():
    body = pixels(36, 34, 2.5, "> ABOUT", GREEN) + text(36, 104, "Talha Shabbir", 32, weight=700)
    y = 146
    for paragraph in INTRO:
        for line in paragraph:
            body += text(36, y, line, 17)
            y += 26
        y += 14
    body += text(36, y + 10, STATUS, 17, GREEN, weight=600)
    body += f'<rect x="546" y="36" width="1" height="288" fill="{LINE}"/>' + pixels(582, 34, 2.5, "> TOOLS", GREEN)
    y = 92
    for group, lines in TOOLS:
        body += text(582, y, group, 12, MUTED, "mono", extra=' letter-spacing="1.5"')
        for line in lines:
            y += 24
            body += text(582, y, line, 16)
        y += 44
    words = " ".join(line for paragraph in INTRO for line in paragraph)
    tools = " ".join(f"{group.capitalize()}: {' '.join(lines)}." for group, lines in TOOLS)
    return svg(900, 360, f"About Talha Shabbir. {words} {STATUS}. {tools}", body)


def stats(me):
    cells = [(f"{me['commit_count']:,}", "PUBLIC COMMITS"), (f"{me['repos']:,}", "PUBLIC REPOS"), (f"{me['best']}D", "BEST STREAK")]
    gap = (840 - sum(len(word) * 12 for _, word in cells)) / (len(cells) - 1)
    x, body = 30, ""
    for n, word in cells:
        body += pixels(x, 20, 4, n, TEXT) + pixels(x, 58, 2, word, MUTED)
        x += len(word) * 12 + gap
    return svg(900, 90, ", ".join(f"{n} {w.lower()}" for n, w in cells), body)


def heading():
    return svg(900, 48, "Projects", pixels(14, 12, 3.5, "> PROJECTS", GREEN)
               + f'<path d="M244,25 H886" stroke="{LINE}" stroke-width="2" stroke-dasharray="8 7"/>', card=False)


def project(repo):
    name, picture, back, colours = PROJECTS[repo["name"]]
    about_it = "".join(ch for ch in repo["description"] or "" if ord(ch) < 0x2190).strip()
    lines = textwrap.wrap(about_it, 35)
    if len(lines) > 3:
        lines = lines[:3]
        lines[2] = lines[2][:33].rstrip(" ,.") + "…"
    body = f'<rect x="16" y="34" width="104" height="104" rx="8" fill="{back}"/>' + sprite(16, 34, 8, picture.strip("\n").split("\n"), colours)
    body += text(138, 44, name, 18, font="mono", weight=700)
    for i, line in enumerate(lines):
        body += text(138, 70 + i * 20, line, 14.5, MUTED)
    language = repo["primaryLanguage"]
    if language:
        body += f'<rect x="138" y="136" width="12" height="12" fill="{language["color"]}"/>'
        body += text(158, 147, language["name"], 13, MUTED, "mono")
    return svg(446, 172, f"{name}: {about_it}", body)


def activity(me, now):
    shades = ("#21262d", "#0e4429", "#006d32", "#26a641", "#39d353")
    weeks = me["weeks"][-26:]
    busiest = sorted(n for week in weeks for n in week if n) or [1]
    body = pixels(36, 32, 2.5, "> ACTIVITY", GREEN)
    for i, week in enumerate(weeks):
        for j, count in enumerate(week):
            level = 0 if not count else 1 + min(3, sum(count > busiest[len(busiest) * q // 4] for q in (1, 2, 3)))
            body += f'<rect x="{36 + i * 21}" y="{72 + j * 21}" width="17" height="17" fill="{shades[level]}"/>'
    stamp = f"Updated {now.day} {now:%b}, {now.strftime('%I:%M %p').lstrip('0').lower()} in Islamabad"
    body += text(36, 244, stamp, 12, MUTED, "mono")
    numbers = [("CURRENT STREAK", plural(me["current"], "day")), ("BEST STREAK", plural(me["best"], "day")), ("PAST YEAR", f"{me['total']:,}")]
    for i, (word, n) in enumerate(numbers):
        body += text(640, 82 + i * 58, word, 12, MUTED, "mono", extra=' letter-spacing="1.5"') + text(640, 108 + i * 58, n, 24, weight=700)
    return svg(900, 266, "Activity. " + ", ".join(f"{w.lower()}: {n}" for w, n in numbers) + f" contributions. {stamp}.", body)


def main():
    p = argparse.ArgumentParser(description="Draw every picture on my profile.")
    p.add_argument("--out", default="pictures")
    p.add_argument("--time", help="pretend it is this moment in Islamabad, e.g. 2026-07-20T19:15")
    p.add_argument("--weather", choices=PRESETS, help="pretend the weather is this")
    args = p.parse_args()
    now = dt.datetime.fromisoformat(args.time).replace(tzinfo=PKT) if args.time else dt.datetime.now(PKT)
    if args.weather:
        code, cloud = PRESETS[args.weather]
        # good enough sunrise and sunset for a preview: long days in June, short ones in December
        swing = 65 * math.cos(2 * math.pi * (now.timetuple().tm_yday - 172) / 365)
        weather = {"code": code, "cloud": cloud, "sunrise": 365 - swing, "sunset": 1085 + swing}
    else:
        weather = fetch_weather()
    me = fetch_profile(os.environ["GH_USER"], os.environ["GH_TOKEN"])
    pictures = {"room": room.build_svg(now, weather, me["commits"]), "about": about(), "stats": stats(me),
                "projects": heading(), "activity": activity(me, now)}
    for name in PROJECTS:
        pictures[name.lower()] = project(me["projects"][name])
    os.makedirs(args.out, exist_ok=True)
    for name, picture in pictures.items():
        with open(os.path.join(args.out, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(picture)
    print(f"{len(pictures)} pictures in {args.out}")


if __name__ == "__main__":
    main()
