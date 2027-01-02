"""
Draws my room as pixel art, as an animated SVG. The window looks out over Islamabad,
with the city's real sky, weather and moon. The lamp comes on when it gets dark, and
the screen scrolls my recent public commits. Run it through draw.py.
"""
import datetime as dt
import math
import random
from html import escape

from street import describe, minutes, mix, sky_at

W, H, SCALE = 225, 105, 4       # the room is 225 x 105 big pixels
FLOOR = 84
WX, WY, WW, WH = 12, 12, 66, 44  # the glass of the window
LINE, COLUMNS = 4.4, 31          # the text on the screen

BIG = {  # 5 x 7 pixel letters
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01111 10000 10000 10011 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111",
    "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "10010 10010 10010 11111 00010 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "01110 10000 11110 10001 10001 10001 01110",
    "7": "11111 00001 00010 00100 00100 00100 00100",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00001 01110",
    ">": "10000 01000 00100 00010 00100 01000 10000",
    "*": "00100 00100 11111 01110 01010 10001 00000",
}
CAT = """
...ooo......ooo...
...opoo....oopo...
...ooohhhhhhooo...
....hhHHHHhhhh....
...hhHHHHhhhhhh...
...hvvvvvvvvvvh...
..hhvLLvvvvvvvhh..
..hhvLvvvvvvvvhh..
..hhoooOooOooohh..
..hhoooooooooohh..
..hhokwooookwohh..
..hhokkooookkohh..
..hhoowwnnwwoohh..
..hhowwwkkwwwohh..
...hoowwwwwwooh...
....ssssssssss....
....ooowwwwooo....
...oooowwwwoooo...
..ooOoowwwwooOoo..
..ooooowwwwooooo..
..oOooowwwwoooOo..
...oowwwoowwwoo...
"""

WIZARD = """
.....................
..........h..........
..........hh.........
.........hhh.....l...
.........hhh....lLl..
........hhhhh....l...
........hhhhh....s...
.......hhhhhhh...s...
.......HHHHHHH...s...
....hhhhhhhhhhhhhs...
.....HHHHHHHHHHH.s...
.......fffffff...s...
.......fkfffkf...s...
.......bfffffb...s...
.......bbbnbbb...s...
......bbbbbbbbb..s...
......bbbbbbbbb..s...
.....rbbbbbbbbbr.s...
....rrbbbbbbbbbrrs...
....rrrbbbbbbbrrrs...
...rrrrbbbbbbbrrfff..
...rrrrrbbbbbrrrfff..
...rrrrrbbbbbrrrrs...
...rrrrrrbbbrrrrrs...
...rrrrrrbbbrrrr.s...
...rrrrrrrbrrrrr.s...
...rrrrrrrrrrrrr.s...
...RRRRRRRRRRRRR.s...
...rrrrrrrrrrrrr.s...
..rrrrrrrrrrrrrr.s...
..rrrrrrrrrrrrrrrs...
..rrrrrrrrrrrrrrrs...
..rrrrrrrrrrrrrrrs...
"""
JET = """
.........k.........
.........k.........
........kkk........
........kgk........
........kgk........
.......kkkkk.......
.......kkkkk.......
......kkkkkkk......
.....kkkkkkkkk.....
...kkkkkkkkkkkkk...
.kkkkkkkkkkkkkkkkk.
kkkk..kkkkkkk..kkkk
......kkk.kkk......
.....kkkk.kkkk.....
....kkkkk.kkkkk....
....kk.oo.oo.kk....
.......yy.yy.......
........y.y........
"""
TOP_GUN = """
ttt.ttt.ttt...ttt.t.t.tt.
.t..t.t.t.t...t...t.t.t.t
.t..t.t.ttt...t.t.t.t.t.t
.t..t.t.t.....t.t.t.t.t.t
.t..ttt.t.....ttt.ttt.t.t
"""
FOOTBALL = """
.....wwwww.....
...wwwkkkwww...
..wwwwkkkwwwg..
.kwwwwwkwwwwwk.
.kkwwwwgwwwwkk.
kkwwwwkkkwwwwkk
kwggwkkkkkwggwk
wwwwwkkkkkwwwgg
wwwwwkkkkkwwwgg
wwwwwgkkkgwwwgg
.wwkkwwwwwkkwg.
.wkkkwwwwwkkkg.
..kkkwwwwwkkk..
...kwwwwwggk...
.....ggggg.....
"""


