#!/usr/bin/env python3
"""
Draws a street in Islamabad as it is right now, as an animated SVG.

  - the sky, sun and moon follow the real time, sunrise and sunset
  - clouds, rain, fog and temperature come from Open-Meteo (no API key needed)
  - the street lamps switch on when it gets dark or gloomy
  - the big window on the top floor is lit if I pushed code today
  - the rooftop billboard shows my GitHub contributions over the past year

Try any moment without the internet:
    python scripts/street.py --time 2026-07-20T19:15 --weather rain --pushed yes --total 500

It also asks signs.py to draw the signs below the street, next to the output file.
Standard library only, so there is nothing to install.
"""
import argparse
import datetime as dt
import json
import math
import os
import random
import urllib.request

import signs

W, H, GROUND = 900, 420, 340
PKT = dt.timezone(dt.timedelta(hours=5))
WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast?latitude=33.68&longitude=73.05"
    "&current=temperature_2m,weather_code,cloud_cover"
    "&daily=sunrise,sunset&timezone=Asia%2FKarachi&forecast_days=1"
)
# name -> (WMO weather code, cloud cover %), for --weather
PRESETS = {"clear": (0, 5), "cloudy": (3, 90), "fog": (45, 60),
           "drizzle": (53, 80), "rain": (63, 95), "storm": (95, 100), "snow": (73, 95)}


# ---------- live data ----------
def get_json(request):
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def fetch_weather():
    data = get_json(WEATHER_URL)
    now, day = data["current"], data["daily"]
    return {
        "code": now["weather_code"], "cloud": now["cloud_cover"], "temp": now["temperature_2m"],
        "sunrise": minutes(dt.datetime.fromisoformat(day["sunrise"][0])),
        "sunset": minutes(dt.datetime.fromisoformat(day["sunset"][0])),
    }


def fetch_github(user, token, now):
    """Returns (did I commit today, Pakistan time; contributions over the past year)."""
    query = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){
      today:contributionsCollection(from:$f,to:$t){commitContributionsByRepository(maxRepositories:100){
        contributions{totalCount}}}
      year:contributionsCollection{contributionCalendar{totalContributions}}}}"""
    day = now.date().isoformat()
    variables = {"u": user, "f": f"{day}T00:00:00Z", "t": f"{day}T23:59:59Z"}
    data = get_json(urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"}))
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    me = data["data"]["user"]
    commits = sum(r["contributions"]["totalCount"] for r in me["today"]["commitContributionsByRepository"])
    return commits > 0, me["year"]["contributionCalendar"]["totalContributions"]


# ---------- colour and time helpers ----------
def minutes(t):
    return t.hour * 60 + t.minute


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb(a), rgb(b)))


def describe(code):
    if code == 0: return "clear"
    if code in (1, 2): return "partly cloudy"
    if code == 3: return "overcast"
    if code in (45, 48): return "foggy"
    if 51 <= code <= 57: return "drizzle"
    if 71 <= code <= 77 or code in (85, 86): return "snow"
    if code >= 95: return "thunderstorm"
    return "rain"


def sky_at(m, sunrise, sunset):
    """Blend between hand-picked skies. Returns top, middle, horizon colour and daylight 0..1."""
    night = ("#070b1f", "#111a3a", "#25305a", 0.0)
    dawn = ("#1d2a5c", "#6a4f86", "#e58a6f", 0.28)
    rise = ("#4a78b8", "#f0a988", "#ffd9a0", 0.65)
    day = ("#3f8fd6", "#86c1ea", "#d6ecf5", 1.0)
    gold = ("#4d86c2", "#f2bd83", "#ffd58c", 0.85)
    sets = ("#37437f", "#d9637a", "#ffa65c", 0.5)
    dusk = ("#161d4a", "#4f3f7d", "#b8607c", 0.2)
    keys = [(0, night), (sunrise - 80, night), (sunrise - 25, dawn), (sunrise + 10, rise),
            (sunrise + 80, day), (sunset - 100, day), (sunset - 35, gold), (sunset, sets),
            (sunset + 25, dusk), (sunset + 75, night), (1440, night)]
    for (m0, a), (m1, b) in zip(keys, keys[1:]):
        if m0 <= m <= m1:
            t = (m - m0) / ((m1 - m0) or 1)
            return [mix(a[i], b[i], t) for i in range(3)] + [a[3] + (b[3] - a[3]) * t]
    return list(night)


def gloominess(code, cloud):
    return {"overcast": .45, "foggy": .95, "drizzle": .6, "rain": .75,
            "thunderstorm": .9, "snow": .5}.get(describe(code), cloud / 100 * .25)


def lamps_on(now, weather):
    """The street lamps' light sensor."""
    light = sky_at(minutes(now), weather["sunrise"], weather["sunset"])[3]
    return light * (1 - gloominess(weather["code"], weather["cloud"]) * .35) < .6


