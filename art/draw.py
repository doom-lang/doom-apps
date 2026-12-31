#!/usr/bin/env python3
"""Draws every picture of the READMEs, in the colours of Doom.

    python art/draw.py

Needs nothing but Python. The numbers come from attack.py and the rights from the Doomfiles, so neither can drift.
Every line of code in a picture is looked up in the source: if it is gone, this stops and says so.
"""
import ast, os, tomllib
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
APPS = os.path.dirname(HERE)

# The colours of the project, dark to light.
NIGHT, MOSS, HEDGE, LEAF, FERN, LIME, GLARE = "#04140b", "#0a2613", "#1d4f27", "#2f8034", "#6fce0e", "#b4ff00", "#e6ff94"
TEXT, QUIET = "#f4ffe0", "#a3c791"
SANS = "ui-sans-serif,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"

# Light. Every picture can fill with these: url(#lime) and so on.
SHADES = {"lime": ("0 0 1 1", [(0, "#f3ffb8"), (0.32, LIME), (0.72, "#5fe01c"), (1, "#0fb457")]), "flat": ("0 0 1 0", [(0, "#3fdc3a"), (0.45, "#a6fb10"), (1, "#ecff80")]),
          "ink": ("0 0 1 1", [(0, "#ffffff"), (0.55, TEXT), (1, LIME)]), "leaf": ("0 0 1 0", [(0, "#14522c"), (1, "#3fa03c")]), "panel": ("0 0 1 1", [(0, "#12401f"), (0.5, MOSS), (1, "#061a0e")]),
          "edge": ("0 0 1 1", [(0, LIME), (0.35, LEAF), (0.7, HEDGE), (1, "#8df018")]), "left": ("0 0 0 1", [(0, "#f7ffc9"), (0.4, LIME), (1, "#17a83f")]), "right": ("0 0 0 1", [(0, "#8ee81a"), (1, "#0a6a34")]),
          "over_": ("0 0 1 1", [(0, "#eaff8c"), (0.5, LIME), (1, "#6be31b")]), "below": ("0 1 1 0", [(0, "#07502b"), (0.6, "#15a043"), (1, "#7be01b")]), "facet": ("0 0 1 1", [(0, "#ffffff"), (1, "#c8ff3d")]), "dark": ("0 1 1 0", [(0, "#043d22"), (1, "#23b04a")])}

