"""
Draws everything below the street: my name in neon, a shopfront for each project,
the chai dhaba's menu (my stack), and the contact signs. street.py calls draw_all().

Every sign has a day and a night version, so they change along with the street.
To edit the words, change the lists at the bottom of this file.
"""
import os

FONT = "'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"
INK, CREAM, AMBER = "#191722", "#fff6e0", "#ffc95c"


def dim(colour, night):
    """Walls and frames go dark blue at night."""
    if not night:
        return colour
    r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    return f"#{int(r * .33 + 8):02x}{int(g * .33 + 10):02x}{int(b * .36 + 24):02x}"


def svg(w, h, label, body, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
<title>{label}</title>
<defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>
<clipPath id="c"><rect width="{w}" height="{h}" rx="10"/></clipPath></defs>
<style>text{{font-family:{FONT}}}{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<g clip-path="url(#c)">{body}</g></svg>
'''


def bricks(w, h, colour, line):
    rows = "".join(f"M0,{y} H{w} " + "".join(f"M{x},{y} v14 " for x in range(0 if y % 28 else 18, w, 36)) for y in range(0, h, 14))
    return f'<rect width="{w}" height="{h}" fill="{colour}"/><path d="{rows}" stroke="{line}" stroke-opacity=".35" fill="none"/>'


def neon(night):
    tube = 'text-anchor="middle" x="430" y="82" font-size="66" font-weight="600" textLength="470" lengthAdjust="spacingAndGlyphs" fill="none"'
    sub = 'text-anchor="middle" x="430" y="128" font-size="23" font-weight="600" letter-spacing="1"'
    words = "web + mobile apps, made in Islamabad"
    body = (bricks(860, 160, "#241c2b" if night else "#3a2c36", "#000000")
            + f'<g class="buzz"><text {tube} stroke="#ff4f8b" stroke-width="9" opacity=".75" filter="url(#glow)">Talha Shabbir</text>'
              f'<text {tube} stroke="#ff7dab" stroke-width="3.5">Talha Shabbir</text><text {tube} stroke="#fff0f6" stroke-width="1.2">Talha Shabbir</text></g>'
              f'<text {sub} fill="#39d5ff" opacity=".8" filter="url(#glow)">{words}</text><text {sub} fill="#c9f5ff">{words}</text>')
    return svg(860, 160, "Talha Shabbir: web and mobile apps, made in Islamabad", body,
               ".buzz{animation:buzz 9s linear infinite}@keyframes buzz{0%,62%,66%,100%{opacity:1}64%{opacity:.55}}")


def road_sign(text, note):
    body = (f'<rect x="2" y="2" width="416" height="60" rx="8" fill="#0d6b45" stroke="#f4f7f2" stroke-width="3"/>'
            f'<text x="20" y="30" font-size="20" font-weight="800" fill="#fff">{text}</text>'
            f'<text x="20" y="50" font-size="14" fill="#d5f0e2">{note}</text>'
            f'<path class="go" d="M386,16 V44 M374,33 L386,46 L398,33" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(420, 64, f"{text}. {note}", body,
               ".go{animation:go 1.8s ease-in-out infinite}@keyframes go{50%{transform:translateY(5px)}}")


# what you see in each shop window (a 144 x 104 space)
WINDOWS = {
    "cricket": ('<path d="M112,96 V54 M120,96 V54 M128,96 V54 M109,53 h22" stroke="#b98445" stroke-width="4"/>'
                '<g class="bat"><rect x="46" y="44" width="14" height="46" rx="4" fill="#c98f4e"/><rect x="50.5" y="24" width="5" height="22" fill="#33363d"/></g>'
                '<circle class="ball" cx="64" cy="72" r="6" fill="#c4202e"/>',
                ".bat{transform-origin:53px 26px;animation:bat 3s ease-in-out infinite}@keyframes bat{0%,100%{transform:rotate(38deg)}35%{transform:rotate(-30deg)}60%{transform:rotate(-30deg)}}"
                ".ball{animation:ball 3s ease-in infinite}@keyframes ball{0%{transform:translate(80px,-50px);opacity:0}8%{opacity:1}26%{transform:none}60%{transform:translate(70px,-100px)}61%,100%{transform:translate(70px,-100px);opacity:0}}"),
    "monitor": ('<rect x="12" y="14" width="120" height="66" rx="5" fill="#10202b"/><path d="M60,80 h24 l4,14 H56 Z" fill="#39434f"/>'
                '<path class="beat" pathLength="100" d="M18,50 H44 L51,34 L60,68 L68,42 L74,50 H92 L98,40 L104,56 L109,50 H126" fill="none" stroke="#3df29b" stroke-width="3" stroke-linejoin="round"/>'
                '<g fill="#3df29b"><circle class="led" cx="22" cy="24" r="3"/><circle cx="32" cy="24" r="3"/><circle cx="42" cy="24" r="3" fill="#ffb02e"/></g>',
                ".beat{stroke-dasharray:100;animation:beat 3s linear infinite}@keyframes beat{from{stroke-dashoffset:100}70%,to{stroke-dashoffset:0}}"
                ".led{animation:led 1.5s steps(2,jump-none) infinite}@keyframes led{to{opacity:.2}}"),
    "ring": ('<path d="M0,104 L34,56 L52,78 L84,34 L118,80 L130,66 L144,84 V104 Z" fill="#4a3a52"/><path d="M76,45 L84,34 L92,45 L84,50 Z" fill="#ff7a2e"/>'
             '<g class="ring"><ellipse cx="72" cy="50" rx="25" ry="25" fill="none" stroke="#ffb52e" stroke-width="12" opacity=".6" filter="url(#glow)"/>'
             '<ellipse cx="72" cy="50" rx="25" ry="25" fill="none" stroke="#b97a10" stroke-width="9"/><ellipse cx="72" cy="50" rx="25" ry="25" fill="none" stroke="#ffd766" stroke-width="5"/></g>',
             ".ring{transform-origin:72px 50px;animation:ring 6s ease-in-out infinite}@keyframes ring{50%{transform:scaleX(.25)}}"),
    "film": ('<path class="beam" d="M50,50 L144,8 V96 Z" fill="#fff3b8" opacity=".75"/><rect x="18" y="44" width="36" height="26" rx="4" fill="#31343f"/>'
             '<path d="M36,70 L22,100 M36,70 L50,100" stroke="#31343f" stroke-width="4"/>'
             + "".join(f'<g class="reel" style="transform-origin:{x}px 32px"><circle cx="{x}" cy="32" r="13" fill="#31343f"/><g fill="#f4e7c3"><circle cx="{x}" cy="25" r="3"/><circle cx="{x - 6}" cy="36" r="3"/><circle cx="{x + 6}" cy="36" r="3"/></g></g>' for x in (24, 50))
             + '<path d="M106,38 L126,51 L106,64 Z" fill="#c9382e"/>',
             ".reel{animation:reel 4s linear infinite}@keyframes reel{to{transform:rotate(360deg)}}.beam{animation:beam 2.6s ease-in-out infinite}@keyframes beam{50%{opacity:.5}}"),
}


def shopfront(name, kind, wall, sign, lines, tools, night):
    art, css = WINDOWS[kind]
    glass = "#ffe3a6" if night else "#d3e9ee"
    stripe = "".join(f'<path d="M{12 + k * 33},58 h33 v13 a16.5,9 0 0 1 -33,0 Z" fill="{sign if k % 2 == 0 else CREAM}"/>' for k in range(12))
    halo = f'<rect x="12" y="12" width="396" height="46" fill="{sign}" opacity=".9" filter="url(#glow)"/><rect x="16" y="90" width="152" height="112" fill="#ffd58a" opacity=".6" filter="url(#glow)"/>' if night else ""
    text = "".join(f'<text x="194" y="{114 + i * 20}" font-size="15" fill="#f5f1e6">{line}</text>' for i, line in enumerate(lines))
    body = (bricks(420, 222, dim(wall, night), "#000000") + halo
            + f'<rect x="12" y="10" width="396" height="48" rx="4" fill="{sign}"/><text x="210" y="43" text-anchor="middle" font-size="25" font-weight="800" letter-spacing="4" fill="#fff">{name}</text>'
            + stripe
            + f'<rect x="18" y="92" width="152" height="112" rx="3" fill="{dim("#f3ead8", night)}"/><svg x="22" y="96" width="144" height="104"><rect width="144" height="104" fill="{glass}"/>{art}</svg>'
            + f'<rect x="182" y="92" width="226" height="112" rx="4" fill="#20302b" stroke="#8a6238" stroke-width="4"/>{text}'
              f'<text x="194" y="192" font-size="13" font-weight="700" fill="{AMBER}">{tools}</text>'
            + f'<rect y="210" width="420" height="12" fill="{dim("#b9b2a4", night)}"/>')
    return svg(420, 222, f"{name.title()}: {' '.join(lines)} {tools}", body, css)


def menu(sections, night, steam):
    """One half of the dhaba's menu board."""
    rows, y = "", 40
    for title, lines in sections:
        rows += f'<text x="30" y="{y}" font-size="19" font-weight="800" letter-spacing="1" fill="{AMBER}">{title}</text>'
        for line in lines:
            y += 24
            rows += f'<text x="30" y="{y}" font-size="17" fill="#f5f1e6">{line}</text>'
        y += 38
    if steam:
        rows += ('<g transform="translate(340 142)"><path d="M0,0 h40 l-5,32 h-30 Z" fill="#c9733a"/><path d="M0,0 h40 l-1,6 h-38 Z" fill="#f0d9b5"/>'
                 + "".join(f'<path class="steam" style="animation-delay:-{k * 1.1:.1f}s" d="M{10 + k * 10},-6 q-6,-8 0,-15 t0,-15" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>' for k in range(3)) + "</g>")
    body = f'<rect width="420" height="196" fill="{dim("#9a6a3c", night)}"/><rect x="10" y="10" width="400" height="176" rx="3" fill="#20302b"/>{rows}'
    label = ". ".join(f"{t}: {' '.join(ls)}" for t, ls in sections)
    return svg(420, 196, label, body,
               ".steam{opacity:0;animation:steam 3.3s ease-out infinite}@keyframes steam{0%{opacity:0;transform:translateY(6px)}40%{opacity:.6}100%{opacity:0;transform:translateY(-10px)}}")


def nameplate(night):
    body = (bricks(420, 96, dim("#a65c48", night), "#000000")
            + '<rect x="14" y="14" width="392" height="68" rx="8" fill="#0a66c2" stroke="#dbeafe" stroke-width="3"/>'
              '<rect x="30" y="28" width="40" height="40" rx="6" fill="#fff"/><text x="50" y="58" text-anchor="middle" font-size="27" font-weight="800" fill="#0a66c2">in</text>'
              '<text x="88" y="45" font-size="21" font-weight="800" fill="#fff">Ring the bell</text><text x="88" y="67" font-size="15" fill="#dbeafe">LinkedIn: talhashabbircs</text>'
              '<circle class="ping" cx="372" cy="48" r="11" fill="none" stroke="#fff" stroke-width="3"/><circle cx="372" cy="48" r="11" fill="#ffd766"/><circle cx="372" cy="48" r="5" fill="#b97a10"/>')
    return svg(420, 96, "Find me on LinkedIn: talhashabbircs", body,
               ".ping{transform-origin:372px 48px;animation:ping 2.2s ease-out infinite}@keyframes ping{to{transform:scale(2);opacity:0}}")


def letterbox(night):
    body = (bricks(420, 96, dim("#7f97a3", night), "#000000")
            + '<rect x="14" y="14" width="392" height="68" rx="8" fill="#c9382e" stroke="#ffe5d9" stroke-width="3"/>'
              '<g class="post"><rect x="32" y="30" width="38" height="28" rx="2" fill="#fff6e0"/><path d="M32,31 L51,47 L70,31" fill="none" stroke="#c9382e" stroke-width="2.5"/></g>'
              '<rect x="24" y="58" width="54" height="22" fill="#c9382e"/><rect x="24" y="56" width="54" height="6" rx="3" fill="#5f1410"/>'
              '<text x="96" y="45" font-size="21" font-weight="800" fill="#fff">Post me a letter</text><text x="96" y="67" font-size="15" fill="#ffe5d9">talhashabirrr@gmail.com</text>')
    return svg(420, 96, "Email me: talhashabirrr@gmail.com", body,
               ".post{animation:post 4s ease-in-out infinite}@keyframes post{0%,15%{transform:translateY(-4px)}55%,80%{transform:translateY(27px)}81%,90%{transform:translateY(27px);opacity:0}91%{transform:translateY(-4px);opacity:0}100%{transform:translateY(-4px);opacity:1}}")


def draw_all(folder, night):
    signs = {
        "name": neon(night),
        "sign-projects": road_sign("SHOPS ON MY STREET", "Things I've built. Step inside."),
        "sign-stack": road_sign("ON THE MENU", "What I cook with at the dhaba."),
        "sign-contact": road_sign("COME SAY SALAAM", "The kettle is usually on."),
        "pitchup": shopfront("PITCHUP", "cricket", "#7f97a3", "#1f7a4d",
                             ["Local cricket teams find", "rivals, book matches and", "score every ball."], "React Native · NestJS", night),
        "infra-monitor": shopfront("INFRA MONITOR", "monitor", "#8a8f9c", "#3c4fa3",
                                   ["Watches sites and servers,", "then finds which network", "layer broke."], "TypeScript · PostgreSQL", night),
        "third-age": shopfront("THE THIRD AGE", "ring", "#a08a6a", "#7a4a1c",
                               ["The War of the Ring as a", "timeline: 27 moments from", "the films."], "HTML · CSS · JavaScript", night),
        "filmfinder": shopfront("FILMFINDER", "film", "#a65c48", "#b3261e",
                                ["Search films, see what's", "trending and keep a list", "of favourites."], "React · TMDB API", night),
        "menu-1": menu([("LANGUAGES", ["TypeScript, JavaScript, Python,", "C++, C#, SQL"]),
                        ("WEB + MOBILE", ["React, React Native, Expo,", "Tailwind CSS, Vite"])], night, False),
        "menu-2": menu([("BACKEND", ["Node.js, NestJS, Express,", "ASP.NET Core"]),
                        ("DATA", ["PostgreSQL, Prisma"])], night, True),
        "linkedin": nameplate(night),
        "email": letterbox(night),
    }
    for name, content in signs.items():
        with open(os.path.join(folder, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(content)