def build_svg(now, weather, commits):
    """commits: a list of (repo, message), newest first."""
    m, code, cloud = minutes(now), weather["code"], weather["cloud"]
    sunrise, sunset = weather["sunrise"], weather["sunset"]
    words = describe(code)
    wet = words in ("drizzle", "rain", "thunderstorm")
    gloom = {"overcast": .45, "foggy": .9, "drizzle": .6, "rain": .75,
             "thunderstorm": .9, "snow": .5}.get(words, cloud / 100 * .25)
    top, mid, low, light = sky_at(m, sunrise, sunset)
    grey = mix("#10131f", "#9aa6b2", light)
    top, mid, low = (mix(x, grey, gloom * .85) for x in (top, mid, low))
    light *= 1 - gloom * .35
    lamp = light < .6
    rnd = random.Random(7)  # fixed, so clouds and stars stay put between redraws
    out = []

    def c(colour):
        """A colour inside the room: dimmer at night, never black, because the lamp is on."""
        return mix(mix("#1a1438", colour, .76), colour, light)

    def view(colour):
        """A colour outside the window."""
        return mix(mix("#0b1022", colour, .25), colour, light)

    def px(x, y, w, h, colour, extra=""):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"{extra}/>')

    def rows(x, y, lines, palette):
        """Draw a sprite, one rectangle per run of the same colour."""
        for j, line in enumerate(lines):
            i = 0
            while i < len(line):
                k = i
                while k < len(line) and line[k] == line[i]:
                    k += 1
                if line[i] in palette:
                    px(x + i, y + j, k - i, 1, palette[line[i]])
                i = k

    def text(x, y, words, colour):
        for ch in words:
            if ch in BIG:
                rows(x, y, BIG[ch].split(), {"1": colour})
            x += 6 if ch in BIG else 5

    def disc(cx, cy, r, colour, extra=""):
        for dy in range(-r, r + 1):
            half = int(math.sqrt((r + .4) ** 2 - dy * dy))
            px(cx - half, cy + dy, half * 2 + 1, 1, colour, extra)

    # ---------- the wall and floor ----------
    px(0, 0, W, FLOOR, c("#34506b"))
    for x in range(0, W, 12):
        px(x, 0, 1, FLOOR, c("#304a64"))
    px(0, FLOOR - 3, W, 3, c("#e6d9bf"))
    px(0, FLOOR, W, H - FLOOR, c("#8a5a3a"))
    for j, y in enumerate(range(FLOOR, H, 5)):
        px(0, y, W, 1, c("#70462c"))
        for x in range(14 + j * 17 % 40, W, 44):
            px(x, y, 1, 5, c("#70462c"))

    # ---------- the view over Islamabad ----------
    out.append('<g clip-path="url(#glass)">')
    for j in range(0, WH, 2):
        t = j / 30
        px(WX, WY + j, WW, 2, mix(top, mid, t * 2) if t < .5 else mix(mid, low, t * 2 - 1))
    if light < .25 and not wet and words not in ("foggy", "snow"):
        for i in range(26):
            a = (1 - light * 4) * (1 - cloud / 100 * .9) * rnd.uniform(.45, 1)
            twinkle = f' class="twinkle" style="animation-delay:-{rnd.uniform(0, 5):.1f}s"' if i % 3 == 0 else ""
            px(WX + rnd.randrange(WW), WY + rnd.randrange(26), 1, 1, "#ffffff", f' opacity="{a:.2f}"{twinkle}')
    show = 1 - gloom * .95
    if sunrise - 10 <= m <= sunset + 10:
        t = max(0, min(1, (m - sunrise) / (sunset - sunrise)))
        high = math.sin(math.pi * t)
        x, y, colour = round(WX + 6 + 54 * t), round(WY + 30 - 23 * high), mix("#ff9a4d", "#ffe88a", high)
        disc(x, y, 6, colour, f' opacity="{show * .3:.2f}"')
        disc(x, y, 4, colour, f' opacity="{show:.2f}"')
    else:
        t = ((m - sunset) % 1440) / (1440 - sunset + sunrise)
        cx, cy, r = round(WX + 6 + 54 * t), round(WY + 28 - 20 * math.sin(math.pi * t)), 4
        new_moon = dt.datetime(2000, 1, 6, 18, 14, tzinfo=dt.timezone.utc)
        phase = ((now - new_moon).total_seconds() / 86400 / 29.530588853) % 1
        edge = math.cos(2 * math.pi * phase)
        for dy in range(-r, r + 1):
            half = math.sqrt((r + .4) ** 2 - dy * dy)
            for dx in range(-int(half), int(half) + 1):
                lit = dx >= edge * half if phase < .5 else dx <= -edge * half
                px(cx + dx, cy + dy, 1, 1, "#f6f0d8" if lit else mix(top, "#8fa0cf", .2), f' opacity="{show:.2f}"')
    puff = mix(mix("#26305a", "#ffffff", light), grey, gloom * .7)
    for i in range(round(cloud / 100 * 6)):
        x, y = WX + rnd.randrange(-4, WW - 8), WY + rnd.randrange(3, 17)
        out.append(f'<g class="drift" opacity=".85" style="animation-duration:{rnd.randrange(60, 110)}s;animation-delay:-{rnd.randrange(60)}s">')
        px(x + 3, y, 7, 1, puff); px(x + 1, y + 1, 13, 1, puff); px(x, y + 2, 17, 2, puff)
        out.append("</g>")
    if words == "thunderstorm":
        px(WX, WY, WW, WH, "#dbe4ff", ' class="flash"')
    for base, amp, colour, haze, seed in ((27, 5, "#6a8d94", .5, 1), (33, 4, "#4f8064", .25, 4)):
        for i in range(0, WW, 2):
            y = round(base - amp * (math.sin(i / 11 + seed) + .5 * math.sin(i / 4.5 + seed * 2)))
            px(WX + i, WY + y, 2, WH - y, mix(view(colour), low, haze))
    px(WX, WY + 39, WW, WH - 39, view("#3f6e4c"))
    # Faisal Mosque
    marble, shade = view("#f6f3ea"), view("#c9cacb")
    if lamp:
        marble, shade = mix(marble, "#ffe7ae", .75), mix(shade, "#d6ad68", .7)
    mx, my = WX + 33, WY + 40
    for dx, h in ((-15, 23), (15, 23), (-10, 19), (10, 19)):
        px(mx + dx, my - h, 1, h, marble)
        px(mx + dx, my - h + 7, 1, 1, shade)
    for j in range(13):
        half = round((j + 1) * 9 / 13)
        px(mx - half, my - 13 + j, half, 1, marble)
        px(mx, my - 13 + j, half + 1, 1, shade)
    px(mx, my - 15, 1, 2, "#e0b94f")
    px(mx - 17, my, 35, 1, shade)
    if lamp:  # city lights
        for _ in range(16):
            px(WX + rnd.randrange(WW), WY + 41 + rnd.randrange(3), 1, 1, rnd.choice(("#ffd27a", "#ffb35c", "#fff0c0")))
    if words == "foggy":
        px(WX, WY, WW, WH, mix("#4a5268", "#eef1f2", light), ' opacity=".6"')
    if wet or words == "snow":
        drops = [(WX + rnd.randrange(WW), WY + rnd.randrange(WH)) for _ in range(34)]
        tall, secs = (1, 7) if words == "snow" else (3, 1.1 if words == "drizzle" else .7)
        out.append(f'<g class="fall" style="animation-duration:{secs}s" opacity=".7">')
        for x, y in drops:
            px(x, y, 1, tall, mix("#9db4e6", "#ffffff", light))
            px(x, y - WH, 1, tall, mix("#9db4e6", "#ffffff", light))
        out.append("</g>")
    out.append("</g>")

    # window frame, sill and plant
    frame, dark = c("#f0e6d2"), c("#cdbfa5")
    px(WX - 3, WY - 3, WW + 6, 3, frame); px(WX - 3, WY, 3, WH, frame); px(WX + WW, WY, 3, WH, frame)
    px(WX + 21, WY, 1, WH, frame); px(WX + 44, WY, 1, WH, frame)
    px(WX - 5, WY + WH, WW + 10, 3, frame); px(WX - 5, WY + WH + 3, WW + 10, 1, dark)
    leaf, leaf2 = c("#4fa35f"), c("#3a8450")
    px(17, 51, 7, 5, c("#c8683f")); px(16, 50, 9, 2, c("#db7b4e"))
    for x, y, h in ((18, 44, 6), (20, 41, 9), (22, 45, 5)):
        px(x, y, 1, h, leaf2)
    for x, y in ((16, 44), (19, 41), (21, 43), (22, 45), (18, 46)):
        px(x, y, 3, 2, leaf)

    # ---------- on the wall ----------
    name = "TALHA SHABBIR"
    text(105, 9, name, c("#1f3145"))
    text(104, 8, name, mix(c("#ffe9bd"), "#ffe9bd", .6))
    # Gandalf, with a light at the top of his staff
    px(84, 18, 23, 35, c("#8a6a3a"))
    for y in range(33):
        for x in range(21):
            far = math.hypot(x - 17, y - 4)
            px(85 + x, 19 + y, 1, 1, c("#7fb0d8" if far < 4 else "#3f6596" if far < 7 else "#27406a" if far < 11 else "#1d2a4a"))
    rows(85, 19, WIZARD.strip("\n").split("\n"), {
        "h": c("#8b919c"), "H": c("#5f6570"), "f": c("#f0c39a"), "k": "#22242c", "n": c("#d79a78"), "b": c("#f1f1ec"),
        "r": c("#767c88"), "R": c("#54443a"), "s": c("#9a6b3f"), "l": "#ffffff", "L": "#ffffff"})
    out.append('<g class="glow">')
    disc(102, 23, 3, "#dff1ff", ' opacity=".4"')
    out.append("</g>")
    # a Top Gun poster, drawn my own way: a jet climbing out of the sunset
    px(189, 7, 29, 39, c("#14141c"))
    for i, colour in enumerate(("#2b1b4d", "#43245f", "#6b2f6e", "#97406f", "#c45568", "#e6705a", "#f5924f")):
        px(190, 8 + i * 4, 27, 4, c(colour))
    disc(203, 24, 9, c("#ffd76a"))
    px(190, 34, 27, 11, c("#1c1433"))
    for x in range(27):
        if x * 7 % 5 < 2:
            px(190 + x, 34, 1, 1, c("#ffb84d"))
    rows(194, 14, JET.strip("\n").split("\n"), {"k": c("#171a2b"), "g": c("#7fb6e6"), "o": c("#ff7a2a"), "y": c("#fff0a8")})
    rows(191, 37, TOP_GUN.strip("\n").split("\n"), {"t": c("#fff3d1")})

    # ---------- the desk ----------
    wood, edge_ = c("#b5793f"), c("#8b5828")
    px(100, 66, 84, 3, wood); px(100, 69, 84, 1, edge_)
    px(103, 70, 3, 22, edge_); px(158, 70, 23, 20, wood); px(158, 90, 3, 2, edge_); px(178, 90, 3, 2, edge_)
    for y in (71, 78, 85):
        px(159, y, 21, 1, edge_); px(168, y + 3, 4, 1, c("#f0d9a8"))
    px(110, 22, 62, 37, c("#23262f")); px(112, 24, 58, 32, "#0d1a1c")
    px(138, 59, 6, 5, c("#2f333e")); px(131, 64, 20, 2, c("#2f333e"))
    px(168, 57, 1, 1, "#63e08f")
    out.append('<g clip-path="url(#screen)">')
    roll = len(commits) * LINE
    out.append(f'<g class="mono"><g class="scroll" style="--roll:-{roll}px;animation-duration:{len(commits) * 2.2:.0f}s">')
    for i, (repo, message) in enumerate(commits * 2 if len(commits) > 5 else commits):
        repo = {"lord-of-the-rings-timeline": "third-age"}.get(repo, repo)
        if len(repo) > 13:
            repo = repo[:12].rstrip("-") + "…"
        space = COLUMNS - len(repo) - 2
        if len(message) > space:
            message = message[:space - 1].rstrip() + "…"
        out.append(f'<text x="114" y="{33.4 + i * LINE:.1f}"><tspan fill="#63d2ff">{escape(repo)}:</tspan> {escape(message)}</text>')
    out.append("</g>")
    px(112, 24, 58, 6, "#0d1a1c")
    out.append('<text x="114" y="28.4" fill="#8fa9a6">$ git log --oneline<tspan class="cursor" fill="#78f0a4"> ▌</tspan></text></g></g>')
    px(122, 65, 7, 1, c("#d8dbe0")); px(153, 64, 4, 2, c("#d8dbe0"))
    # chai
    px(104, 61, 6, 5, c("#f4efe4")); px(110, 62, 1, 3, c("#f4efe4")); px(105, 61, 4, 1, c("#b06a35"))
    for i, (x, y) in enumerate(((105, 58), (107, 57), (106, 55))):
        px(x, y, 1, 2, "#ffffff", f' class="steam" style="animation-delay:-{i * 1.1:.1f}s"')
    # lamp
    px(176, 64, 7, 2, c("#3b3f4b")); px(179, 50, 1, 14, c("#3b3f4b"))
    shade_ = "#ffc65c" if lamp else c("#e0a33e")
    px(177, 45, 5, 1, shade_); px(176, 46, 7, 2, shade_); px(175, 48, 9, 3, shade_)

    # ---------- sports corner ----------
    rows(209, 78, FOOTBALL.strip("\n").split("\n"), {"w": c("#f6f6f2"), "k": c("#20222b"), "g": c("#bfc3c9")})
    for i in range(14):  # a bat leaning on the wall
        px(199, 50 + i, 3, 1, c("#244b86") if i % 4 == 3 else c("#3a72c4"))
    px(198, 64, 5, 1, c("#e8c98f"))
    px(197, 65, 7, 26, c("#e8c98f")); px(203, 65, 1, 26, c("#c49f62")); px(200, 65, 1, 18, c("#f4dcaa"))
    px(198, 91, 5, 1, c("#c49f62")); px(198, 70, 5, 6, c("#3f9a63")); px(199, 72, 3, 1, c("#f4efe4"))
    disc(206, 92, 2, c("#c5352f")); px(206, 90, 1, 5, c("#f3d9c9"))

    # ---------- the co-pilot ----------
    rug, rug2 = c("#a63d40"), c("#e3b672")
    for j, half in enumerate((20, 25, 27, 28, 28, 27, 25, 20)):
        px(58 - half, 91 + j, half * 2, 1, rug2 if j in (1, 6) else rug)
        px(58 - half, 91 + j, 2, 1, rug2); px(56 + half, 91 + j, 2, 1, rug2)
    fur, stripe = c("#ec9440"), c("#c46f26")
    out.append('<g class="tail">')
    px(66, 91, 7, 2, fur); px(72, 88, 2, 4, fur); px(73, 85, 2, 4, stripe)
    out.append("</g>")
    rows(49, 72, CAT.strip("\n").split("\n"), {
        "p": c("#f2a7a0"), "o": fur, "O": stripe, "w": c("#fff1d8"), "k": "#1b1620", "n": c("#e5808a"), "h": c("#5d6650"),
        "H": c("#7d886b"), "v": c("#2b3646"), "L": c("#a9c9e6"), "s": c("#3d4336")})
    px(54, 82, 2, 2, fur, ' class="blink"'); px(60, 82, 2, 2, fur, ' class="blink"')

    # lamplight, in chunky pixel steps
    if lamp:
        for r, a in ((34, .06), (25, .07), (16, .09), (9, .12)):
            disc(179, 51, r, "#ffc86a", f' opacity="{a}"')
    label = f"A pixel art room in Islamabad. The weather outside: {words}. A cat in a pilot's helmet sits by a desk, and the screen scrolls my recent commits."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W * SCALE}" height="{H * SCALE}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" shape-rendering="crispEdges">