def light():
    """The gradients and the glows. `glow` is for lines and marks, `bloom` for what should light up its surroundings."""
    made = ""
    for name, (axis, stops) in SHADES.items():
        x1, y1, x2, y2 = axis.split()
        made += f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{at}" stop-color="{c}"/>' for at, c in stops) + "</linearGradient>"
    made += (f'<radialGradient id="aura"><stop offset="0" stop-color="#58f03c" stop-opacity=".46"/><stop offset=".45" stop-color="#1fc24a" stop-opacity=".17"/><stop offset="1" stop-color="#1fc24a" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="sun"><stop offset="0" stop-color="#fdffe6" stop-opacity=".9"/><stop offset="1" stop-color="#f3ffb8" stop-opacity="0"/></radialGradient>'
             # For words: the light stays behind them, so that they stay sharp.
             '<filter id="halo" x="-30%" y="-60%" width="160%" height="220%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="12" result="a"/><feComponentTransfer in="a" result="b"><feFuncA type="linear" slope=".3"/></feComponentTransfer>'
             '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    for name, near, far in (("glow", 1.2, 4), ("bloom", 3, 12), ("soft", 0.8, 3)):
        made += (f'<filter id="{name}" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{near}" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="{far}" result="b"/>'
                 '<feMerge><feMergeNode in="b"/><feMergeNode in="a"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    return f"<defs>{made}</defs>"

def aura(x, y, rx, ry, strength=1): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#aura)" opacity="{strength}"/>'

def text(x, y, s, size=14, fill=TEXT, weight=400, anchor="start", font=SANS, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>'

def box(x, y, w, h, fill=MOSS, stroke=HEDGE, r=2):
    paint = {MOSS: "url(#panel)"}.get(fill, fill)
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{paint}" stroke="{stroke}"/>'

def save(name, w, h, title, *parts, ground=True):
    # The light comes from the upper left, and answers faintly from the lower right.
    back = (f'<clipPath id="sheet"><rect width="{w}" height="{h}" rx="4"/></clipPath><g clip-path="url(#sheet)"><rect width="{w}" height="{h}" fill="{NIGHT}"/>{aura(w * 0.1, 0, w * 0.5, h * 0.9, 0.62)}{aura(w, h, w * 0.42, h * 0.7, 0.36)}'
            f'<path d="M{w * 0.62:.0f} 0h26L{w * 0.62 - h * 0.35:.0f} {h}h-26z" fill="{LIME}" opacity=".035"/></g><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="4" fill="none" stroke="url(#edge)" stroke-width="1.5"/>' if ground else "")
    parts = (light(), back, *parts)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title, {chr(34): "&quot;"})}"><title>{escape(title)}</title>{"".join(parts)}</svg>\n'
    with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as fh: fh.write(svg)

def blade(x, y, size, glow="bloom"):
    """The symbol with light on it: every facet is turned a little differently."""
    return (f'<g transform="translate({x} {y}) scale({size / 100})"><g filter="url(#{glow})">'
            '<path d="M4 0L24 14V86L4 100z" fill="url(#left)"/><path d="M15 7.700L24 14V86L15 92.300z" fill="url(#right)"/>'
            '<path d="M29 17L58 0L81 50H72L52 28L29 38z" fill="url(#over_)"/><path d="M29 83L58 100L81 50H72L52 72L29 62z" fill="url(#below)"/>'
            '<path d="M58 0L100 50H81z" fill="url(#facet)"/><path d="M58 100L100 50H81z" fill="url(#dark)"/></g>'
            '<path d="M4 0L24 14M29 17L58 0L100 50" fill="none" stroke="#fff" stroke-width=".9" stroke-opacity=".85"/></g>')

def word(x, y, h, fill=TEXT):
    """"doom" from the straight edges and angles of the blade, all on the line `y`. Drawn as shapes, so that it looks the
    same whatever fonts the reader has. `h` is the height of an o; the stem of the d is as tall as a mark of h / 0.7."""
    o = "M0 35L20 0H58L78 35L58 70H20zM21 35L31 53H47L57 35L47 17H31z"
    d = "M50-30L69-17V70H20L0 35L20 0H50zM50 17H31L21 35L31 53H50z"
    m = "M0 0H40L52 13L64 0H88L104 19V70H85V26L78 17H71L61.500 28V70H42.500V28L33 17H19V70H0z"
    letters = "".join(f'<path transform="translate({at} 0)" d="{shape}"/>' for at, shape in ((0, d), (79, o), (166, o), (254, m)))
    return f'<g transform="translate({x} {y - h:.2f}) scale({h / 70:.4f})" fill="{fill}" fill-rule="evenodd">{letters}</g>'

def beam(x, w, h, lean, fill, opacity=1, blur=""):
    """A band of light that leans like the edge of the blade."""
    return f'<path d="M{x} 0h{w}L{x + w - lean} {h}h{-w}z" fill="{fill}" opacity="{opacity}"{blur}/>'


def source(app):
    folder = os.path.join(APPS, app, "src")
    files = [os.path.join(APPS, app, "Doomfile")] + [os.path.join(folder, name) for name in sorted(os.listdir(folder)) if name.endswith(".doom")]
    return "".join(open(file, encoding="utf-8").read() for file in files)

def arrow(d): return f'<path d="{d}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>'

def chip(x, y, s, w=78, solid=True):
    """Solid: it stops here. Outline: it is made safe and goes on."""
    paint = f'fill="url(#flat)"' if solid else f'fill="{NIGHT}" stroke="{FERN}" stroke-width="1.5"'
    return f'<rect x="{x}" y="{y}" width="{w}" height="26" {paint}/>' + text(x + w / 2, y + 17.5, s, 13, NIGHT if solid else LIME, 700, "middle", MONO)

STOPS = {"401", "403", "404", "303"}    # besides the codes of Doom

def flow(app, title, sub, steps, ends):
    """A request or a file on its way through an app. On the left what the program does, on the right where Doom steps in."""
    code, step = source(app), 78
    w, h, left, right = 1080, 96 + step * len(steps) + 96, 512, 604
    out = [text(36, 46, title, 21, "#fff", 700), text(36, 70, sub, 14, QUIET),
           chip(604, 34, "R0xx"), text(692, 52, "stops it here", 13, TEXT), chip(812, 34, "escaped", solid=False), text(900, 52, "made safe, goes on", 13, TEXT)]
    for i, (what, line, *doom) in enumerate(steps):
        y = 96 + i * step
        if line not in code: raise SystemExit(f"{app}: this line is no longer in the source: {line}")
        shown = line.replace('\\"', '"')
        out += [box(36, y, left, 56, MOSS, LEAF), text(54, y + 23, what, 15, "#fff", 700), text(54, y + 43, shown, 12.5, QUIET, font=MONO), arrow(f"M292 {y + 60}v13m-6-6l6 6 6-6")]
        rule, *says = doom
        hard = rule[0] in "BRJ" or rule in STOPS
        out += [f'<path d="M{36 + left} {y + 28}H{right}" stroke="{LIME if hard else FERN}" stroke-width="2" {"" if hard else "stroke-dasharray=" + chr(34) + "3 5" + chr(34)}/>',
                box(right, y, 440, 56, NIGHT, LIME if hard else HEDGE), chip(right + 14, y + 15, rule, solid=hard)]
        out += [text(right + 108, y + 24 + 20 * j, s, 14) for j, s in enumerate(says)]
    y, n = 96 + step * len(steps), len(ends)
    wide = (1008 - 14 * (n - 1)) / n
    for i, (mark, says) in enumerate(ends):
        x = 36 + i * (wide + 14)
        out += [f'<rect x="{x:.1f}" y="{y}" width="{wide:.1f}" height="68" fill="{LIME}" fill-opacity=".1" stroke="{LIME}"/>', text(round(x + 18, 1), y + 29, mark, 16, LIME, 700), text(round(x + 18, 1), y + 51, says, 14)]
    save(f"{app}.svg", w, h, title + ". " + " ".join(f"{s[0]}: {' '.join(s[2:])}." for s in steps), *out)

def ledger():
    flow("ledger", "One request through Ledger", "Somebody adds a line to an invoice.", [
        ("A form arrives", 'route POST "/invoices/{invoice}/lines" login live => add_line', "403", "Sent by another web site: refused,", "before any code of the app runs."),
        ("Who sends it?", 'login "/login" accounts second_factor => frame', "303", "Doom keeps passwords, codes and sessions.", "Without a good one it is the log-in."),
        ("Which invoice?", 'let id = id.parse(req.path["invoice"] ?? "")', "B042", "An Id is random. An app that numbers", "its invoices 1, 2, 3 does not compile."),
        ("Is it theirs?", "WHERE id = {id} AND owner = {owner} AND paid IS NULL", "B035", "The owner has to be named. Without it", "there is no program."),
        ("Is it a sensible line?", "keeps cents >= 0 && cents <= 1000000", "R043", "A line with a negative price cannot exist,", "not even for a moment."),
        ("The line is stored", "VALUES ({id}, {owner}, {invoice}, {line.what}, {line.count},", "bound", "Every {hole} goes along as a value.", "SQL in it stays text."),
        ("The page changes in place", '{line.what}<small class=\\"per quiet\\">{count} × {each}</small>', "escaped", "A script in a line stays text. The only one", "that runs is that of Doom, by its digest."),
    ], [("Ann gets her invoice", "with the new line on it"), ("Bob gets 404", "the same as for an invoice that does not exist")])

def helpdesk():
    flow("helpdesk", "One ticket through Helpdesk", "A visitor without an account writes, and the staff answers.", [
        ("Somebody is invited", "account.invite(address)", "B031", "Only the staff and the operator name an", "address. A visitor cannot make it send mail."),
        ("A visitor writes", 'route POST "/tickets" public upload => open_ticket', "403", "Sent by another web site: refused. More", "than 16 MiB: 413."),
        ("With a picture", 'upload.save(photo, "pictures/{id}.{kind}")', "none", "The first bytes say what it is. A page that", "calls itself cat.png is not stored."),
        ("The ticket gets its key", "let id = id.new()", "B042", "122 random bits. With numbered tickets", "anybody could count through them."),
        ("The private link opens it", "let id = id.parse(id) else { return none }", "404", "What is no Id never reaches the database.", "A guessed one finds nothing."),
        ("It is shown", "let body = ui.typed(m.text)", "escaped", "A script in a ticket stays text, for the", "staff as well."),
        ("A model may suggest an answer", "question(model, 400, TASK, personal.share(", "B045", "Only if you start it with one. The source has", "to say that texts go there. People send."),
        ("The staff answers", 'route POST "/desk/{ticket}" login shared live => answer', "B035", "Everyone on the desk sees every ticket.", "The route has to say so: shared."),
    ], [("The visitor", "sees the answer appear at the private link"), ("Everybody else", "finds no list, no next number and no way in")])

def watchtower():
    flow("watchtower", "One log through Watchtower", "Every line of a log was written by a stranger, also by those who attack.", [
        ("Every ten seconds a job looks", 'every "10s" => watch', "R010", "It has a budget of steps. A log that is made", "to keep it busy forever stops it instead."),
        ("It goes on where it was", 'fs.lines("logs/{file}", from)', "R021", "A name such as ../../private.txt leads", "out of the folder. The job stops."),
        ("A line is read", "match lines.read(line) {", "B040", "It may be nonsense, so read gives an", "Option. Forgetting that does not compile."),
        ("Signs of an attack are counted", "let found = signs.found(hit.page)", "B010", "This module asked for nothing, so it can", "only calculate."),
        ("People see it", "ui.code(e.page)", "escaped", "The script of an attacker is text on the", "page, and for programs and agents too."),
        ("Agents ask", "tool find_suspects guard(client) shared reads => find_suspects", "401", "Only with a token. And reads is a promise", "that the compiler holds the tool to."),
        ("The log stays here", '"fs.read" = ["logs/"]', "B011", "No network, and no right to write a file.", "It cannot send your log or change it."),
    ], [("People", "charts and a list, which changes by itself"), ("Programs", "a JSON API with an OpenAPI description"), ("Agents", "three tools, over MCP")])

def pulse():
    flow("pulse", "One run of Pulse", "Do the sites answer, as they should and as fast as usual?", [
        ("You may name one site", 'let wanted = text.lower(input("site"))', "B031", "Text from outside. It can pick a name", "from the list, and never a server."),
        ("The site is asked", 'http.try_get("https://github.com/about")', "B020", "The address stands in the source, as", "text that nobody can put together."),
        ("Is it on the list?", 'needs db, net("https://github.com")', "B011", "A server that needs and the Doomfile do", "not name cannot be reached."),
        ("Where does the name lead?", "let answer = fetch(site) else", "R020", "Into your own network: refused, also", "if the name led elsewhere before."),
        ("Is it slower than usual?", "ensures list.contains(took, result)", "R043", "A contract: what is usual is a time that", "was really measured."),
        ("How many were wrong?", "requires down == 0", "R042", "Another one. One site down, and the", "program ends with exit code 3."),
    ], [("Exit code 0", "all up, and the deployment goes on"), ("Exit code 3", "one is down or wrong, and the build stops")])

def skies():
    flow("skies", "One question to Skies", "Two kinds of strangers send text: the visitor, and the servers that know the weather.", [
        ("A visitor types a city", 'let city = ui.value(form, "city")', "none", "Too long, or units that nobody offered:", "the form says what is wrong."),
        ("The city goes into an address", "api.open-meteo.com/v1/search?name={city}&count=5", "encoded", "& and # in the name stay part of the name.", "Nobody adds a parameter."),
        ("Two servers are asked", 'net("https://geocoding-api.open-meteo.com")', "B011", "Both stand in the Doomfile. Every other", "one does not compile."),
        ("The answer is read", "json.read[Forecast](answer.body)", "none", "What does not fit is none, and the page", "says so. The app goes on."),
        ("The weather is shown", "let says = text_of(sky)", "B040", "A kind of weather without a word and a", "picture does not compile."),
        ("The picture is sent", 'return file("pictures/{name}")', "R021", "Nothing leads out of the folder. A path", "with .. in it already gets a 400."),
    ], [("The forecast", "now, 24 hours and seven days"), ("No such city", "a page that says so"), ("No answer", "a page that says that, too")])

def terminal():
    """Two runs of Pulse, as they were printed. In the second one Pulse expected another word on the page of GitHub."""
    good, bad = LIME, "#ffb59e"
    ran, up = [("$ ", LIME), ("doom run pulse.doomed --db pulse.db", TEXT)], lambda says: [("up     ", good), (says, TEXT)]
    lines = [ran, up("github      234 ms"), up("rust        47 ms"), up("portfolio   203 ms"), [("all up", "url(#flat)")], [],
             ran, [("WRONG  ", bad), ("github      not the page we know", TEXT)], up("rust        45 ms"), up("portfolio   175 ms"),
             [("DOOMED[R042]", bad), (": a function was called in a way that its contract forbids (execution stopped, fail-closed)", TEXT)], [],
             [("$ ", LIME), ("echo $?", TEXT)], [("3", TEXT)]]
    w, h = 1080, 72 + 26 * len(lines) + 14
    out = [f'<rect x="1.5" y="1.5" width="{w - 3}" height="42" fill="{LIME}" fill-opacity=".08"/>', *(f'<path d="M{24 + 18 * i} 32l5-18h10l-5 18z" fill="{c}"/>' for i, c in enumerate((LEAF, FERN, LIME))), text(w / 2, 28, "pulse", 14, QUIET, anchor="middle", font=MONO)]
    for i, line in enumerate(lines):
        spans = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in line)
        if line: out.append(f'<text x="28" y="{80 + i * 26}" font-family="{MONO}" font-size="16" xml:space="preserve">{spans}</text>')
    save("pulse-run.svg", w, h, "Pulse twice: all sites up, and one that is wrong, which ends with exit code 3", *out)

