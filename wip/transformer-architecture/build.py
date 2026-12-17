"""Builds the Transformer Architecture working deck (index.html beside this file).
Run from the repo root: python3 wip/transformer-architecture/build.py
Stages with more than one candidate visual group as alternates: left/right
moves through stages, up/down compares candidates (dwmkerr slides runtime)."""
import json, random, html

OUT = 'wip/transformer-architecture/index.html'
NB = {int(k): v for k, v in json.load(open('wip/transformer-architecture/data/gpt2-token-neighbours.json')).items()}

BLUE, VIOLET, AMBER, GREEN, INK, MUTED, CARD, BORDER = '#42a5f5', '#b39ddb', '#ffb74d', '#66bb6a', '#e8e8ee', '#8a8a98', '#15151c', '#3a3a48'
SENT = [('Do', 5211), (' and', 290), ('ro', 305), ('ids', 2340), (' dream', 4320), (' of', 286), (' electric', 5186)]
NEG = [('And', 1870), ('ro', 305), ('ids', 2340), (' do', 466), (' not', 407), (' dream', 4320)]

def esc(s): return html.escape(s, quote=False)

# ---------- svg helpers ----------
def text(x, y, s, size=18, fill=INK, anchor='middle', weight=400, extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{esc(s)}</text>'

def block(x, y, w, h, label, sub='', col=BORDER, fill=CARD, op=1, lw=1.5):
    s = f'<g opacity="{op}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{col}" stroke-width="{lw}"/>'
    if label: s += text(x + 18, y + 34, label, 22, INK, 'start', 600)
    if sub: s += text(x + 18, y + 58, sub, 14, MUTED, 'start')
    return s + '</g>'

def chip(x, y, s, col=BLUE, w=None, size=18, fill=None, id_=None):
    w = w or max(44, 14 + len(s) * 11)
    out = f'<rect x="{x}" y="{y}" width="{w}" height="36" rx="7" fill="{fill or "rgba(255,255,255,0.05)"}" stroke="{col}" stroke-width="1.5"/>' + text(x + w / 2, y + 24, s.replace(' ', '␣'), size, INK, 'middle', 500, 'font-family="ui-monospace, Menlo, monospace"')
    if id_ is not None: out += text(x + w / 2, y + 56, str(id_), 13, MUTED)
    return out, w

def chips(words, x, y, col=BLUE, gap=10, ids=False):
    out, xs = '', []
    for w, i in words:
        c, cw = chip(x, y, w, col, id_=i if ids else None); out += c; xs.append((x, cw)); x += cw + gap
    return out, xs

def arrow(x1, y1, x2, y2, col=MUTED, w=1.5, op=1, dash=''):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}" opacity="{op}" marker-end="url(#ah)" {"stroke-dasharray=" + chr(34) + dash + chr(34) if dash else ""}/>'

def columns(x, y, w, h, n=12, lit=(), labels=None, col=VIOLET):
    cw = (w - (n - 1) * 6) / n; s = ''
    for i in range(n):
        cx = x + i * (cw + 6); on = i in lit
        s += f'<rect x="{cx}" y="{y}" width="{cw}" height="{h}" rx="4" fill="{col if on else "rgba(179,157,219,0.10)"}" fill-opacity="{0.55 if on else 1}" stroke="{col}" stroke-opacity="{1 if on else 0.4}"/>'
        if labels and i in labels: s += f'<text x="{cx + cw / 2}" y="{y - 10}" font-size="12" fill="{INK}" text-anchor="middle" transform="rotate(-30 {cx + cw / 2} {y - 10})">{esc(labels[i])}</text>'
    return s

def lines(x, y, w, h, n=12, lit=(), col=VIOLET):
    s = ''; step = h / (n + 1)
    for i in range(n):
        ly = y + step * (i + 1); on = i in lit
        s += f'<line x1="{x + 10}" y1="{ly}" x2="{x + w - 10}" y2="{ly}" stroke="{col}" stroke-width="{3 if on else 1.5}" opacity="{1 if on else 0.35}"/>'
    return s

def galaxy(cx, cy, n=700, r=430, op=0.28, seed=3, spin=True):
    rnd = random.Random(seed); s = f'<g class="{"galaxy" if spin else ""}" opacity="{op}" style="transform-origin:{cx}px {cy}px">'
    for i in range(n):
        if rnd.random() < 0.25: rr = abs(rnd.gauss(0, 0.16)) * r; a = rnd.random() * 6.283
        else:
            arm = rnd.randrange(2); rad = 0.12 + rnd.random() ** 0.7 * 0.95; a = (rad - 0.12) * 4.2 + arm * 3.1416 + rnd.gauss(0, 0.28); rr = rad * r
        s += f'<circle cx="{cx + rr * __import__("math").cos(a):.0f}" cy="{cy + rr * __import__("math").sin(a) * 0.55:.0f}" r="{1 + rnd.random() * 1.4:.1f}" fill="{"#ffe0b0" if rr < r * 0.2 else "#dfe6ff"}" opacity="{0.4 + rnd.random() * 0.6:.2f}"/>'
    return s + '</g>'

def axes(x, y, size=180):
    # a small isometric axis set, origin at (x, y)
    s = f'<g stroke="{MUTED}" stroke-width="1.2" opacity="0.8">'
    s += f'<line x1="{x}" y1="{y}" x2="{x + size}" y2="{y}"/><line x1="{x}" y1="{y}" x2="{x}" y2="{y - size}"/><line x1="{x}" y1="{y}" x2="{x - size * 0.6}" y2="{y + size * 0.45}"/></g>'
    return s

def vec(x, y, dx, dy, col, label='', w=3, lo=(0, 0)):
    import math
    L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L; hx, hy = x + dx, y + dy; hs = 6 + w * 2
    s = f'<line x1="{x}" y1="{y}" x2="{hx - ux * hs * 0.6:.1f}" y2="{hy - uy * hs * 0.6:.1f}" stroke="{col}" stroke-width="{w}"/>'
    s += f'<polygon points="{hx:.1f},{hy:.1f} {hx - ux * hs - uy * hs * 0.45:.1f},{hy - uy * hs + ux * hs * 0.45:.1f} {hx - ux * hs + uy * hs * 0.45:.1f},{hy - uy * hs - ux * hs * 0.45:.1f}" fill="{col}"/>'
    if label: s += text(x + dx + (14 if dx >= 0 else -14) + lo[0], y + dy - 8 + lo[1], label, 15, col, 'start' if dx >= 0 else 'end', 500)
    return s

def table(x, y, rows, w=360, rh=30, hi=(), head='vocabulary'):
    s = text(x, y - 12, head, 13, MUTED, 'start', 600, 'letter-spacing="0.12em"')
    for i, (rid, tok) in enumerate(rows):
        ry = y + i * rh; on = rid in hi
        s += f'<rect x="{x}" y="{ry}" width="{w}" height="{rh}" fill="{"rgba(66,165,245,0.16)" if on else "rgba(255,255,255,0.025)"}" stroke="{BORDER}" stroke-width="0.8"/>'
        if rid == '...': s += text(x + 60, ry + 20, '...', 15, MUTED, 'end'); continue
        s += text(x + 60, ry + 20, str(rid), 14, INK if on else MUTED, 'end', 600 if on else 400, 'font-family="ui-monospace, Menlo, monospace"')
        s += text(x + 84, ry + 20, tok.replace(' ', '␣'), 15, INK if on else MUTED, 'start', 600 if on else 400, 'font-family="ui-monospace, Menlo, monospace"')
    return s

DEFS = f'''<defs>
<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker>
''' + ''.join(f'<marker id="ah-{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for c in [BLUE, VIOLET, AMBER, GREEN, INK, MUTED]) + '</defs>'

def svg(body, gal=False):
    return f'<svg viewBox="0 0 1150 1080" width="1150" height="1080">{DEFS}{galaxy(575, 540) if gal else ""}{body}</svg>'

# ---------- shared diagram pieces ----------
def three_blocks(detail=True, op=1, lit=None, sentence=False):
    s = ''
    X, W = 200, 750
    # input
    s += block(X, 110, W, 230, 'Input', 'tokens, vectors', BLUE, op=op)
    if detail:
        c, xs = chips(SENT[:5] + [(' electric', 0)], X + 30, 180, BLUE); s += c
        for i, (cx, cw) in enumerate(xs): s += vec(cx + cw / 2, 300, 12 + i * 3, -36 + i * 4, BLUE, w=2)
    # transformer
    s += block(X, 380, W, 350, 'Transformer', 'attention, feed-forward', VIOLET, op=op)
    if detail:
        s += text(X + 30, 462, 'attention', 12, MUTED, 'start') + text(X + 400, 462, 'feed-forward', 12, MUTED, 'start')
        for li in range(3):
            by = 472 + li * 86
            s += f'<rect x="{X + 20}" y="{by}" width="710" height="72" rx="6" fill="rgba(179,157,219,0.04)" stroke="{VIOLET}" stroke-opacity="0.35"/>' + text(X + 725, by + 44, 'layer', 11, MUTED, 'end')
            s += columns(X + 30, by + 10, 330, 52, 12) + f'<rect x="{X + 400}" y="{by + 10}" width="300" height="52" rx="4" fill="rgba(179,157,219,0.06)" stroke="{VIOLET}" stroke-opacity="0.4"/>' + lines(X + 400, by + 10, 300, 52, 3)
            s += arrow(X + 365, by + 36, X + 396, by + 36, VIOLET, 1, 0.6)
        s += text(X + 375, 720, '... the same again, twelve layers in all', 12, MUTED)
    # output
    s += block(X, 770, W, 230, 'Output', 'one token at a time', AMBER, op=op)
    if detail:
        s += f'<rect x="{X + 40}" y="840" width="120" height="130" rx="4" fill="rgba(255,255,255,0.03)" stroke="{BORDER}"/>'
        for i in range(9): s += f'<line x1="{X + 48}" y1="{852 + i * 14}" x2="{X + 152}" y2="{852 + i * 14}" stroke="{BORDER}" stroke-width="1"/>'
        s += text(X + 100, 990, 'vocabulary', 12, MUTED)
        for i, h in enumerate([90, 30, 14, 8, 5]): s += f'<rect x="{X + 230 + i * 26}" y="{970 - h}" width="18" height="{h}" fill="{AMBER}" opacity="{0.9 - i * 0.15}"/>'
        s += text(X + 290, 990, 'softmax', 12, MUTED)
        c, _ = chip(X + 460, 880, ' sheep', AMBER); s += c + text(X + 500, 990, 'sample', 12, MUTED)
        s += arrow(X + 520, 880, X + 520, 800, AMBER, dash='4 4') + text(X + 590, 850, 'append, repeat', 12, MUTED, 'start')
    s += arrow(X + W / 2, 340, X + W / 2, 378) + arrow(X + W / 2, 730, X + W / 2, 768)
    if sentence:
        c, _ = chips([(w, 0) for w, _ in SENT], X + 40, 40, BLUE); s += c + arrow(X + W / 2, 80, X + W / 2, 108)
        c, _ = chip(X + W / 2 - 40, 1020, ' sheep', AMBER); s += c + arrow(X + W / 2, 1000, X + W / 2, 1018)
    return s

# ---------- stage visuals ----------
def s1a(): return svg(three_blocks(True), gal=True)
def s1b(): return svg(three_blocks(False, sentence=True), gal=True)
def s1c():
    X = 300; s = ''
    s += block(X, 60, 550, 54, 'Tokeniser', col=BLUE) + arrow(X + 275, 114, X + 275, 136)
    s += block(X, 138, 250, 54, 'Token embedding', col=BLUE) + block(X + 300, 138, 250, 54, 'Position embedding', col=BLUE)
    s += f'<circle cx="{X + 275}" cy="226" r="14" fill="{CARD}" stroke="{INK}"/>' + text(X + 275, 232, '+', 20, INK) + arrow(X + 125, 192, X + 262, 220) + arrow(X + 425, 192, X + 288, 220) + arrow(X + 275, 240, X + 275, 270)
    s += block(X - 40, 272, 630, 400, 'Transformer block', 'x N', VIOLET)
    s += block(X + 40, 340, 470, 60, 'Masked multi-head self-attention', col=VIOLET)
    s += f'<circle cx="{X + 275}" cy="440" r="14" fill="{CARD}" stroke="{INK}"/>' + text(X + 275, 446, '+', 20, INK)
    s += f'<path d="M{X + 20} 300 L{X + 20} 440 L{X + 261} 440" fill="none" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#ah)"/>' + arrow(X + 275, 400, X + 275, 426) + arrow(X + 275, 454, X + 275, 500)
    s += block(X + 40, 502, 470, 60, 'Feed-forward (MLP)', col=VIOLET)
    s += f'<circle cx="{X + 275}" cy="610" r="14" fill="{CARD}" stroke="{INK}"/>' + text(X + 275, 616, '+', 20, INK)
    s += f'<path d="M{X + 20} 470 L{X + 20} 610 L{X + 261} 610" fill="none" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#ah)"/>' + arrow(X + 275, 562, X + 275, 596) + arrow(X + 275, 672, X + 275, 700)
    s += block(X, 702, 550, 54, 'LM head (unembedding)', col=AMBER) + arrow(X + 275, 756, X + 275, 782)
    s += block(X, 784, 550, 54, 'Softmax', col=AMBER) + arrow(X + 275, 838, X + 275, 864)
    s += block(X, 866, 550, 54, 'Sample', col=AMBER)
    s += f'<path d="M{X + 550} 893 L{X + 620} 893 L{X + 620} 87 L{X + 552} 87" fill="none" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="5 5" marker-end="url(#ah)"/>' + text(X + 630, 500, 'append', 13, MUTED, 'start')
    return svg(s, gal=True)

def s2a():
    s = block(120, 60, 910, 980, 'Input', 'tokens', BLUE)
    c, xs = chips(SENT, 170, 150, BLUE, ids=True); s += c
    s += f'<path d="M{xs[1][0]} 215 L{xs[1][0]} 228 L{xs[3][0] + xs[3][1]} 228 L{xs[3][0] + xs[3][1]} 215" fill="none" stroke="{MUTED}"/>' + text((xs[1][0] + xs[3][0] + xs[3][1]) / 2, 250, 'one word, three tokens', 13, MUTED)
    rows = NB[5211][:3] + [('...', '')] + NB[290][1:4] + [('...', '')] + NB[2340][1:4] + [('...', '')] + NB[4320][1:4] + [('...', '')] + NB[5186][1:4] + [('...', '')] + [(50256, '<|endoftext|>')]
    s += table(380, 320, rows, hi=(5211, 290, 2340, 4320, 5186), rh=28, w=380)
    for (cx, cw), (w, i) in zip(xs, SENT):
        if i in (5211, 290, 2340, 4320, 5186): s += arrow(cx + cw / 2, 212, 380, 330 + 28 * [r[0] for r in rows].index(i) + 14, BLUE, 1, 0.5)
    s += text(570, 1010, '50,257 rows', 13, MUTED)
    return svg(s)

def s2b():
    s = text(140, 100, 'vocabulary', 14, MUTED, 'start', 600, 'letter-spacing="0.14em"')
    s += f'<rect x="140" y="120" width="200" height="880" rx="6" fill="rgba(255,255,255,0.03)" stroke="{BORDER}"/>'
    for i in range(0, 880, 8): s += f'<line x1="150" y1="{124 + i}" x2="330" y2="{124 + i}" stroke="{BORDER}" stroke-width="0.6" opacity="0.6"/>'
    s += text(240, 1030, 'row 0 ... row 50,256', 13, MUTED)
    y = 160
    for w, i in SENT:
        ry = 120 + 880 * i / 50257; s += f'<rect x="142" y="{ry - 3}" width="196" height="6" fill="{BLUE}"/>'
        c, cw = chip(620, y, w, BLUE); s += c + text(600, y + 24, str(i), 15, MUTED, 'end', 400, 'font-family="ui-monospace, Menlo, monospace"') + f'<path d="M340 {ry} C 450 {ry}, 480 {y + 18}, 596 {y + 18}" fill="none" stroke="{BLUE}" stroke-width="1" opacity="0.6"/>'
        y += 70
    s += text(760, 100, 'look up each piece', 14, MUTED, 'start')
    return svg(s)

def s2c():
    c, xs = chips(SENT, 130, 300, BLUE, ids=True); s = c
    cx, cw = xs[3]
    s += f'<path d="M{cx + cw / 2} 360 L{cx + cw / 2} 420" stroke="{MUTED}" stroke-width="1.5"/>'
    s += table(cx - 140, 440, NB[2340], hi=(2340,), w=320, head='rows 2338 to 2342')
    s += text(575, 720, 'one of 50,257 rows', 14, MUTED)
    return svg(s)

def s3a():
    s = ''
    for k, (ox, dx, dy, pl) in enumerate([(230, 90, -110, 'position 2'), (720, 60, -40, 'position 5')]):
        oy = 760
        s += axes(ox, oy, 360) + text(ox + 370, oy + 15, 'x', 13, MUTED) + text(ox - 12, oy - 370, 'y', 13, MUTED) + text(ox - 230, oy + 180, 'z', 13, MUTED)
        s += vec(ox, oy, 230, -200, BLUE, 'dream, token row 4320') + vec(ox + 230, oy - 200, dx, dy, AMBER, pl, lo=(0, -26)) + vec(ox, oy, 230 + dx, -200 + dy, INK, 'dream at ' + pl.split()[1], 2, lo=(0, 30))
        s += text(ox + 150, 120 + 0, ['Androids do not dream', 'Do androids dream of electric'][k], 15, INK, 'middle', 500)
        s += text(ox + 150, 150, ['dream is the sixth token', 'dream is the fifth token'][k], 13, MUTED)
    s += text(575, 980, 'same token, different position, different arrow. 768 dimensions; three are drawn', 14, MUTED)
    return svg(s)

def s3b():
    s = ''
    for k, (x, head, n, hi) in enumerate([(140, 'token table, 50,257 rows', 24, 7), (700, 'position table, 1,024 rows', 24, 4)]):
        s += text(x, 110, head, 13, MUTED, 'start', 600, 'letter-spacing="0.12em"')
        for i in range(n):
            ry = 130 + i * 26; on = i == hi
            s += f'<rect x="{x}" y="{ry}" width="300" height="24" fill="{"rgba(66,165,245,0.16)" if on else "rgba(255,255,255,0.025)"}" stroke="{BORDER}" stroke-width="0.8"/>'
            s += vec(x + 40, ry + 18, 60 + (i * 37) % 120, -12 + (i * 11) % 14 - 7, (BLUE if k == 0 else AMBER) if on else MUTED, '', 2 if on else 1)
        s += text(x + 150, 130 + n * 26 + 20, '...', 15, MUTED)
    s += text(290, 320 + 0, '', 1)
    s += vec(300, 900, 150, -110, BLUE, 'token: dream') + text(470, 905, '+', 26, INK) + vec(500, 900, 50, -60, AMBER, 'position: 5th') + text(600, 905, '=', 26, INK) + vec(650, 900, 200, -170, INK, 'input to the transformer', 2)
    s += f'<path d="M290 316 C 290 600, 300 700, 300 880" fill="none" stroke="{BLUE}" stroke-width="1" stroke-dasharray="4 4" opacity="0.6"/><path d="M850 238 C 850 500, 520 700, 500 880" fill="none" stroke="{AMBER}" stroke-width="1" stroke-dasharray="4 4" opacity="0.6"/>'
    return svg(s)

def s3c():
    s = galaxy(575, 540, 900, 460, 0.8, 5, spin=False)
    pts = [('Do', 330, 420), ('androids', 760, 470), ('dream', 420, 640), ('of', 640, 300), ('electric', 870, 640)]
    for w, x, y in pts:
        s += f'<circle cx="{x}" cy="{y}" r="5" fill="{BLUE}"/>' + text(x, y - 14, w, 15, INK, 'middle', 500) + vec(x, y, 22, -14, AMBER, '', 2)
    s += text(575, 1000, 'each word is a point; its position nudges it a little (amber)', 15, MUTED)
    return svg(s)

def s4a():
    s = block(80, 60, 700, 960, 'Transformer', 'twelve layers, each with twelve heads then feed-forward', VIOLET)
    for li in range(6):
        by = 130 + li * 60 if li < 2 else 130 + 2 * 60 + 290 + (li - 3) * 60
        if li == 2:
            by = 250; s += f'<rect x="100" y="{by}" width="660" height="280" rx="8" fill="rgba(179,157,219,0.07)" stroke="{VIOLET}"/>' + text(115, by + 24, 'layer 3, expanded', 13, INK, 'start', 600)
            s += text(115, by + 56, 'attention: twelve heads read the same incoming points', 12, MUTED, 'start') + columns(115, by + 66, 400, 110, 12, lit=(1, 5, 9), labels={1: 'head 2', 5: 'head 6', 9: 'head 10'})
            s += arrow(520, by + 120, 560, by + 120, VIOLET, 1.5) + text(600, by + 56, 'feed-forward', 12, MUTED, 'start') + f'<rect x="560" y="{by + 66}" width="180" height="110" rx="4" fill="rgba(179,157,219,0.06)" stroke="{VIOLET}" stroke-opacity="0.5"/>' + lines(560, by + 66, 180, 110, 4)
            s += text(115, by + 215, 'their outputs are combined, then added to each point: the residual add', 12, MUTED, 'start')
            s += text(115, by + 250, 'a head in layer 3 and a head in layer 9 are different weights; no head runs through the stack', 12, MUTED, 'start')
            continue
        s += f'<rect x="100" y="{by}" width="660" height="48" rx="6" fill="rgba(179,157,219,0.04)" stroke="{VIOLET}" stroke-opacity="0.35"/>' + text(115, by + 30, f'layer {li + 1 if li < 2 else li + 7}', 12, MUTED, 'start') + columns(200, by + 8, 330, 32, 12) + f'<rect x="560" y="{by + 8}" width="180" height="32" rx="4" fill="rgba(179,157,219,0.06)" stroke="{VIOLET}" stroke-opacity="0.4"/>'
    s += text(430, 740, '...', 18, MUTED)
    s += text(830, 100, 'jobs we might design by hand', 13, MUTED, 'start', 600, 'letter-spacing="0.1em"') + text(830, 122, 'hypothetical roles, not found parts', 11, MUTED, 'start')
    for i, (name, blurb) in enumerate([('negation', 'which word does "not" apply to?'), ('pronoun', 'which noun does "it" mean?'), ('induction', 'A came before; what followed it last time?')]):
        cy = 160 + i * 110; s += f'<rect x="830" y="{cy}" width="300" height="86" rx="8" fill="{CARD}" stroke="{[VIOLET, GREEN, AMBER][i]}"/>' + text(846, cy + 30, name, 16, INK, 'start', 600) + text(846, cy + 58, blurb, 12, MUTED, 'start')
        s += f'<path d="M830 {cy + 43} C 790 {cy + 43}, 700 {316 + [1, 5, 9][i] * 33.3}, {115 + [1, 5, 9][i] * 33.3 + 14} 316" fill="none" stroke="{[VIOLET, GREEN, AMBER][i]}" stroke-width="1" stroke-dasharray="4 4" opacity="0.7"/>'
    s += text(980, 520, 'real heads do several jobs at once', 12, MUTED) + text(980, 540, 'and most have no name', 12, MUTED)
    return svg(s)

def s4b():
    s = text(575, 70, 'one head, walked', 14, MUTED, 'middle', 600, 'letter-spacing="0.14em"')
    c, xs = chips(NEG, 200, 120, BLUE); s += c
    keys = ['agent', 'agent', 'agent', 'helper', 'denies a nearby action', '']
    for (x, w), k in zip(xs, keys):
        if k: s += text(x + w / 2, 200 if 'denies' not in k else 224, k, 13, AMBER if 'denies' in k else MUTED, 'middle')
    s += text(200, 240, 'key: what each earlier word advertises', 13, MUTED, 'start')
    d = xs[5]; s += text(d[0] + d[1] / 2, 300, 'query: is this action denied?', 15, BLUE)
    n = xs[4]; s += f'<rect x="{n[0] - 6}" y="114" width="{n[1] + 12}" height="48" rx="9" fill="none" stroke="{AMBER}" stroke-width="2"/>' + text(n[0] + n[1] / 2, 350, 'match', 15, AMBER)
    s += text(575, 420, 'value: what not hands over, "mark the action as denied"', 15, AMBER)
    s += axes(420, 860, 240) + vec(420, 860, 170, -160, BLUE, 'dream') + vec(590, 700, 70, 40, AMBER, 'nudge from not', lo=(0, -26)) + vec(420, 860, 240, -120, INK, 'dream, denied', 2, lo=(0, 30))
    s += text(575, 1000, 'three lenses on the same arrow: query, key, value', 14, MUTED)
    return svg(s)

def s4c():
    s = ''
    c, xs = chips(NEG, 160, 300, BLUE); s += c
    cur = xs[5]; cols = [VIOLET, GREEN, AMBER]
    for hi, col in enumerate(cols):
        for j in range(5):
            x0, w0 = xs[j]; wt = [[0.05, 0.05, 0.1, 0.1, 0.9], [0.6, 0.6, 0.6, 0.1, 0.1], [0.2, 0.2, 0.3, 0.5, 0.2]][hi][j]
            s += f'<path d="M{cur[0] + cur[1] / 2} 300 C {cur[0] + cur[1] / 2} {180 - hi * 40}, {x0 + w0 / 2} {180 - hi * 40}, {x0 + w0 / 2} 300" fill="none" stroke="{col}" stroke-width="{1 + wt * 6:.1f}" opacity="{0.25 + wt * 0.7:.2f}"/>'
    for i, (n, col) in enumerate([('negation head', VIOLET), ('subject head', GREEN), ('a head with no name', AMBER)]):
        s += f'<rect x="{160 + i * 300}" y="420" width="14" height="14" fill="{col}"/>' + text(184 + i * 300, 432, n, 14, MUTED, 'start')
    # weights grid inset
    gx, gy, cs = 300, 560, 56
    for r in range(6):
        for c_ in range(6):
            v = 0 if c_ > r else (0.9 if (r == 5 and c_ == 4) else 0.15 + ((r * 7 + c_ * 3) % 5) * 0.08)
            s += f'<rect x="{gx + c_ * cs}" y="{gy + r * cs}" width="{cs - 2}" height="{cs - 2}" fill="{VIOLET}" opacity="{v:.2f}"/>'
        s += text(gx - 10, gy + r * cs + 34, NEG[r][0].strip(), 13, MUTED, 'end')
    s += text(gx + 3 * cs, gy + 6 * cs + 30, 'every pair at once; the empty upper half is the mask', 13, MUTED)
    return svg(s)

def s5a():
    s = block(120, 60, 910, 170, 'attention', '', VIOLET, op=0.3) + columns(170, 110, 810, 90, 12, col=VIOLET)
    s += block(120, 280, 910, 700, 'feed-forward', 'a bench of small rules', VIOLET)
    s += vec(160, 560, 150, -40, INK, 'dream, after attention', 2)
    for i in range(22):
        x = 180 + i * 38; st = {3: 1.0, 9: 0.5, 14: -0.4, 19: 0.25, 6: 0.12}.get(i, 0)
        s += f'<rect x="{x}" y="600" width="32" height="70" rx="3" fill="rgba(179,157,219,{0.08 + abs(st) * 0.5:.2f})" stroke="{VIOLET}" stroke-opacity="{0.35 + abs(st) * 0.65:.2f}"/>'
        if st: s += vec(x + 16, 690 if st > 0 else 750, 0, 60 * st, VIOLET, '', 1 + abs(st) * 2)
    s += f'<rect x="170" y="770" width="840" height="30" rx="4" fill="rgba(255,255,255,0.04)" stroke="{BORDER}"/>' + text(575, 790, 'the nudges that fired, added up', 13, MUTED)
    s += vec(820, 560, 180, -70, INK, 'dream, nudged', 2) + arrow(1000, 785, 1000, 520, VIOLET, 1.5)
    s += text(575, 930, 'thousands of small rules; each contributes more or less, and some pull the other way', 14, MUTED)
    return svg(s)

def s5b():
    s = text(575, 70, 'feed-forward', 14, MUTED, 'middle', 600, 'letter-spacing="0.14em"')
    s += f'<path d="M300 300 L300 780 L900 980 L900 100 Z" fill="rgba(179,157,219,0.08)" stroke="{VIOLET}" stroke-opacity="0.5"/>'
    for i in range(14): s += f'<line x1="310" y1="{330 + i * 32}" x2="890" y2="{130 + i * 58}" stroke="{VIOLET}" stroke-width="1.2" opacity="0.35"/>'
    s += text(300, 820, '768 numbers in', 14, MUTED) + text(900, 1020, 'thousands of small rules, each asks one question', 14, MUTED, 'end') + text(1050, 540, '768 out', 14, MUTED, 'start')
    s += text(575, 970, 'a temporary workbench: wider in the middle, back to the same point at the end', 14, MUTED)
    return svg(s)

def s5c():
    s = block(120, 80, 430, 440, 'attention', 'mixes words', VIOLET)
    c, xs = chips(NEG[:4], 150, 380, BLUE); s += c
    for i in range(3):
        for j in range(i + 1, 4): s += f'<path d="M{xs[j][0] + xs[j][1] / 2} 380 C {xs[j][0]} 300, {xs[i][0] + 40} 300, {xs[i][0] + xs[i][1] / 2} 380" fill="none" stroke="{VIOLET}" stroke-width="1.5" opacity="0.6"/>'
    s += block(600, 80, 430, 440, 'feed-forward', 'each word alone', VIOLET)
    for i, (w, _) in enumerate(NEG[:4]):
        x = 630 + i * 100; s += f'<rect x="{x}" y="180" width="80" height="150" rx="6" fill="rgba(179,157,219,0.08)" stroke="{VIOLET}" stroke-opacity="0.5"/>' + lines(x, 180, 80, 150, 5)
        c, _ = chip(x + 10, 380, w, BLUE, w=60); s += c + arrow(x + 40, 378, x + 40, 334, VIOLET, 1.5)
    s += text(575, 640, 'the same bench, applied to every word separately', 15, MUTED)
    return svg(s)

def s6a():
    s = block(120, 80, 560, 900, 'Transformer', 'twelve layers', VIOLET) + lines(150, 150, 500, 780, 12, lit=(0, 1, 2, 3, 4))
    for i, lab in enumerate(['grammar', 'phrases', 'meaning']): s += text(700, 220 + i * 300, lab, 14, MUTED, 'start')
    s += galaxy(900, 540, 400, 200, 0.8, 7, spin=False)
    pts = [(860, 600), (880, 575), (905, 560), (925, 552), (940, 548)]
    s += f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{INK}" stroke-width="1.5"/>'
    for x, y in pts: s += f'<circle cx="{x}" cy="{y}" r="3" fill="{INK}"/>'
    s += text(900, 760, 'dream, nudged five times', 13, MUTED)
    return svg(s)

def s6b():
    s = ''
    for r in range(12):
        y = 940 - r * 68; s += f'<rect x="200" y="{y}" width="750" height="50" rx="8" fill="{CARD}" stroke="{VIOLET}" stroke-opacity="{0.35 + r * 0.05}"/>' + text(215, y + 31, f'layer {r + 1}', 13, MUTED, 'start')
    for i, (w, _) in enumerate(NEG):
        x = 330 + i * 110; s += f'<line x1="{x}" y1="1000" x2="{x}" y2="150" stroke="{INK if i == 5 else MUTED}" stroke-width="{2 if i == 5 else 1}" opacity="{1 if i == 5 else 0.4}" marker-end="url(#ah)"/>' + text(x, 1030, w.strip(), 13, MUTED)
    for r, lab in [(0, 'dream'), (5, 'an action, denied'), (11, 'what androids are denied')]:
        y = 940 - r * 68 + 25; s += f'<circle cx="880" cy="{y}" r="6" fill="{INK}"/>' + text(960, y + 5, lab, 14, INK, 'start')
    return svg(s)

def s6c():
    rungs = ['dream', 'dream, a verb', 'an action that is denied', 'denied for androids', 'denied, with a hint of sleep', 'what the next word must follow']
    s = ''
    for i, r in enumerate(rungs):
        y = 200 + i * 112; s += f'<line x1="200" y1="{y}" x2="620" y2="{y}" stroke="{VIOLET}" stroke-width="2" opacity="{0.4 + i * 0.1}"/>' + text(200, y - 14, r, 17, INK, 'start', 500) + text(640, y + 5, f'layer {i * 2 + 1}', 13, MUTED, 'start')
    s += f'<line x1="200" y1="120" x2="200" y2="860" stroke="{VIOLET}" opacity="0.4"/><line x1="620" y1="120" x2="620" y2="860" stroke="{VIOLET}" opacity="0.4"/>'
    s += axes(820, 760, 200) + vec(820, 760, 90, -70, MUTED, '', 1.5) + vec(820, 760, 130, -100, MUTED, '', 1.5) + vec(820, 760, 160, -130, INK, '', 2) + text(900, 820, 'finer position, same space', 13, MUTED)
    return svg(s)

def s7a():
    s = block(80, 60, 1000, 960, 'Output', 'one token at a time', AMBER)
    c, _ = chips(SENT, 120, 140, BLUE); s += c
    c, _ = chip(900, 140, ' sheep', AMBER, fill='rgba(255,183,77,0.15)'); s += c
    s += vec(140, 420, 160, -110, INK, 'the last word, after twelve layers', 2)
    rows = [(4320, ' dream'), (15900, ' sheep'), ('...', ''), (37035, ' androids'), (3993, ' sleep'), ('...', '')]
    s += table(360, 330, rows, w=300, hi=(15900,), head='compare with every row')
    for i, sc in enumerate(['2.1', '8.4', '', '5.9', '4.2', '']): s += text(700, 350 + i * 30, sc, 14, INK if sc else MUTED, 'start', 400, 'font-family="ui-monospace, Menlo, monospace"')
    s += text(700, 310, 'logit', 13, MUTED, 'start', 600, 'letter-spacing="0.12em"')
    for i, (lab, h) in enumerate([(' sheep', 150), (' androids', 40), (' sleep', 18), (' dream', 8), ('...', 4)]): s += f'<rect x="{800 + i * 48}" y="{520 - h}" width="34" height="{h}" fill="{AMBER}" opacity="{0.9 - i * 0.15}"/>' + f'<text x="{817 + i * 48}" y="540" font-size="11" fill="{MUTED}" text-anchor="middle" transform="rotate(30 {817 + i * 48} 540)">{esc(lab.strip())}</text>'
    s += text(900, 300, 'softmax', 13, MUTED, 'middle', 600, 'letter-spacing="0.12em"')
    s += text(575, 700, 'draw one, weighted by the probabilities', 15, MUTED) + f'<circle cx="575" cy="760" r="26" fill="none" stroke="{AMBER}" stroke-width="2"/>' + text(575, 766, '?', 20, AMBER)
    s += arrow(575, 786, 575, 830, AMBER, 1.5)
    c, _ = chip(535, 840, ' sheep', AMBER); s += c + f'<path d="M620 858 L1000 858 L1000 180 L985 180" fill="none" stroke="{AMBER}" stroke-width="1.2" stroke-dasharray="5 5" marker-end="url(#ah-ffb74d)"/>' + text(1000, 890, 'append, run again', 13, MUTED, 'end')
    return svg(s)

def s7b():
    rows = [(15900, ' sheep'), (37035, ' androids'), (3993, ' sleep'), (4320, ' dream'), (286, ' of'), ('...', ''), (50256, '<|endoftext|>')]
    s = table(260, 200, rows, w=380, rh=40, hi=(15900,), head='the same vocabulary, now scored')
    for i, p in enumerate(['61%', '14%', '6%', '3%', '0.2%', '', '0.0%']): s += text(700, 227 + i * 40, p, 16, AMBER if i == 0 else MUTED, 'start', 600 if i == 0 else 400, 'font-family="ui-monospace, Menlo, monospace"')
    s += text(700, 180, 'probability', 13, MUTED, 'start', 600, 'letter-spacing="0.12em"')
    s += text(575, 620, 'a draw, not the top row every time', 15, MUTED)
    for i in range(10): s += f'<circle cx="{420 + i * 34}" cy="680" r="9" fill="{AMBER}" opacity="{1 if i < 6 else 0.25}"/>'
    s += text(575, 730, 'six times in ten the draw lands on sheep', 13, MUTED)
    s += text(575, 860, 'temperature: lower makes the top row dominate, higher spreads the draw', 13, MUTED)
    return svg(s)

def s7c():
    s = ''
    for p, (lab, toks, new) in enumerate([('pass 1: prefill, the whole prompt at once', SENT, 7), ('pass 2: decode, one new token, earlier work kept', SENT + [(' sheep', 0)], 1), ('pass 3: decode', SENT + [(' sheep', 0), ('?', 0)], 1)]):
        y = 120 + p * 320; s += text(120, y, lab, 14, MUTED, 'start')
        c, xs = chips(toks, 120, y + 20, BLUE); s += c
        for i, (x, w) in enumerate(xs):
            faint = i < len(toks) - new; s += f'<rect x="{x}" y="{y + 20}" width="{w}" height="36" rx="7" fill="{"rgba(10,10,15,0.6)" if faint else "none"}" stroke="none"/>'
        s += f'<rect x="120" y="{y + 90}" width="860" height="110" rx="10" fill="{CARD}" stroke="{VIOLET}" stroke-opacity="0.6"/>' + lines(120, y + 90, 860, 110, 4) + text(550, y + 150, 'transformer', 13, MUTED)
        if p > 0: s += text(120, y + 230, 'cache: what the earlier tokens already worked out', 12, MUTED, 'start')
        out = [' sheep', '?', '.'][p]; c, _ = chip(1000, y + 128, out, AMBER); s += c + arrow(980, y + 145, 998, y + 145, AMBER, 1.5)
    return svg(s)

def s8a():
    s = three_blocks(True, op=0.35)
    for x, y in [(320, 300), (560, 300), (300, 600), (700, 600), (330, 905)]: s += f'<circle cx="{x}" cy="{y}" r="7" fill="{GREEN}"/>'
    s += text(1000, 150, 'guess', 18, INK, 'middle', 600) + arrow(1000, 165, 1000, 230, GREEN) + text(1000, 260, 'check', 18, INK, 'middle', 600) + arrow(1000, 275, 1000, 340, GREEN) + text(1000, 370, 'nudge', 18, INK, 'middle', 600)
    s += f'<path d="M1030 380 C 1110 380, 1110 140, 1030 140" fill="none" stroke="{GREEN}" stroke-width="1.5" marker-end="url(#ah-66bb6a)"/>'
    s += text(1000, 440, 'green: the tables, heads, bench', 12, MUTED) + text(1000, 460, 'and readout that training adjusts', 12, MUTED)
    s += text(1000, 560, 'pass', 12, MUTED) + text(1000, 590, '1,203,448,117', 18, INK, 'middle', 600, 'font-family="ui-monospace, Menlo, monospace"')
    return svg(s)

def s8b():
    rnd = random.Random(9); s = text(300, 100, 'before training: random numbers', 14, MUTED) + text(850, 100, 'after: structure', 14, MUTED)
    for i in range(500): s += f'<circle cx="{120 + rnd.random() * 360:.0f}" cy="{200 + rnd.random() * 500:.0f}" r="1.6" fill="#dfe6ff" opacity="0.6"/>'
    s += galaxy(850, 450, 700, 260, 0.9, 4, spin=False) + arrow(500, 450, 650, 450, GREEN, 2)
    s += text(575, 880, 'training: guess the next token, check, nudge every number a little; trillions of times', 14, MUTED)
    s += text(575, 920, 'the galaxy of parameters is the shape the numbers settle into', 14, MUTED)
    return svg(s)

def s8c():
    s = text(330, 160, 'chosen before training', 16, INK, 'middle', 600) + text(820, 160, 'learned by training', 16, INK, 'middle', 600)
    s += f'<line x1="575" y1="130" x2="575" y2="900" stroke="{BORDER}"/>'
    for i, (k, v) in enumerate([('layers', '12'), ('heads per layer', '12'), ('vector width', '768'), ('vocabulary', '50,257'), ('context', '1,024')]):
        y = 240 + i * 80; s += text(180, y, k, 16, MUTED, 'start') + text(480, y, v, 16, INK, 'end', 500, 'font-family="ui-monospace, Menlo, monospace"')
    for i, (k, v) in enumerate([('token table', '38.6M'), ('position table', '0.8M'), ('attention heads', '28.3M'), ('feed-forward', '56.7M'), ('total', '124M numbers')]):
        y = 240 + i * 80; s += text(640, y, k, 16, MUTED, 'start') + text(1000, y, v, 16, INK if i < 4 else GREEN, 'end', 500 if i < 4 else 700, 'font-family="ui-monospace, Menlo, monospace"')
    s += text(330, 760, 'hyperparameters: a budget set by people', 13, MUTED) + text(820, 760, 'weights: set by guess, check, nudge', 13, MUTED)
    return svg(s)


def s1_final(lit=None, detail=None, layers=False):
    # Dave's spec, 10 Dec: three blocks, each holding its stages as boxes. No sample text, no flavour text, no output tokens yet.
    # lit=(block, box) highlights the stage being explained; the shape never changes.
    # detail={(block, box): 'heads'|'workbench'} draws a box's inside, with its label moved to the top.
    # layers=True shows the Transformer block as twelve stacked attention plus feed-forward rows.
    X, W = 170, 810
    detail = detail or {}
    def inside(kind, bx, y, bw, h, col):
        if kind == 'heads':
            return columns(bx + 14, y + 40, bw - 28, h - 52, 12, lit=tuple(range(12)), col=col)
        if kind == 'layers':
            return lines(bx + 14, y + 34, bw - 28, h - 40, 12, lit=tuple(range(12)), col=col)
        if kind == 'workbench':
            cx, top, bot = bx + bw / 2, y + 40, y + h - 12; nw, ww = bw * 0.18, bw * 0.8
            pts = f'{cx - nw / 2},{top} {cx + nw / 2},{top} {cx + ww / 2},{(top + bot) / 2 - 6} {cx + ww / 2},{(top + bot) / 2 + 6} {cx + nw / 2},{bot} {cx - nw / 2},{bot} {cx - ww / 2},{(top + bot) / 2 + 6} {cx - ww / 2},{(top + bot) / 2 - 6}'
            return (f'<polygon points="{pts}" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-width="1.2"/>'
                    + text(cx, top + 14, '768', 11, INK) + text(cx, (top + bot) / 2 + 4, '3,072', 11, INK) + text(cx, bot - 4, '768', 11, INK))
        return ''
    def row(y, h, boxes, col, bi):
        n = len(boxes); gap = 28; bw = (W - 60 - gap * (n - 1)) / n; out = ''
        for i, b in enumerate(boxes):
            bx = X + 30 + i * (bw + gap); lits = lit if isinstance(lit, list) else ([lit] if lit else []); on = (bi, i) in lits; dim = bool(lits) and not on
            kind = detail.get((bi, i))
            ly = y + 26 if kind else y + h / 2 + 6
            out += f'<rect x="{bx}" y="{y}" width="{bw}" height="{h}" rx="8" fill="{col if on else "rgba(255,255,255,0.03)"}" fill-opacity="{0.25 if on else 1}" stroke="{col}" stroke-opacity="{1 if on else (0.3 if dim else 0.55)}" stroke-width="{2 if on else 1}"/>' + text(bx + bw / 2, ly, b, 17, INK if not dim else MUTED, 'middle', 600 if on else 500)
            if kind: out += inside(kind, bx, y, bw, h, col)
            if i < n - 1: out += arrow(bx + bw + 4, y + h / 2, bx + bw + gap - 4, y + h / 2, col, 1.5, 0.8)
        return out
    def layer_rows():
        # twelve layers, each an attention part then a feed-forward part; bands of four mark early, middle, late
        out = text(X + 30 + 160, 452, 'Attention', 14, INK, 'middle', 600) + text(X + 30 + 340 + 160, 452, 'Feed-forward (MLP)', 14, INK, 'middle', 600)
        out += text(X + W - 12, 452, '', 1)
        for r in range(12):
            y = 462 + r * 14.5; band = r // 4
            for j, (bx, bw) in enumerate([(X + 30, 320), (X + 30 + 340, 320)]):
                out += f'<rect x="{bx}" y="{y}" width="{bw}" height="11" rx="2" fill="{VIOLET}" fill-opacity="{0.55 - band * 0.12:.2f}" stroke="{VIOLET}" stroke-opacity="0.8"/>'
            if r % 4 == 0: out += text(X + W - 14, y + 24, ['early', 'middle', 'late'][band], 12, MUTED, 'end')
            out += text(X + 22, y + 10, str(r + 1), 10, MUTED, 'end')
        return out
    s = block(X, 90, W, 250, 'Input', '', BLUE) + row(160, 130, ['Tokenisation', 'Embedding', 'Position embedding'], BLUE, 0)
    s += arrow(X + W / 2, 340, X + W / 2, 388)
    if layers:
        s += block(X, 390, W, 250, '', '', VIOLET) + text(X + 18, 420, 'Transformer', 20, INK, 'start', 600) + text(X + 160, 420, 'twelve layers', 14, MUTED, 'start') + layer_rows()
    else:
        s += block(X, 390, W, 250, 'Transformer', '', VIOLET) + row(460, 130, ['Attention', 'Feed-forward (MLP)'], VIOLET, 1)
    s += arrow(X + W / 2, 640, X + W / 2, 688)
    s += block(X, 690, W, 250, 'Output', '', AMBER) + row(760, 130, ['Unembedding', 'Softmax'], AMBER, 2)
    return svg(s, gal=True)


# ---------- storyline: one diagram, one block expanded per stage ----------
BLOCKS = [('Input', BLUE, ['Tokenisation', 'Embedding', 'Position embedding']),
          ('Transformer', VIOLET, ['Attention', 'Feed-forward (MLP)']),
          ('Output', AMBER, ['Unembedding', 'Softmax'])]
PROMPT = SENT  # Do androids dream of electric, seven GPT-2 tokens
DX, DW = 90, 970

def stage_diagram(expand, lit, inner, big=None):
    """Three blocks top to bottom. The expanded block shows its stage boxes, the lit box
    highlighted; the other two shrink to title bars. big=None fills the panel; a number keeps
    the expansion modest and centres the stack."""
    BAR, GAP = 64, 34
    full = 1030 - 50 - 2 * BAR - 2 * GAP
    big = big or full
    s, y = '', 50 + (full - big) / 2
    for i, (name, col, boxes) in enumerate(BLOCKS):
        if i != expand:
            s += f'<rect x="{DX}" y="{y}" width="{DW}" height="{BAR}" rx="12" fill="{CARD}" stroke="{col}" stroke-opacity="0.6" stroke-width="1.5"/>' + text(DX + 22, y + 40, name, 20, INK, 'start', 600)
            h = BAR
        else:
            h = big
            s += f'<rect x="{DX}" y="{y}" width="{DW}" height="{h}" rx="12" fill="{CARD}" stroke="{col}" stroke-width="1.5"/>' + text(DX + 22, y + 38, name, 22, INK, 'start', 600)
            n = len(boxes); g = 24; bw = (DW - 44 - g * (n - 1)) / n
            for j, b in enumerate(boxes):
                bx = DX + 22 + j * (bw + g); on = j == lit
                s += f'<rect x="{bx}" y="{y + 60}" width="{bw}" height="56" rx="8" fill="{col if on else "rgba(255,255,255,0.03)"}" fill-opacity="{0.22 if on else 1}" stroke="{col}" stroke-opacity="{1 if on else 0.35}"/>'
                s += text(bx + bw / 2, y + 94, b, 16, INK if on else MUTED, 'middle', 600 if on else 500)
                if j < n - 1: s += arrow(bx + bw + 3, y + 88, bx + bw + g - 3, y + 88, col, 1.2, 0.6)
            s += inner(DX + 22, y + 140, DW - 44, h - 160)
        if i < 2: s += arrow(DX + DW / 2, y + h + 2, DX + DW / 2, y + h + GAP - 2)
        y += h + GAP
    return svg(s, gal=True)

def mini_table(x, y, rows, w, rh, hi):
    s = ''
    for i, (rid, tok) in enumerate(rows):
        ry = y + i * rh; on = rid in hi
        s += f'<rect x="{x}" y="{ry}" width="{w}" height="{rh}" fill="{"rgba(66,165,245,0.18)" if on else "rgba(255,255,255,0.02)"}" stroke="{BORDER}" stroke-width="0.6"/>'
        if rid == '...': s += text(x + 56, ry + rh - 5, '...', 12, MUTED, 'end'); continue
        f = 'font-family="ui-monospace, Menlo, monospace"'
        s += text(x + 56, ry + rh - 5, str(rid), 12, INK if on else MUTED, 'end', 600 if on else 400, f)
        s += text(x + 74, ry + rh - 5, tok.replace(' ', '␣'), 12, INK if on else MUTED, 'start', 600 if on else 400, f)
    return s

def chips_centered(words, cx, y, col=BLUE, ids=False):
    widths = [max(44, 14 + len(w) * 11) for w, _ in words]; total = sum(widths) + 10 * (len(words) - 1)
    return chips(words, cx - total / 2, y, col, ids=ids)

def in_tokenisation(x, y, w, h):
    c, xs = chips_centered(PROMPT, x + w / 2, y, BLUE, ids=True)
    ids = sorted({i for _, i in PROMPT})
    rows = []
    for i in ids:
        for rid, tok in NB[i][1:4]:
            if not rows or rows[-1][0] != rid: rows.append((rid, tok))
        rows.append(('...', ''))
    rows.append((50256, '<|endoftext|>'))
    tx, ty, rh = x + w / 2 - 180, y + 110, 17
    s = c + mini_table(tx, ty, rows, 360, rh, set(ids))
    rowy = {r[0]: ty + k * rh + rh / 2 for k, r in enumerate(rows)}
    for (cx, cw), (_, i) in zip(xs, PROMPT):
        s += f'<path d="M{cx + cw / 2} {y + 62} C {cx + cw / 2} {y + 90}, {tx - 40} {rowy[i]}, {tx} {rowy[i]}" fill="none" stroke="{BLUE}" stroke-width="1" opacity="0.45"/>'
    return s

ARROWS = [(70, -150), (150, -120), (190, -70), (120, -170), (210, -30), (40, -190), (175, -150)]
def in_embedding(x, y, w, h):
    c, _ = chips_centered(PROMPT, x + w / 2, y, BLUE); s = c
    ox, oy = x + w / 2 - 120, y + h - 80
    s += axes(ox, oy, 380)
    for (word, _), (dx, dy) in zip(PROMPT, ARROWS):
        s += vec(ox, oy, dx * 1.6, dy * 2.2, BLUE, word.strip(), 2)
    return s

def in_position(x, y, w, h):
    c, xs = chips_centered(PROMPT, x + w / 2, y, BLUE); s = c
    for k, ((cx, cw), (word, _), (dx, dy)) in enumerate(zip(xs, PROMPT, ARROWS)):
        mx = cx + cw / 2 - 30; base = y + 200
        tdx, tdy = dx * 0.28, dy * 0.6; pdx, pdy = 18 - k * 6, -26 + (k % 3) * 12
        s += vec(mx, base, tdx, tdy, BLUE, '', 2)
        s += text(cx + cw / 2, base + 50, '+', 20, MUTED)
        s += vec(mx, base + 160, pdx, pdy, AMBER, '', 2) + text(cx + cw / 2, base + 195, f'position {k + 1}', 11, AMBER)
        s += text(cx + cw / 2, base + 240, '=', 20, MUTED)
        s += vec(mx, base + 400, tdx + pdx, tdy + pdy, INK, '', 2)
    s += text(x + 6, y + 160, 'token', 13, BLUE, 'start') + text(x + 6, y + 330, 'position', 13, AMBER, 'start') + text(x + 6, y + 560, 'input', 13, INK, 'start')
    return s

def in_attention(x, y, w, h):
    s = columns(x + 40, y + 10, w - 80, 300, 12, lit=())
    c, xs = chips_centered(PROMPT, x + w / 2, y + h - 70, BLUE); s += c
    last = xs[-1]; lx = last[0] + last[1] / 2
    for k, ((cx, cw), wt) in enumerate(zip(xs, [0.1, 0.5, 0.35, 0.45, 0.9, 0.15, 0.3])):
        tx = cx + cw / 2
        if k == len(xs) - 1:
            s += f'<path d="M{lx - 10} {y + h - 70} C {lx - 40} {y + h - 130}, {lx + 40} {y + h - 130}, {lx + 10} {y + h - 70}" fill="none" stroke="{VIOLET}" stroke-width="{1 + wt * 5:.1f}" opacity="{0.3 + wt * 0.6:.2f}"/>'
        else:
            top = y + h - 110 - abs(lx - tx) * 0.35
            s += f'<path d="M{lx} {y + h - 70} C {lx} {top}, {tx} {top}, {tx} {y + h - 70}" fill="none" stroke="{VIOLET}" stroke-width="{1 + wt * 5:.1f}" opacity="{0.3 + wt * 0.6:.2f}"/>'
    return s

def in_feedforward(x, y, w, h):
    s = f'<rect x="{x + 40}" y="{y + 10}" width="{w - 80}" height="300" rx="6" fill="rgba(179,157,219,0.06)" stroke="{VIOLET}" stroke-opacity="0.5"/>' + lines(x + 40, y + 10, w - 80, 300, 6)
    c, xs = chips_centered(PROMPT, x + w / 2, y + h - 70, BLUE); s += c
    for cx, cw in xs: s += arrow(cx + cw / 2, y + h - 74, cx + cw / 2, y + 316, VIOLET, 1.2, 0.7)
    return s

def in_layers(x, y, w, h):
    s = ''; n = 12; step = (h - 20) / n
    for i in range(n):
        ly = y + h - 10 - i * step; on = i < 4
        s += text(x + 6, ly + 4, f'layer {i + 1}', 12, INK if on else MUTED, 'start')
        s += f'<line x1="{x + 90}" y1="{ly}" x2="{x + w - 20}" y2="{ly}" stroke="{VIOLET}" stroke-width="{3 if on else 1.4}" opacity="{1 if on else 0.35}"/>'
    return s

def in_unembedding(x, y, w, h):
    rows = [(0, '!'), ('...', ''), (4320, ' dream'), ('...', ''), (14193, ' robots'), ('...', ''), (15900, ' sheep'), ('...', ''), (50256, '<|endoftext|>')]
    scores = ['-1.2', '', '2.1', '', '5.9', '', '8.4', '', '-3.0']
    tx, ty, rh = x + w / 2 - 120, y + 40, 34
    s = vec(x + 60, y + 240, 140, -80, INK, '', 2.5)
    for k, ((rid, tok), sc) in enumerate(zip(rows, scores)):
        ry = ty + k * rh; on = rid == 15900
        s += f'<rect x="{tx}" y="{ry}" width="300" height="{rh}" fill="{"rgba(255,183,77,0.16)" if on else "rgba(255,255,255,0.02)"}" stroke="{BORDER}" stroke-width="0.6"/>'
        f = 'font-family="ui-monospace, Menlo, monospace"'
        if rid == '...': s += text(tx + 60, ry + 22, '...', 13, MUTED, 'end'); continue
        s += text(tx + 60, ry + 22, str(rid), 13, MUTED, 'end', 400, f) + text(tx + 80, ry + 22, tok.replace(' ', '␣'), 13, INK if on else MUTED, 'start', 600 if on else 400, f)
        s += text(tx + 330, ry + 22, sc, 13, AMBER if on else MUTED, 'start', 600 if on else 400, f)
    return s

def in_softmax(x, y, w, h):
    s = ''; bars = [(' sheep', 300), (' robots', 80), (' dreams', 34), (' cars', 18), ('...', 8)]
    for k, (tok, bh) in enumerate(bars):
        bx = x + w / 2 - 260 + k * 110; by = y + 380
        s += f'<rect x="{bx}" y="{by - bh}" width="70" height="{bh}" fill="{AMBER}" opacity="{1 - k * 0.17:.2f}"/>' + text(bx + 35, by + 26, tok.replace(' ', '␣'), 14, INK if k == 0 else MUTED, 'middle', 600 if k == 0 else 400, 'font-family="ui-monospace, Menlo, monospace"')
    return s

def s_generation():
    s = ''; X = DX
    c, xs = chips(PROMPT, X + 60, 120, BLUE); s += c
    end = xs[-1][0] + xs[-1][1] + 10
    c2, _ = chip(end, 120, ' sheep', AMBER, fill='rgba(255,183,77,0.15)'); s += c2
    for i, (name, col, _) in enumerate(BLOCKS):
        y = 260 + i * 200
        s += f'<rect x="{X + 150}" y="{y}" width="{DW - 300}" height="120" rx="12" fill="{CARD}" stroke="{col}" stroke-width="1.5"/>' + text(X + DW / 2, y + 68, name, 22, INK, 'middle', 600)
        if i < 2: s += arrow(X + DW / 2, y + 122, X + DW / 2, y + 198)
    s += arrow(X + DW / 2, 200, X + DW / 2, 258)
    s += f'<path d="M{X + DW - 150} 780 L{X + DW - 40} 780 L{X + DW - 40} 138 L{end + 80} 138" fill="none" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="6 6" marker-end="url(#ah-ffb74d)"/>'
    return svg(s, gal=True)

def s_training():
    base = s1_final()
    dots = ''.join(f'<circle cx="{x}" cy="{y}" r="8" fill="{GREEN}"/>' for x, y in [(551, 170), (807, 170), (419, 470), (725, 470), (419, 770)])
    return base.replace('</svg>', dots + '</svg>')


# ---------- worked example on the left, quieter right side ----------
def vocab_example(default=4320):
    """Sentence chips plus a dictionary page for one token. Hovering a chip shows its rows."""
    chips_html = ''.join(f'<span class="tk{" on" if i == default else ""}" data-id="{i}">{esc(w).replace(" ", "&#9251;")}</span>' for w, i in PROMPT)
    data = {i: NB[i] for _, i in PROMPT}
    return (f'<div class="example"><div class="tks">{chips_html}</div><table class="vocab"></table>'
            f'<script type="application/json" class="vocab-data">{json.dumps(data)}</script></div>')

def in_tok_strip(x, y, w, h):
    c, _ = chips_centered(PROMPT, x + w / 2, y + (h - 60) / 2, BLUE, ids=True)
    return c

def in_embedding_v2(x, y, w, h):
    """Tokens shrink and fade; each token box holds its arrow, and the same arrows appear in space."""
    s = ''; n = len(PROMPT); bw = 96; g = (w - n * bw) / (n - 1); ox, oy = x + w / 2 - 40, y + h - 120
    s += axes(ox, oy, 260)
    for k, ((word, _), (dx, dy)) in enumerate(zip(PROMPT, ARROWS)):
        bx = x + k * (bw + g)
        s += f'<rect x="{bx}" y="{y}" width="{bw}" height="96" rx="8" fill="rgba(255,255,255,0.03)" stroke="{BLUE}" stroke-opacity="0.45"/>'
        s += text(bx + bw / 2, y + 20, word.replace(' ', '␣'), 12, MUTED, 'middle', 400, 'font-family="ui-monospace, Menlo, monospace" opacity="0.7"')
        s += vec(bx + bw / 2 - dx * 0.12, y + 80, dx * 0.24, dy * 0.26, BLUE, '', 2)
        s += f'<line x1="{bx + bw / 2}" y1="{y + 98}" x2="{ox + dx * 1.2}" y2="{oy + dy * 1.55}" stroke="{BLUE}" stroke-width="0.8" stroke-dasharray="3 5" opacity="0.35"/>'
        s += vec(ox, oy, dx * 1.2, dy * 1.55, BLUE, '', 2)
    return s

POS = [(26, -18), (-20, -24), (30, 10), (-28, 6), (14, 26), (-12, -30), (32, -6)]
def in_position_v2(x, y, w, h):
    """Each blue token arrow gets a small orange position arrow at its tip: the nudge."""
    s = ''; n = len(PROMPT); bw = 96; g = (w - n * bw) / (n - 1); ox, oy = x + w / 2 - 40, y + h - 120
    s += axes(ox, oy, 260)
    for k, ((word, _), (dx, dy), (px, py)) in enumerate(zip(PROMPT, ARROWS, POS)):
        bx = x + k * (bw + g)
        s += f'<rect x="{bx}" y="{y}" width="{bw}" height="96" rx="8" fill="rgba(255,255,255,0.03)" stroke="{BLUE}" stroke-opacity="0.45"/>'
        s += text(bx + bw / 2, y + 20, word.replace(' ', '␣'), 12, MUTED, 'middle', 400, 'font-family="ui-monospace, Menlo, monospace" opacity="0.7"')
        s += text(bx + bw - 8, y + 90, str(k + 1), 11, AMBER, 'end', 600)
        tx, ty = bx + bw / 2 - dx * 0.12, y + 80
        s += vec(tx, ty, dx * 0.24, dy * 0.26, BLUE, '', 2) + vec(tx + dx * 0.24, ty + dy * 0.26, px * 0.4, py * 0.4, AMBER, '', 1.5)
        ex, ey = ox + dx * 1.2, oy + dy * 1.55
        s += vec(ox, oy, dx * 1.2, dy * 1.55, BLUE, '', 2) + vec(ex, ey, px, py, AMBER, '', 2)
    return s


DEEP_AMBER = '#ef8a00'
def token_vectors(nudge=False):
    """Each token holds its arrow. With nudge, a small orange position arrow sits at the tip."""
    cells = ''
    for k, ((w, _), (dx, dy), (px, py)) in enumerate(zip(PROMPT, ARROWS, POS)):
        x0, y0, ax, ay = 37 - dx * 0.1, 54, dx * 0.2, dy * 0.2
        body = vec(x0, y0, ax, ay, BLUE, '', 2)
        if nudge: body += vec(x0 + ax, y0 + ay, px * 0.4, py * 0.4, DEEP_AMBER, '', 1.6)
        num = f'<span class="pos">{k + 1}</span>' if nudge else ''
        cells += f'<div class="tv"><span class="tw">{esc(w).replace(" ", "&#9251;")}</span><svg viewBox="0 0 74 64" width="100%" height="64">{DEFS}{body}</svg>{num}</div>'
    return f'<div class="example"><div class="tvs">{cells}</div></div>'


# ---------- worked examples for stages 5 to 11, drawn for the light left panel ----------
LV, LB, LA = '#7e57c2', '#1e88e5', '#ef8a00'   # violet, blue, amber dark enough for a light background

def left_chips_svg(words, y, extra='', h=150, hi=None):
    """Token chips as SVG for the left panel. Returns (svg markup, chip centres)."""
    x, out, centres = 0, '', []
    for k, w in enumerate(words):
        cw = 16 + len(w) * 10.5; on = hi is not None and k == hi
        out += f'<rect x="{x}" y="{y}" width="{cw}" height="32" rx="6" fill="{"rgba(255,183,77,.18)" if on else "rgba(66,165,245,.06)"}" stroke="{LA if on else LB}" stroke-width="1.5"/>'
        out += f'<text x="{x + cw / 2}" y="{y + 22}" font-size="16" fill="{"#a85d00" if on else "#1565c0"}" text-anchor="middle" font-family="ui-monospace, Menlo, monospace">{esc(w.replace(" ", chr(9251)))}</text>'
        centres.append(x + cw / 2); x += cw + 7
    return out, centres, x

def attention_example():
    words = [w for w, _ in PROMPT]
    chips_svg, cs, width = left_chips_svg(words, 110)
    last = cs[-1]; arcs = ''
    for k, (cx, wt) in enumerate(zip(cs, [0.1, 0.5, 0.35, 0.45, 0.9, 0.15, 0.3])):
        sw, op = 1 + wt * 4, 0.3 + wt * 0.65
        if k == len(cs) - 1:
            arcs += f'<path d="M{last - 8} 110 C {last - 30} 70, {last + 30} 70, {last + 8} 110" fill="none" stroke="{LV}" stroke-width="{sw:.1f}" opacity="{op:.2f}"/>'
        else:
            top = 100 - (last - cx) * 0.28
            arcs += f'<path d="M{last} 110 C {last} {top:.0f}, {cx} {top:.0f}, {cx} 110" fill="none" stroke="{LV}" stroke-width="{sw:.1f}" opacity="{op:.2f}"/>'
    return f'<div class="example"><svg viewBox="0 -10 {width} 160" width="100%">{arcs}{chips_svg}</svg></div>'

def nudge_cells(colour, label_fn=None, words=None, steps=None):
    """Token cells: blue arrow with a small coloured nudge at its tip."""
    cells = ''
    words = words or [w for w, _ in PROMPT]
    for k, w in enumerate(words):
        dx, dy = ARROWS[k % len(ARROWS)]; px, py = POS[(k + 3) % len(POS)]
        x0, y0, ax, ay = 37 - dx * 0.1, 54, dx * 0.2, dy * 0.2
        body = vec(x0, y0, ax, ay, BLUE, '', 2) + vec(x0 + ax, y0 + ay, px * 0.4, py * 0.4, colour, '', 1.6)
        cells += f'<div class="tv"><span class="tw">{esc(w).replace(" ", "&#9251;")}</span><svg viewBox="0 0 74 64" width="100%" height="64">{DEFS}{body}</svg></div>'
    return f'<div class="example"><div class="tvs">{cells}</div></div>'

def layers_example():
    """One token's arrow after successive layers, each adding a small nudge to the last."""
    dx, dy = ARROWS[-1]; base = (14, 58, dx * 0.16, dy * 0.16)
    nudges = [(12, -4), (4, -12), (12, 2), (2, -12), (10, -6)]
    cells = ''
    for n, label in [(0, 'layer 1'), (1, 'layer 2'), (2, 'layer 3'), (None, ''), (4, 'layer 12')]:
        if n is None:
            cells += '<div class="tv dots">...</div>'; continue
        x0, y0, ax, ay = base; body = vec(x0, y0, ax, ay, BLUE, '', 1.6); tx, ty = x0 + ax, y0 + ay
        for i in range(n + 1):
            nx, ny = nudges[i]; body += vec(tx, ty, nx, ny, LV, '', 1.4); tx += nx; ty += ny
        cells += f'<div class="tv"><span class="tw">{label}</span><svg viewBox="0 0 74 64" width="100%" height="64">{DEFS}{body}</svg></div>'
    return f'<div class="example"><p class="ex-label">&#9251;electric</p><div class="tvs">{cells}</div></div>'

def scores_example():
    rows = [(0, '!', '-1.2'), ('...', '', ''), (4320, ' dream', '2.1'), ('...', '', ''), (14193, ' robots', '5.9'), ('...', '', ''), (15900, ' sheep', '8.4'), ('...', '', ''), (50256, '<|endoftext|>', '-3.0')]
    tr = ''
    for rid, tok, sc in rows:
        on = rid == 15900
        tr += f'<tr{" class=on" if on else ""}><td class="id">{rid}</td><td>{esc(tok).replace(" ", "&#9251;")}</td><td class="sc">{sc}</td></tr>'
    return f'<div class="example"><table class="vocab scores">{tr}</table></div>'

def softmax_example():
    bars = [(' sheep', 100), (' robots', 27), (' dreams', 11), (' cars', 6), ('...', 3)]
    rows = ''.join(f'<div class="bar{" on" if i == 0 else ""}"><span class="bt">{esc(t).replace(" ", "&#9251;")}</span><span class="bf" style="width:{w * 3.4}px"></span></div>' for i, (t, w) in enumerate(bars))
    return f'<div class="example">{rows}</div>'

def generation_example():
    words = [w for w, _ in PROMPT]
    r1, _, w1 = left_chips_svg(words + [' sheep'], 26, hi=7)
    r2, _, w2 = left_chips_svg(words + [' sheep', '?'], 26, hi=8)
    return (f'<div class="example"><p class="ex-label">first pass, the whole prompt: prefill</p><svg viewBox="0 0 {w1} 70" width="{min(100, w1 / 6.2):.0f}%">{r1}</svg>'
            f'<p class="ex-label">next pass, one new token: decode</p><svg viewBox="0 0 {w2} 70" width="{min(100, w2 / 6.2):.0f}%">{r2}</svg></div>')

def weights_example():
    return ('<div class="example"><table class="vocab shape">'
            '<tr><td>chosen first</td><td></td></tr><tr><td class="k">layers</td><td class="sc">12</td></tr><tr><td class="k">heads per layer</td><td class="sc">12</td></tr><tr><td class="k">vector width</td><td class="sc">768</td></tr>'
            '<tr><td>learned in training</td><td></td></tr><tr class="on"><td class="k">weights</td><td class="sc">124 million</td></tr></table></div>')


def ladder_example():
    """One token built up across the stack, as we might build it by hand."""
    dx, dy = ARROWS[-1]; nudges = [(12, -4), (4, -12), (12, 2)]
    rungs = [('early layers', 'and + ro + ids make androids; electric is an adjective'),
             ('middle layers', 'dream of electric is about androids dreaming; robots, science fiction'),
             ('late layers', 'what comes next: sheep becomes likely')]
    rows = ''
    for k, (when, what) in enumerate(rungs):
        x0, y0, ax, ay = 10, 52, dx * 0.16, dy * 0.16; body = vec(x0, y0, ax, ay, BLUE, '', 1.6); tx, ty = x0 + ax, y0 + ay
        for i in range(k + 1):
            nx, ny = nudges[i]; body += vec(tx, ty, nx, ny, LV, '', 1.4); tx += nx; ty += ny
        rows += f'<div class="rung"><svg viewBox="0 0 74 64" width="74" height="64">{DEFS}{body}</svg><div><span class="when">{when}</span><span class="what">{esc(what)}</span></div></div>'
    return f'<div class="example"><p class="ex-label">&#9251;electric</p>{rows}</div>'

def softmax_cut_example():
    bars = [(' sheep', 100), (' robots', 27), (' dreams', 11), (' cars', 6), ('...', 3)]
    out = ''
    for i, (t, w) in enumerate(bars):
        out += f'<div class="bar{" on" if i == 0 else ""}{" cut" if i >= 3 else ""}"><span class="bt">{esc(t).replace(" ", "&#9251;")}</span><span class="bf" style="width:{w * 3.4}px"></span></div>'
        if i == 2: out += '<div class="cutline"><span>top-k / top-p cut here</span></div>'
    return f'<div class="example">{out}</div>'

TODO = '<p class="todo">Copy to write.</p>'

# ---------- stages ----------
STAGES = [
  ('Transformer Architecture', '<p>A large language model is a \'transformer\': it takes input and transforms it into output.</p><p>How it works and its architecture is complex, but we can break it down into a few key elements and go step by step.</p><p>The key stages are processing the input, transforming it, then incrementally creating output.</p>', [('', s1_final)]),
  ('Tokenisation', '<p>The model does not read words, it reads numbers.</p><p>A <b>tokeniser</b> cuts the text into pieces, called <b>tokens</b>, from a fixed list called the <b>vocabulary</b>. Each token is a row number in that list.</p><p>Common words are one token. Rarer ones are split: androids becomes three.</p>', [
     ('', lambda: s1_final((0, 0)), vocab_example())]),
  ('Embedding', '<p>Each token\'s row holds a list of numbers, called a <b>vector</b>.</p><p>Think of it as an arrow pointing into a space of meaning. Words used in similar ways point in similar directions.</p><p>The model has 768 directions. We draw three.</p>', [('', lambda: s1_final((0, 1)), token_vectors())]),
  ('Position embedding', '<p>Word order matters. "Do androids dream of electric sheep" and "Do sheep dream of electric androids" use the same tokens in a different order.</p><p>So each position in the sentence has its own vector too, and it is added to the token\'s vector. Same word, different place, slightly different arrow.</p>', [('', lambda: s1_final((0, 2)), token_vectors(True))]),
  ('Attention', '<p><b>Attention</b> lets each token look back at the tokens before it, and at itself, and pull in what matters.</p><p>It does this with <b>heads</b>, many side by side: twelve in GPT-2 small, far more in larger models. If we built it by hand we might make one head for negation, one for pronouns, one for what came next last time. Early layers would get blunt jobs like these, later layers subtler ones.</p><p>Training builds the heads instead. Most do jobs we cannot name.</p>', [('', lambda: s1_final((1, 0), {(1, 0): 'heads'}), attention_example())]),
  ('Feed-forward', '<p>Attention moved information between tokens. <b>Feed-forward</b> then works on each token on its own.</p><p>Inside, it widens the token\'s 768 numbers to 3,072, works on them, then narrows back to 768: a temporary workbench.</p><p>Built by hand, it would be a bench of rules: if the arrow looks like this, add that. Early layers would add simple things, like which word the pieces make. Later layers would add associations, like robots and science fiction. Much of the model\'s knowledge lives here.</p>', [('', lambda: s1_final((1, 1), {(1, 1): 'workbench'}), nudge_cells(LV))]),
  ('Layers', '<p>Attention then feed-forward is one <b>layer</b>. GPT-2 small stacks twelve, each with its own weights. The largest models have around a hundred.</p><p>Each layer nudges every token\'s arrow a little further, building on the last. Built by hand, early layers would piece words together, middle layers attach meaning, late layers settle what comes next.</p><p>Real models show this as a tendency, spread across the stack.</p>', [('', lambda: s1_final([(1, 0), (1, 1)], {(1, 0): 'layers', (1, 1): 'layers'}), ladder_example())]),
  ('Unembedding', '<p>After the last layer, the final token\'s arrow is compared with every token in the vocabulary.</p><p>Each gets a score, called a <b>logit</b>: how well it fits next.</p>', [('', lambda: s1_final((2, 0)), scores_example())]),
  ('Softmax', '<p><b>Softmax</b> turns the scores into probabilities that add up to one.</p><p><b>Temperature</b> is applied to the scores just before. Low makes the top token dominate. High spreads the chances.</p><p>The model then draws a token, weighted by the probabilities. <b>Top-k</b> and <b>top-p</b> first cut the long tail: keep the k most likely, or the fewest that add up to p, say 90%. These are settings for the draw, not part of the model. Here it picks sheep.</p>', [('', lambda: s1_final((2, 1)), softmax_cut_example())]),
  ('Generation', '<p>The chosen token is added to the text, and the whole process runs again for the next one. One token at a time.</p><p>The first pass reads the whole prompt at once, called <b>prefill</b>. Every pass after that handles one new token, called <b>decode</b>. That is why answers stream.</p>', [('', s1_final, generation_example())]),
  ('Where the weights come from', '<p>Every box marked green holds numbers learned in training: the <b>weights</b>.</p><p>Training shows the model text, checks how much probability it gave the real next token, and nudges every weight to do better. Trillions of times.</p><p>People choose the shape first: how many layers, how many heads, how wide.</p>', [('', s_training, weights_example())]),
]

sections = []
for si, (title, copy, alts) in enumerate(STAGES):
    key = f'{si + 1}-' + ''.join(ch if ch.isalnum() else '-' for ch in title.lower()).strip('-')[:40]
    for ai, alt in enumerate(alts):
        desc, fn = alt[0], alt[1]; extra = alt[2] if len(alt) > 2 else ''; theme = alt[3] if len(alt) > 3 else 'soft'
        L = 'ABC'[ai]
        grp = f' data-page="{key}" data-alt="{L}"' if len(alts) > 1 else ''
        cap = ''
        sections.append(f'''  <section class="slide {theme}" data-name="{key}-{L.lower()}"{grp}>
    <div class="left"><h2>{esc(title)}</h2><div class="copy">{copy}</div>{extra}{cap}</div>
    <div class="right">{fn()}</div>
  </section>''')

page = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Candidate visuals for each stage of Understanding Transformer Architecture. Left and right move through the stages, up and down compare candidates.">
  <title>Transformer Architecture: iterations</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; height: 100%; overflow: hidden; background: #0a0a0f; }}
    body {{ font-family: Inter, Arial, sans-serif; -webkit-font-smoothing: antialiased; }}
    .stage {{ position: absolute; width: 1920px; height: 1080px; transform-origin: top left; }}
    .slide {{ position: absolute; inset: 0; display: none; width: 1920px; height: 1080px; overflow: hidden; background: #fafafa; color: #111; }}
    .slide.active {{ display: grid; grid-template-columns: 40% 60%; }}
    .left {{ padding: 120px 90px 100px; display: flex; flex-direction: column; justify-content: center; }}
    .right {{ background: #0a0a0f; position: relative; overflow: hidden; }}
    .right svg {{ position: absolute; inset: 0; width: 100%; height: 100%; font-family: Inter, Arial, sans-serif; }}
    h2 {{ margin: 0 0 30px; font-size: 48px; font-weight: 700; line-height: 1.15; letter-spacing: -.02em; }}
    .copy {{ margin: 0 0 28px; font-size: 24px; line-height: 1.6; color: #444; }}
    .copy p {{ margin: 0 0 20px; }}
    .copy .todo {{ color: #aaa; font-style: italic; font-size: 20px; }}
    .example {{ margin: 6px 0 24px; }}
    .tks {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }}
    .tk {{ font-family: ui-monospace, Menlo, monospace; font-size: 19px; padding: 5px 10px; border-radius: 7px; border: 1.5px solid #42a5f5; color: #1565c0; background: rgba(66,165,245,.06); cursor: default; }}
    .tk.on {{ background: rgba(66,165,245,.2); }}
    .vocab {{ border-collapse: collapse; font-family: ui-monospace, Menlo, monospace; font-size: 19px; min-width: 360px; }}
    .vocab td {{ padding: 5px 14px; border-bottom: 1px solid rgba(128,128,140,.25); color: #888; }}
    .vocab td.id {{ text-align: right; width: 90px; }}
    .vocab tr.on td {{ color: #111; font-weight: 600; background: rgba(66,165,245,.14); }}
    .example .hint {{ font-size: 15px; color: #aaa; margin: 12px 0 0; }}
    .tvs {{ display: flex; gap: 6px; }}
    .tv {{ position: relative; display: flex; flex-direction: column; align-items: center; flex: 1 1 0; min-width: 0; padding: 6px 0 2px; border: 1.5px solid rgba(66,165,245,.5); border-radius: 8px; background: rgba(66,165,245,.04); }}
    .tv .tw {{ font-family: ui-monospace, Menlo, monospace; font-size: 12px; white-space: nowrap; color: #8a8fa0; }}
    .tv .pos {{ position: absolute; right: 6px; bottom: 3px; font-size: 12px; font-weight: 600; color: #ef8a00; }}
    .tv.dots {{ border: none; background: none; justify-content: center; color: #999; font-size: 20px; }}
    .ex-label {{ font-family: ui-monospace, Menlo, monospace; font-size: 15px; color: #888; margin: 0 0 8px; }}
    .example svg + .ex-label {{ margin-top: 18px; }}
    .vocab td.sc {{ text-align: right; padding-left: 28px; }}
    .vocab tr.on td.sc {{ color: #a85d00; }}
    .vocab.shape td {{ font-family: Inter, Arial, sans-serif; }}
    .vocab.shape td.k {{ padding-left: 28px; }}
    .bar {{ display: flex; align-items: center; gap: 14px; margin: 0 0 10px; }}
    .bar .bt {{ font-family: ui-monospace, Menlo, monospace; font-size: 17px; color: #888; width: 110px; text-align: right; }}
    .bar .bf {{ height: 22px; border-radius: 3px; background: #ffb74d; opacity: .6; }}
    .bar.on .bt {{ color: #a85d00; font-weight: 600; }} .bar.on .bf {{ opacity: 1; }}
    .rung {{ display: flex; align-items: center; gap: 14px; margin: 0 0 6px; }}
    .rung svg {{ flex: none; border: 1.5px solid rgba(66,165,245,.5); border-radius: 8px; background: rgba(66,165,245,.04); }}
    .rung .when {{ display: block; font-size: 15px; font-weight: 600; color: #555; }}
    .rung .what {{ display: block; font-size: 16px; color: #777; }}
    .bar.cut .bt, .bar.cut .bf {{ opacity: .3; }}
    .cutline {{ border-top: 2px dashed #ef8a00; margin: 4px 0 10px 124px; width: 340px; }}
    .cutline span {{ font-size: 13px; color: #ef8a00; }}
    .slide.soft .left {{ background: #ececef; }}
    .slide.soft .right {{ background: #16161d; }}
    .slide.dark .left {{ background: #16161d; color: #d6d6de; }}
    .slide.dark h2 {{ color: #f2f2f6; }}
    .slide.dark .copy {{ color: #b8b8c4; }} .slide.dark .copy b {{ color: #f2f2f6; }}
    .slide.dark .right {{ background: #0e0e14; border-left: 1px solid #24242e; }}
    .slide.dark .tk {{ color: #90caf9; }}
    .slide.dark .vocab tr.on td {{ color: #f2f2f6; }}
    .slide.light .right {{ background: #f1f1f4; }}
    .slide.light .right svg {{ filter: invert(1) hue-rotate(180deg); }}
    .copy b {{ color: #111; font-weight: 600; }}
    .copy a {{ color: #1565c0; }}
    .copy code {{ font-family: ui-monospace, Menlo, monospace; font-size: .9em; background: rgba(66,165,245,.12); color: #1565c0; padding: 0 .3em; border-radius: 4px; }}
    .desc {{ margin: 0; font-size: 16px; letter-spacing: .06em; text-transform: uppercase; color: #999; font-weight: 600; }}
    .galaxy {{ animation: drift 240s linear infinite; }}
    @keyframes drift {{ to {{ transform: rotate(360deg); }} }}
    @media (prefers-reduced-motion: reduce) {{ .galaxy {{ animation: none; }} }}
  </style>
</head>
<body>
<main class="stage">
{chr(10).join(sections)}
</main>
<script>
// hover a token on the left to show its page of the vocabulary
document.querySelectorAll('.vocab-data').forEach(function(d){{
  var ex = d.parentNode, data = JSON.parse(d.textContent), table = ex.querySelector('.vocab');
  function show(id){{
    var rows = data[id], html = '<tr><td class="id">...</td><td></td></tr>';
    rows.forEach(function(r){{ html += '<tr' + (r[0] == id ? ' class="on"' : '') + '><td class="id">' + r[0] + '</td><td>' + r[1].replace(/ /g, '\u2423') + '</td></tr>'; }});
    table.innerHTML = html + '<tr><td class="id">...</td><td></td></tr><tr><td class="id">50256</td><td>&lt;|endoftext|&gt;</td></tr>';
    ex.querySelectorAll('.tk').forEach(function(t){{ t.classList.toggle('on', t.dataset.id == id); }});
  }}
  ex.querySelectorAll('.tk').forEach(function(t){{ t.addEventListener('mouseenter', function(){{ show(t.dataset.id); }}); }});
  show(ex.querySelector('.tk.on').dataset.id);
}});
</script>
<script src="slides-navigation.js"></script>
<script src="slides-editor.js"></script>
</body>
</html>
'''
import re as _re
_n = [0]
def _uniq(m):
    _n[0] += 1; k = f's{_n[0]}'
    return m.group(0).replace('id="ah', f'id="{k}ah').replace('url(#ah', f'url(#{k}ah')
page = _re.sub(r'<svg\b.*?</svg>', _uniq, page, flags=_re.S)
open(OUT, 'w').write(page)
print('wrote', OUT, len(sections), 'sections')