<title>{label}</title>
<defs><clipPath id="glass"><rect x="{WX}" y="{WY}" width="{WW}" height="{WH}"/></clipPath>
<clipPath id="screen"><rect x="112" y="24" width="58" height="32"/></clipPath>
<clipPath id="card"><rect width="{W}" height="{H}" rx="3"/></clipPath></defs>
<style>
.twinkle{{animation:twinkle 5s steps(4) infinite}} @keyframes twinkle{{50%{{opacity:.1}}}}
.drift{{animation:drift 80s linear infinite alternate}} @keyframes drift{{from{{transform:translateX(-10px)}}to{{transform:translateX(10px)}}}}
.fall{{animation:fall 1s linear infinite}} @keyframes fall{{to{{transform:translateY({WH}px)}}}}
.flash{{opacity:0;animation:flash 11s infinite}} @keyframes flash{{0%,92%,100%{{opacity:0}}94%{{opacity:.6}}}}
.steam{{opacity:0;animation:steam 3.3s steps(6) infinite}} @keyframes steam{{0%{{opacity:0;transform:none}}30%{{opacity:.7}}100%{{opacity:0;transform:translateY(-6px)}}}}
.glow{{animation:glow 3s ease-in-out infinite}} @keyframes glow{{50%{{opacity:.45}}}}
.tail{{animation:tail 2.4s step-end infinite}} @keyframes tail{{50%{{transform:translate(1px,0)}}}}
.blink{{opacity:0;animation:blink 4.6s step-end infinite}} @keyframes blink{{0%,100%{{opacity:0}}94%{{opacity:1}}98%{{opacity:0}}}}
.mono{{font:2.9px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace;fill:#78f0a4}}
.cursor{{animation:cursor 1.1s step-end infinite}} @keyframes cursor{{50%{{opacity:0}}}}
.scroll{{animation:scroll 30s linear infinite}} @keyframes scroll{{to{{transform:translateY(var(--roll))}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#card)">
{chr(10).join(out)}
</g>
</svg>
'''