def overview():
    """What each app may touch. Read from the Doomfiles."""
    columns = [("port", 84), ("database", 104), ("files", 176), ("other servers", 258), ("secrets", 160)]
    names = ["ledger", "helpdesk", "watchtower", "pulse", "skies"]
    w, h = 1080, 116 + 62 * len(names) + 56
    out = [text(36, 46, "What each app may touch", 21, "#fff", 700), text(36, 70, "Read from the Doomfiles. What is not on the list is out of reach, and no line of code can change that.", 14, QUIET)]
    x = 196
    for name, wide in columns: out.append(text(x, 104, name, 13, QUIET)); x += wide
    for i, name in enumerate(names):
        grants = tomllib.load(open(os.path.join(APPS, name, "Doomfile"), "rb"))["grants"]
        hosts = [n.removeprefix("https://").removeprefix("http://") for n in grants.get("net", [])] + [f"mail: {n}" for n in grants.get("mail", [])]
        cells = [grants.get("http.serve", []), ["its own"] if grants.get("db") else [], [f"reads {f}" for f in grants.get("fs.read", [])] + [f"writes {f}" for f in grants.get("fs.write", [])], hosts, grants.get("secrets", [])]
        y = 116 + i * 62
        out += [box(36, y, 1008, 54, MOSS, HEDGE), text(54, y + 33, name, 16, LIME, 700)]
        x = 196
        for (_, wide), given in zip(columns, cells):
            size = 12 if len(given) > 2 else 13
            gap = 15 if len(given) > 2 else 18
            top = y + 32 - gap * (len(given) - 1) / 2
            out += [text(x, round(top + gap * j, 1), g, size, TEXT, 600, font=MONO) for j, g in enumerate(given)] or [f'<path d="M{x} {y + 27}h14" stroke="{LEAF}" stroke-width="2"/>']
            x += wide
    out.append(text(36, h - 26, "Helpdesk and Watchtower may also write to their log. None may start another program. The library for the pages may touch nothing.", 14, QUIET))
    save("overview.svg", w, h, "What each app may touch, from its Doomfile", *out)