# ---------- the drawing ----------
def build_svg(now, weather, pushed, total):
    m, code, cloud = minutes(now), weather["code"], weather["cloud"]
    sunrise, sunset = weather["sunrise"], weather["sunset"]
    words = describe(code)
    wet = words in ("drizzle", "rain", "thunderstorm")
    top, mid, low, light = sky_at(m, sunrise, sunset)
    gloom = gloominess(code, cloud)
    grey = mix("#10131f", "#9aa6b2", light)
    top, mid, low = (mix(c, grey, gloom * .85) for c in (top, mid, low))
    light *= 1 - gloom * .35
    lamps = lamps_on(now, weather)
    rnd = random.Random(7)                              # fixed: the street itself never changes
    people = random.Random(now.date().toordinal())      # daily: which neighbours are up late

    def c(colour):
        """A surface colour as it looks in the current light."""
        return mix(mix("#0b1022", colour, .22), mix(colour, low, .08), light)

    out = []
    add = out.append

    # --- sky: stars, sun or moon, clouds
    add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    stars = max(0, 1 - light * 4) * (1 - cloud / 100 * .9) * (0 if wet or words == "foggy" else 1)
    if stars > .05:
        for i in range(90):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, 200), rnd.choice((.6, .8, 1.2))
            cls = ' class="twinkle" style="animation-delay:-%.1fs"' % rnd.uniform(0, 5) if i % 4 == 0 else ""
            add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{stars * rnd.uniform(.4, 1):.2f}"{cls}/>')

    disc = 1 - gloom * .95
    if sunrise - 10 <= m <= sunset + 10:
        t = (m - sunrise) / (sunset - sunrise)
        x, y = 60 + 780 * t, 225 - 175 * math.sin(math.pi * max(0, min(1, t)))
        low_sun = 1 - math.sin(math.pi * max(0, min(1, t)))
        col = mix("#fff6cf", "#ff9a4d", low_sun)
        add(f'<g opacity="{disc:.2f}"><circle cx="{x:.0f}" cy="{y:.0f}" r="70" fill="{col}" opacity=".35" filter="url(#soft)"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="21" fill="{col}"/></g>')
    else:
        length = 1440 - sunset + sunrise
        t = ((m - sunset) % 1440) / length
        x, y = 60 + 780 * t, 215 - 155 * math.sin(math.pi * t)
        new_moon = dt.datetime(2000, 1, 6, 18, 14, tzinfo=dt.timezone.utc)
        phase = ((now - new_moon).total_seconds() / 86400 / 29.530588853) % 1
        bulge = 17 * math.cos(2 * math.pi * phase)      # the real phase of the moon
        sweep = int(phase < .5)                         # waxing: right side lit
        inner = int(bulge > 0) ^ sweep                  # crescent or more than half
        add(f'<g opacity="{disc:.2f}" transform="translate({x:.0f} {y:.0f}) rotate(20)">'
            f'<circle r="46" fill="#cfdcff" opacity=".16" filter="url(#soft)"/>'
            f'<circle r="17" fill="{mix(top, "#8fa0cf", .18)}"/>'
            f'<path d="M0,-17 A17,17 0 0 {sweep} 0,17 A{abs(bulge):.1f},17 0 0 {inner} 0,-17 Z" fill="#f3efdc"/></g>')

    cloud_col = mix(mix("#1c2444", "#ffffff", light), grey, gloom * .7)
    for i in range(round(cloud / 100 * 9)):
        x, y, s = rnd.uniform(0, W), rnd.uniform(28, 135), rnd.uniform(.7, 1.5)
        add(f'<g class="drift" style="animation-duration:{rnd.uniform(60, 110):.0f}s;animation-delay:-{rnd.uniform(0, 60):.0f}s">'
            f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})" fill="{cloud_col}" opacity="{.5 + gloom * .3:.2f}">'
            f'<ellipse rx="52" ry="13"/><ellipse cx="-16" cy="-10" rx="22" ry="15"/><ellipse cx="14" cy="-14" rx="27" ry="19"/></g></g>')

    if words == "thunderstorm":
        add(f'<rect class="flash" width="{W}" height="260" fill="#cdd8ff"/>')

    # --- Margalla Hills, far to near
    for base, amp, colour, haze, seed in ((192, 26, "#5d7f86", .62, 1), (216, 20, "#4a7560", .4, 4), (242, 13, "#3c6648", .2, 8)):
        pts = " ".join(
            f"{x},{base - amp * (math.sin(x / 97 + seed) + .55 * math.sin(x / 41 + seed * 2) + .2 * math.sin(x / 17 + seed * 3)):.1f}"
            for x in range(0, W + 1, 12))
        add(f'<polygon points="0,{H} {pts} {W},{H}" fill="{mix(c(colour), low, haze)}"/>')

    # --- Faisal Mosque: a folded tent between four needle minarets
    marble, shade = mix(c("#f4f1e8"), low, .15), mix(c("#c3c4c4"), low, .15)
    if lamps:
        add('<ellipse cx="108" cy="232" rx="85" ry="38" fill="#ffdf9a" opacity=".28" filter="url(#soft)"/>')
        marble, shade = mix(marble, "#ffe9b8", .65), mix(shade, "#d9b679", .55)
    for x, y in ((47, 134), (169, 134), (64, 148), (152, 148)):
        add(f'<path d="M{x - 2.5},256 L{x - 2},{y + 26} L{x},{y} L{x + 2},{y + 26} L{x + 2.5},256 Z" fill="{marble}"/>'
            f'<rect x="{x - 3.5}" y="{y + 44}" width="7" height="3" fill="{shade}"/>')
    add(f'<path d="M66,256 L108,188 L150,256 Z" fill="{marble}"/><path d="M108,188 L150,256 L122,256 Z" fill="{shade}"/>'
        f'<path d="M108,188 L94,256 L122,256 Z" fill="{mix(marble, shade, .45)}"/>'
        f'<path d="M108,188 V179" stroke="#d9b54a" stroke-width="1.5"/><rect x="40" y="255" width="136" height="6" fill="{shade}"/>')

    # --- buildings
    hour = now.hour + now.minute / 60
    awake = .72 if 18 <= hour < 23 else .3 if hour >= 23 or hour < 1 else .07 if hour < 5 else .25
    glass = mix("#141a30", mix("#a9cfe4", low, .3), light)

    def window(x, y, w=18, h=24):
        on = lamps and people.random() < awake
        fill = people.choice(("#ffd98a", "#ffc766", "#ffe7b5")) if on else glass
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{c("#efe6d5")}" stroke-width="2"/>'
            f'<path d="M{x + w / 2},{y} v{h}" stroke="{c("#efe6d5")}" stroke-width="1.2"/>')

    def block(x, y, w, colour):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{GROUND - y}" fill="{c(colour)}"/>'
            f'<rect x="{x + w - 14}" y="{y}" width="14" height="{GROUND - y}" fill="#000" opacity=".09"/>'
            f'<rect x="{x - 3}" y="{y - 6}" width="{w + 6}" height="7" fill="{c(mix(colour, "#ffffff", .35))}"/>')

    def tank(x, y):     # every roof here has one
        add(f'<path d="M{x + 3},{y} v-8 M{x + 21},{y} v-8" stroke="{c("#555555")}" stroke-width="2"/>'
            f'<rect x="{x}" y="{y - 28}" width="24" height="21" rx="4" fill="{c("#3f7fb5")}"/><rect x="{x + 7}" y="{y - 32}" width="10" height="5" fill="{c("#2f6592")}"/>')

    def shop(x, w, y, name, colour, is_open):
        sign = mix(colour, "#ffffff", .08) if is_open and lamps else c(colour)
        if is_open and lamps:
            add(f'<rect x="{x}" y="{y}" width="{w}" height="22" fill="{colour}" opacity=".6" filter="url(#soft)"/>')
        add(f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="2" fill="{sign}"/>'
            f'<text x="{x + w / 2}" y="{y + 16}" class="sign" fill="{"#fff8e6" if is_open else c("#e8dfcc")}">{name}</text>')

    def shutter(x, y, w, h):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c("#8d949c")}"/>')
        add(f'<path d="{"".join(f"M{x},{y + k} h{w} " for k in range(6, int(h), 6))}" stroke="#000" stroke-opacity=".2"/>')

    # cream flats
    block(206, 186, 118, "#d9c19a")
    tank(216, 180)
    for row in range(3):
        for col in range(3):
            window(221 + col * 33, 202 + row * 40)
    add(f'<rect x="254" y="318" width="20" height="22" fill="{c("#6b4a33")}"/>')

    # chai dhaba, open until 1 am
    chai = hour >= 7 or hour < 1
    block(324, 262, 120, "#b9744f")
    if chai:
        add(f'<rect x="334" y="292" width="100" height="48" fill="{mix("#ffcf7d", c("#6d4b37"), light * .85)}"/>'
            f'<rect x="334" y="318" width="64" height="22" fill="{c("#7d4e30")}"/>'
            f'<path d="M352,318 v-8 q0,-5 6,-5 h7 q6,0 6,5 v8 Z M371,309 l7,-4" fill="{c("#c9ccd1")}" stroke="{c("#c9ccd1")}" stroke-width="2"/>')
        for k in range(3):
            add(f'<circle class="steam" style="animation-delay:-{k * 1.1:.1f}s" cx="{360 + k * 2}" cy="302" r="3" fill="#fff"/>')
        add(f'<g fill="{c("#39414f")}"><circle cx="414" cy="304" r="5.5"/><path d="M406,340 v-22 q0,-8 8,-8 t8,8 v22 Z"/></g>')
    else:
        shutter(334, 292, 100, 48)
    shop(330, 108, 264, "CHAI", "#b3261e", chai)
    for k in range(9):
        add(f'<path d="M{330 + k * 12},286 h12 v8 a6,5 0 0 1 -12,0 Z" fill="{c("#f5efe0" if k % 2 else "#c9382e")}"/>')

    # my building
    block(444, 148, 160, "#a65c48")
    tank(566, 142)
    add(f'<path d="M462,142 v-16" stroke="{c("#cccccc")}" stroke-width="2"/><path d="M452,116 a14,14 0 0 0 20,18 Z" fill="{c("#dcdfe2")}"/>')
    for row in range(2):
        for col in range(4):
            window(460 + col * 35, 238 + row * 44, 20, 26)
    window(456, 174, 18, 34)
    window(574, 174, 18, 34)
    # my window: lit when I have pushed code today
    if pushed:
        add(f'<rect x="478" y="158" width="92" height="66" fill="#ffc65c" opacity="{.75 - light * .45:.2f}" filter="url(#soft)"/>')
    room = "#ffd27a" if pushed else mix("#10162b", glass, .5)
    thing = "#3b2a2a" if pushed else mix("#05070f", glass, .25)
    add(f'<rect x="486" y="166" width="76" height="50" fill="{room}" stroke="{c("#f3ead8")}" stroke-width="3"/>')
    if pushed:
        add(f'<rect x="520" y="181" width="28" height="18" rx="1.5" fill="{thing}"/><rect class="glow" x="522" y="183" width="24" height="14" fill="#9fe3ff"/>'
            f'<path d="M524,187 h9 M526,190 h14 M526,193 h8" stroke="#1d5a78" stroke-width="1.3"/>'
            f'<path d="M534,199 v5 M487,205.5 h74" stroke="{thing}" stroke-width="3"/>'
            f'<g class="nod" fill="{thing}"><circle cx="504" cy="186" r="6"/><path d="M495,205 v-4 q0,-8 9,-8 q7,0 8,6 l5,3 v3 Z"/></g>')
    else:
        add(f'<path d="M488,168 h24 q-3,24 -12,46 h-12 Z M560,168 h-24 q3,24 12,46 h12 Z" fill="{c("#7d8db0")}" opacity=".8"/>')
    add(f'<rect x="481" y="217" width="86" height="5" fill="{c("#f3ead8")}"/>')

    # sports shop (PitchUp is my cricket app)
    sports = 10 <= hour < 22
    block(604, 236, 122, "#7f97a3")
    if sports:
        add(f'<rect x="614" y="270" width="102" height="58" fill="{mix("#ffe2a3", c("#b9d4dd"), light)}" stroke="{c("#f0f0ea")}" stroke-width="2"/>'
            f'<g transform="rotate(24 644 300)"><rect x="639" y="284" width="10" height="33" rx="3" fill="{c("#d9a765")}"/><rect x="642" y="272" width="4" height="13" fill="{c("#33363d")}"/></g>'
            f'<circle cx="672" cy="318" r="5.5" fill="{c("#b7202b")}"/><path d="M668,314 q4,4 0,8" stroke="{c("#ffffff")}" fill="none"/>'
            f'<path d="M690,326 V290 M696,326 V290 M702,326 V290 M688,289 h16" stroke="{c("#e3bf83")}" stroke-width="3"/>')
    else:
        shutter(614, 268, 102, 72)
    shop(610, 110, 240, "PITCHUP", "#1f7a4d", sports)

    # corner house with a balcony
    block(726, 204, 104, "#d8a58b")
    for col in range(3):
        window(738 + col * 30, 218)
    add(f'<rect x="732" y="262" width="92" height="5" fill="{c("#f1e3d2")}"/><path d="{"".join(f"M{x},262 v-13 " for x in range(735, 824, 8))}M732,249 h92" stroke="{c("#f1e3d2")}" stroke-width="2" fill="none"/>')
    window(738, 282)
    window(798, 282)
    add(f'<rect x="768" y="296" width="22" height="44" fill="{c("#3f5d52")}"/>')

    # rooftop billboard
    add(f'<path d="M742,198 V180 M814,198 V180 M742,198 L756,180 M814,198 L800,180" stroke="{c("#5b6068")}" stroke-width="3"/>')
    if lamps:
        add('<rect x="724" y="128" width="108" height="54" fill="#ffe2a0" opacity=".4" filter="url(#soft)"/>')
    paper, ink = ("#fff3d1", "#2b2233") if lamps else (c("#fbf5e6"), c("#2b2233"))
    add(f'<rect x="724" y="128" width="108" height="54" rx="3" fill="{paper}" stroke="{c("#5b6068")}" stroke-width="3"/>'
        f'<g fill="{ink}" text-anchor="middle"><text x="778" y="153" font-size="23" font-weight="800">{total:,}</text>'
        f'<text x="778" y="165" font-size="9" font-weight="600">contributions</text><text x="778" y="175" font-size="8.5">in the past year</text></g>')

    # --- a cat on the dhaba roof, keeping an eye on things
    add(f'<g fill="{c("#2a2430")}"><path class="tail" d="M421,258 q13,-2 10,-15" fill="none" stroke="{c("#2a2430")}" stroke-width="3.5" stroke-linecap="round"/>'
        f'<ellipse cx="413" cy="250" rx="8" ry="8.5"/><circle cx="406" cy="239" r="6"/><path d="M401,236 l0,-8 l5,4 l5,-4 l0,8 Z"/></g>')

    # --- pavement and road
    tarmac = c("#4d5058")
    if wet:
        tarmac = mix(tarmac, low, .22)
    add(f'<rect y="{GROUND}" width="{W}" height="14" fill="{c("#b9b2a4")}"/><rect y="353" width="{W}" height="4" fill="{c("#77736b")}"/>'
        f'<rect y="357" width="{W}" height="63" fill="{tarmac}"/>'
        f'<path d="M0,388 H{W}" stroke="{c("#f2ead0")}" stroke-width="3" stroke-dasharray="34 26" opacity=".75"/>')
    if words == "snow":
        add(f'<rect y="{GROUND}" width="{W}" height="13" fill="{c("#f5f9ff")}"/>')

    # --- trees: jacarandas bloom purple in April and May
    leaf = {3: "#7fa653", 4: "#8c6fc0", 5: "#8c6fc0", 10: "#a98f3f", 11: "#b5792f", 12: "#8f7a3c", 1: "#7a7443"}.get(now.month, "#4f8a4a")
    for x, s in ((868, 1.15), (192, .72)):
        add(f'<g transform="translate({x} {GROUND + 4}) scale({s})"><path d="M-4,0 L-2,-52 L2,-52 L5,0 Z" fill="{c("#5c4433")}"/>'
            f'<g class="sway"><circle cx="-18" cy="-62" r="20" fill="{c(mix(leaf, "#000000", .14))}"/><circle cx="18" cy="-64" r="21" fill="{c(mix(leaf, "#000000", .08))}"/>'
            f'<circle cy="-84" r="25" fill="{c(leaf)}"/><circle cx="-8" cy="-92" r="9" fill="{c(mix(leaf, "#ffffff", .18))}"/></g></g>')

    # --- traffic
    beam = '<path d="M{0},{1} l{2},-9 v24 Z" fill="#ffeeb0" opacity=".3"/>'
    if 6 <= hour < 23.5:
        add(f'<g class="rickshaw"><g transform="translate(0 343)">{beam.format(62, 22, 70) if lamps else ""}'
            f'<path d="M4,30 V10 Q5,0 18,0 H42 Q50,0 53,10 L62,20 V30 Z" fill="{c("#2f8f57")}"/><path d="M4,12 Q5,0 18,0 H42 Q50,0 53,11 Z" fill="{c("#f0c43a")}"/>'
            f'<path d="M14,20 V10 H30 V20 Z M34,20 V10 H48 L52,20 Z" fill="{glass}"/><circle cx="62" cy="22" r="2.5" fill="#fff3c2"/>'
            f'<g fill="#15161a"><circle cx="16" cy="31" r="6.5"/><circle cx="54" cy="31" r="6.5"/></g></g></g>')
    add(f'<g class="car"><g transform="translate(0 378)">{beam.format(2, 18, -80) if lamps else ""}'
        f'<path d="M2,26 V16 Q4,12 18,11 L30,1 H60 L74,12 Q86,13 86,18 V26 Z" fill="{c("#e8e6e1")}"/><path d="M23,11 L32,4 H44 V11 Z M48,11 V4 H59 L67,11 Z" fill="{glass}"/>'
        f'<circle cx="4" cy="18" r="2.5" fill="#fff3c2"/><rect x="83" y="15" width="3" height="5" fill="#e2352b"/>'
        f'<g fill="#15161a"><circle cx="20" cy="27" r="7"/><circle cx="68" cy="27" r="7"/></g></g></g>')

    # --- street lamps, the part that remembers my old C++ simulation
    for x in (330, 606, 838):
        if lamps:
            add(f'<path d="M{x + 17},244 L{x - 26},362 H{x + 62} Z" fill="url(#cone)"/><ellipse cx="{x + 18}" cy="361" rx="48" ry="7" fill="#ffd98a" opacity=".3"/>')
            if wet:
                add(f'<rect x="{x + 11}" y="362" width="14" height="50" fill="#ffd98a" opacity=".25" filter="url(#blur)"/>')
        add(f'<path d="M{x},350 V246 Q{x},236 {x + 10},236 H{x + 18}" fill="none" stroke="{c("#3b4048")}" stroke-width="3.5"/>'
            f'<rect x="{x + 10}" y="236" width="16" height="6" rx="2" fill="{"#fff1c4" if lamps else c("#3b4048")}"/>')
        if lamps:
            add(f'<circle cx="{x + 18}" cy="241" r="13" fill="#ffe3a0" opacity=".65" filter="url(#blur)"/>')

    # --- weather in front of everything
    if wet or words == "snow":
        n = {"drizzle": 45, "rain": 95, "thunderstorm": 140, "snow": 80}[words]
        drops = [(rnd.uniform(-20, W + 90), rnd.uniform(0, H)) for _ in range(n)]
        if words == "snow":
            tile = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{1.2 + i % 3 * .6:.1f}"/>' for i, (x, y) in enumerate(drops))
            tile = f'<g id="fall" fill="#fff" opacity=".85">{tile}</g>'
        else:
            size = 9 if words == "drizzle" else 16
            tile = "".join(f"M{x:.0f},{y:.0f} l{-size / 7:.1f},{size} " for x, y in drops)
            tile = f'<path id="fall" d="{tile}" stroke="{mix("#8fa6d8", "#f2f8ff", light)}" stroke-width="1.2" opacity=".55"/>'
        speed = {"drizzle": 1.1, "snow": 9}.get(words, .7)
        add(f'<g class="falling" style="animation-duration:{speed}s">{tile}<use href="#fall" x="60" y="-{H}"/></g>')
    if words == "foggy":
        for y, o, d in ((150, .5, 50), (235, .6, 38), (320, .45, 60)):
            add(f'<rect class="fog" style="animation-duration:{d}s" x="-120" y="{y}" width="{W + 240}" height="80" fill="{mix("#4a5268", "#eef1f2", light)}" opacity="{o}" filter="url(#soft)"/>')

    # --- road sign with the live readings
    clock = now.strftime("%I:%M %p").lstrip("0").lower()
    reading = words if weather["temp"] is None else f'{round(weather["temp"])}°C, {words}'
    board = mix(c("#0d6b45"), "#0d6b45", .75)
    add(f'<path d="M46,344 V300 M148,344 V300" stroke="{c("#9aa0a6")}" stroke-width="4"/>'
        f'<rect x="18" y="268" width="158" height="58" rx="5" fill="{board}" stroke="#f4f7f2" stroke-width="2"/>'
        f'<g fill="#ffffff" class="board"><text x="28" y="284" font-size="10" letter-spacing="2">ISLAMABAD</text>'
        f'<text x="28" y="304" font-size="19" font-weight="700">{clock}</text><text x="28" y="319" font-size="11.5">{reading}</text></g>')

    label = f"A street in Islamabad at {clock}, {reading}. The developer's window is {'lit' if pushed else 'dark'}. A billboard reads {total:,} contributions in the past year."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<title>{label}</title>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset=".36" stop-color="{mid}"/><stop offset=".62" stop-color="{low}"/></linearGradient>