def attacks():
    """How many of each kind. Counted in attack.py."""
    tree = ast.parse(open(os.path.join(APPS, "attack.py"), encoding="utf-8").read())
    calls = {f.name: sum(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "report" for n in ast.walk(f)) for f in tree.body if isinstance(f, ast.FunctionDef)}
    planted = next(len(n.value.elts) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "MISTAKES")
    rows = [("Ledger", calls["ledger"], "from outside", "shown as text, bound as a value, or answered with 303, 403, 404"),
            ("Helpdesk", calls["helpdesk"], "from outside", "shown as text, refused by the form, or answered with 303, 400, 403, 404, 413, 421"),
            ("Watchtower", calls["watchtower"], "from outside, and by an agent", "shown as text, refused before a tool runs, or answered with 400, 401, 403"),
            ("Planted in the source", planted, "one mistake at a time", "refused by the compiler: B001 B010 B011 B012 B013 B020 B021 B030 B031 B033 B034 B035 B036 B042 B043 B045"),
            ("Forged", calls["after"], "one word in a sealed program", "refused by the judge: J002")]
    total = sum(n for _, n, _, _ in rows)
    w, h, unit = 1080, 104 + 96 * len(rows) + 8, 40
    out = [text(36, 46, "Who stopped what", 21, "#fff", 700), text(36, 70, "Each blade is an attack of attack.py that got nowhere.", 14, QUIET), text(1044, 60, f"{total} of {total}", 34, "url(#flat)", 900, "end")]
    for i, (name, n, what, how) in enumerate(rows):
        y = 104 + i * 96
        out += [text(36, y + 14, name, 16, "#fff", 700), text(36, y + 36, what, 13, QUIET), text(288, y + 27, str(n), 24, LIME, 800, "end")]
        out += [f'<path d="M{312 + j * unit + 8} {y}h{unit - 6}l-9 34h-{unit - 6}z" fill="url(#lime)"/>' for j in range(n)]
        out += [text(312, y + 58, how, 13, TEXT)]
        if i: out.append(f'<path d="M36 {y - 20}H1044" stroke="{HEDGE}"/>')
    save("attacks.svg", w, h, f"{total} of {total} attacks stopped: " + ", ".join(f"{name.lower()} {n}" for name, n, _, _ in rows), *out)

def banner():
    w, h, lean = 1280, 420, 148
    apps = [("ledger", "invoices for many people"), ("helpdesk", "tickets behind a private link"), ("watchtower", "who attacked your server"), ("pulse", "are the sites up, and fast?"), ("skies", "the weather, anywhere")]
    rows = "".join(text(808, 126 + i * 45, a, 18, "url(#flat)", 700, font=MONO) + text(950, 126 + i * 45, b, 16) for i, (a, b) in enumerate(apps))
    soft = ' filter="url(#bloom)"'
    # Chips of light that the cut throws off. The numbers are fixed, so that the picture is the same every time.
    chips = "".join(f'<path d="M{x} {y}l{d} {-d * 1.6}l{d * 0.7} {d * 1.1}z" fill="url(#facet)" opacity="{o}"/>' for x, y, d, o in
                    ((668, 66, 7, .9), (690, 34, 4, .7), (660, 140, 4, .6), (642, 214, 6, .8), (602, 300, 4, .6), (580, 352, 8, .9), (556, 262, 3, .5), (700, 118, 3, .7), (540, 392, 5, .5)))
    save("banner.svg", w, h, "Five apps in Doom: ledger, helpdesk, watchtower, pulse and skies. No security code.",
         f'<clipPath id="c"><path d="M0 0H1280V420H0z"/></clipPath><g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{NIGHT}"/>',
         aura(150, 120, 460, 330, 0.75), aura(560, 430, 420, 200, 0.6),
         f'<path d="M868 0H1280V420H720z" fill="url(#lime)"/><clipPath id="slab"><path d="M868 0H1280V420H720z"/></clipPath><ellipse cx="930" cy="20" rx="420" ry="300" fill="url(#sun)" clip-path="url(#slab)"/>{beam(1170, 60, h, lean, "#fff", 0.16)}{beam(1246, 18, h, lean, "#fff", 0.2)}',
         beam(820, 26, h, lean, "url(#lime)", 1, soft), beam(830, 5, h, lean, "#fff", 0.95), beam(782, 9, h, lean, "#3fe04a", 0.9, soft), beam(754, 3, h, lean, LIME, 0.6), chips, "</g>",
         f'<path d="M780 78H1236V342H780z" fill="#020b06" opacity=".55" filter="url(#bloom)"/><path d="M780 78H1236V342H780z" fill="#04140b" fill-opacity=".94" stroke="url(#facet)" stroke-width="1.5"/>', rows,
         blade(64, 62, 78), f'<g filter="url(#halo)">{word(156, 140, 54.6, TEXT)}</g>',
         text(64, 228, "Five apps.", 62, "#fff", 900), f'<g filter="url(#halo)">{text(64, 296, "No security code.", 62, "url(#flat)", 900)}</g>',
         text(64, 348, "Working programs, and a script that attacks them.", 19, QUIET),
         f'<path d="M1 1H1279V419H1z" fill="none" stroke="url(#edge)" stroke-width="2"/>', ground=False)

if __name__ == "__main__":
    for draw in (banner, overview, attacks, ledger, helpdesk, watchtower, pulse, skies, terminal): draw()