<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe09a" stop-opacity=".5"/><stop offset="1" stop-color="#ffe09a" stop-opacity=".06"/></linearGradient>
<filter id="soft" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="16"/></filter>
<filter id="blur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<style>
text{{font-family:'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif}}
.sign{{font-size:14px;font-weight:700;letter-spacing:3px;text-anchor:middle}}
.twinkle{{animation:twinkle 5s ease-in-out infinite}} @keyframes twinkle{{50%{{opacity:.15}}}}
.drift{{animation:drift 80s ease-in-out infinite alternate}} @keyframes drift{{from{{transform:translateX(-70px)}}to{{transform:translateX(70px)}}}}
.fog{{animation:drift 50s ease-in-out infinite alternate}}
.sway{{animation:sway 6s ease-in-out infinite alternate}} @keyframes sway{{from{{transform:rotate(-1.5deg)}}to{{transform:rotate(1.5deg)}}}}
.steam{{opacity:0;animation:steam 3.3s ease-out infinite}} @keyframes steam{{0%{{opacity:0;transform:none}}25%{{opacity:.6}}100%{{opacity:0;transform:translate(5px,-24px)}}}}
.glow{{animation:glow 4s ease-in-out infinite}} @keyframes glow{{50%{{opacity:.75}}}}
.nod{{animation:nod 3s ease-in-out infinite}} @keyframes nod{{50%{{transform:translateY(1px)}}}}
.tail{{transform-origin:421px 258px;animation:tail 3.5s ease-in-out infinite alternate}} @keyframes tail{{from{{transform:rotate(-12deg)}}to{{transform:rotate(14deg)}}}}
.rickshaw{{transform:translateX(225px);animation:right 19s linear -5s infinite}} @keyframes right{{0%{{transform:translateX(-160px)}}70%,100%{{transform:translateX(980px)}}}}
.car{{transform:translateX(640px);animation:left 16s linear -3s infinite}} @keyframes left{{0%{{transform:translateX(980px)}}55%,100%{{transform:translateX(-180px)}}}}
.falling{{animation:fall 1s linear infinite}} @keyframes fall{{to{{transform:translate(-60px,{H}px)}}}}
.flash{{opacity:0;animation:flash 11s ease-out infinite}} @keyframes flash{{0%,90%,100%{{opacity:0}}93%{{opacity:.3}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#frame)">
{chr(10).join(out)}
</g>
</svg>
'''


def main():
    p = argparse.ArgumentParser(description="Draw the street as it is right now.")
    p.add_argument("--out", default="street.svg")
    p.add_argument("--time", help="pretend it is this moment in Islamabad, e.g. 2026-07-20T19:15")
    p.add_argument("--weather", choices=PRESETS, help="pretend the weather is this")
    p.add_argument("--pushed", choices=("yes", "no"), help="pretend I did or did not push code today")
    p.add_argument("--total", type=int, help="pretend I have this many contributions")
    args = p.parse_args()

    now = dt.datetime.fromisoformat(args.time).replace(tzinfo=PKT) if args.time else dt.datetime.now(PKT)
    if args.weather:
        code, cloud = PRESETS[args.weather]
        # good enough sunrise and sunset for a preview: long days in June, short ones in December
        swing = 65 * math.cos(2 * math.pi * (now.timetuple().tm_yday - 172) / 365)
        weather = {"code": code, "cloud": cloud, "temp": None, "sunrise": 365 - swing, "sunset": 1085 + swing}
    else:
        weather = fetch_weather()
    pushed, total = args.pushed == "yes", args.total
    if args.pushed is None or total is None:
        live_pushed, live_total = fetch_github(os.environ["GH_USER"], os.environ["GH_TOKEN"], now)
        pushed = live_pushed if args.pushed is None else pushed
        total = live_total if total is None else total

    svg = build_svg(now, weather, pushed, total)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(svg)
    signs.draw_all(os.path.dirname(os.path.abspath(args.out)), lamps_on(now, weather))
    print(f"{args.out}: {now:%H:%M}, {describe(weather['code'])}, window {'lit' if pushed else 'dark'}")


if __name__ == "__main__":
    main()
