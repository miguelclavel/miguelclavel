# Builds the v2 GitHub profile: every block as a pure SVG (no foreignObject, no scripts),
# in four versions: desktop and phone, light and dark. Writes ../../assets/v2/*.svg and
# ../../README.md. The README switches files with <picture> media queries, so a phone gets
# a narrow layout with real text sizes instead of a shrunken desktop picture.
# Usage, from this folder: python3 build.py   (needs Pillow and the Inter font for measuring)
import base64, html, os, random
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, '../../assets/v2'))
README = os.path.normpath(os.path.join(HERE, '../../README.md'))
A = 'assets/v2/'
U = '?utm_source=github&utm_medium=profile'
os.makedirs(ASSETS, exist_ok=True)

# ---------- theme ----------
THEMES = {
    'dark': dict(text='#f5f5f7', muted='#a1a1a6', tile='#16181d', line='#2a2d33', empty='#161b22',
                 link='#2997ff', g=('#5B8DEF', '#3FB0E0', '#3DD68C')),
    'light': dict(text='#1d1d1f', muted='#6e6e73', tile='#f5f5f7', line='#d2d2d7', empty='#ebedf0',
                  link='#0066cc', g=('#1F5FD1', '#1A8BC4', '#2BB673')),
}
FONT = ("-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, Roboto, "
        "'Helvetica Neue', Arial, sans-serif")

# ---------- text measuring (Inter, plus a safety margin for other system fonts) ----------
_fonts = {}
def font(size, weight):
    key = (size, weight)
    if key not in _fonts:
        name = {400: 'Inter-Regular', 500: 'Inter-Medium', 600: 'Inter-SemiBold', 700: 'Inter-Bold'}[weight]
        _fonts[key] = ImageFont.truetype(f'/usr/share/fonts/opentype/inter/{name}.otf', size)
    return _fonts[key]

def width(s, size, weight=400):
    return font(size, weight).getlength(s) * 1.08

def wrap(s, size, weight, maxw):
    lines, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if width(t, size, weight) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def esc(s): return html.escape(s, quote=True)

def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(a, b))

def grad_at(g, t):
    return mix(g[0], g[1], t * 2) if t < .5 else mix(g[1], g[2], (t - .5) * 2)

# ---------- shared SVG pieces ----------
CSS = """
text{font-family:%(font)s}
.fade{opacity:0;animation:up .7s cubic-bezier(.2,.7,.2,1) forwards}
.on{opacity:0;animation:on .28s ease-out forwards}
.tw{animation:tw 7s ease-in-out infinite}
.draw{stroke-dasharray:var(--len);stroke-dashoffset:var(--len);animation:draw 1.1s ease-out forwards}
@keyframes up{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes on{0%%{opacity:0;transform:scale(.4)}70%%{opacity:1;transform:scale(1.15)}100%%{opacity:1;transform:none}}
@keyframes tw{0%%,80%%,100%%{opacity:0}88%%{opacity:.55}}
@keyframes draw{to{stroke-dashoffset:0}}
.on,.fade{transform-box:fill-box;transform-origin:center}
@media (prefers-reduced-motion:reduce){.fade,.on{animation:none;opacity:1}.tw{animation:none;opacity:0}.draw{animation:none;stroke-dashoffset:0}}
""" % dict(font=FONT)

def svg(w, h, body, th, extra_defs=''):
    g = THEMES[th]['g']
    # Phone art (400 wide) declares a 232px intrinsic width: it scales up crisply to the column,
    # and in-app webviews that ignore width="100%" still fit it on a 320px screen.
    iw, ih = (232, round(h * 232 / w)) if w == 400 else (w, h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{iw}" height="{ih}" viewBox="0 0 {w} {h}">'
            f'<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="0">'
            f'<stop offset="0" stop-color="{g[0]}"/><stop offset=".5" stop-color="{g[1]}"/>'
            f'<stop offset="1" stop-color="{g[2]}"/></linearGradient>{extra_defs}</defs>'
            f'<style>{CSS}</style>{body}</svg>')

def T(x, y, s, size, weight, fill, delay=None, anchor='start', cls=''):
    style = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ''
    c = ' class="%s"' % (cls or ('fade' if delay is not None else '')) if (cls or delay is not None) else ''
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{c}{style}>{esc(s)}</text>')

def write(name, content):
    with open(os.path.join(ASSETS, name), 'w') as f:
        f.write(content)

# ---------- pixel font (5 x 7) ----------
GLYPHS = {
    'M': ['10001', '11011', '10101', '10101', '10001', '10001', '10001'],
    'I': ['11111', '00100', '00100', '00100', '00100', '00100', '11111'],
    'G': ['01110', '10001', '10000', '10111', '10001', '10001', '01110'],
    'U': ['10001', '10001', '10001', '10001', '10001', '10001', '01110'],
    'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'],
    'L': ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
    'C': ['01110', '10001', '10000', '10000', '10000', '10001', '01110'],
    'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    'V': ['10001', '10001', '10001', '10001', '10001', '01010', '00100'],
    ' ': ['000'] * 7,
}

def pixel_cells(lines):
    """Returns the set of lit (col,row) cells and the (cols,rows) the words take up."""
    cells, rows = set(), 0
    widths = []
    for li, word in enumerate(lines):
        col = 0
        for ch in word:
            gl = GLYPHS[ch]
            for r, row in enumerate(gl):
                for c, v in enumerate(row):
                    if v == '1':
                        cells.add((col + c, li * 9 + r))
            col += len(gl[0]) + 1
        widths.append(col - 1)
    return cells, widths, len(lines) * 9 - 2

def contribution_name(th, lines, cols, cell, pad_rows=2, y0=0, seed=7):
    """A contribution-graph grid with the name lit up square by square."""
    t = THEMES[th]
    rnd = random.Random(seed)
    cells, widths, name_rows = pixel_cells(lines)
    rows = name_rows + pad_rows * 2
    sq = cell - 2
    out = []
    # offsets to centre each line in the grid
    lit = {}
    for li, w in enumerate(widths):
        off = (cols - w) // 2
        for (c, r) in cells:
            if li * 9 <= r < li * 9 + 7:
                lit[(c + off, r + pad_rows)] = True
    for r in range(rows):
        for c in range(cols):
            x, y = c * cell, y0 + r * cell
            out.append(f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" rx="2" fill="{t["empty"]}"/>')
    # a few empty squares that quietly light up and fade, like a living contribution graph
    for _ in range(int(cols * rows * .035)):
        c, r = rnd.randrange(cols), rnd.randrange(rows)
        if (c, r) in lit: continue
        col = grad_at(t['g'], c / cols)
        out.append(f'<rect class="tw" x="{c*cell}" y="{y0+r*cell}" width="{sq}" height="{sq}" rx="2" '
                   f'fill="{col}" opacity="0" style="animation-delay:{rnd.uniform(2.5, 9):.2f}s"/>')
    # the name: lights up column by column, with a little jitter so it reads square by square
    for (c, r) in sorted(lit):
        col = grad_at(t['g'], c / cols)
        level = rnd.choice([.72, .86, 1, 1])
        d = .35 + c * .028 + rnd.uniform(0, .18)
        out.append(f'<rect class="on" x="{c*cell}" y="{y0+r*cell}" width="{sq}" height="{sq}" rx="2" '
                   f'fill="{col}" fill-opacity="{level}" style="animation-delay:{d:.2f}s"/>')
    end = .35 + cols * .028 + .3
    return ''.join(out), rows * cell, end

# ---------- blocks ----------
def hero(th, phone):
    t = THEMES[th]
    W = 400 if phone else 880
    cell = 11
    cols = W // cell
    lines = ['MIGUEL', 'CLAVEL'] if phone else ['MIGUEL CLAVEL']
    grid, gh, end = contribution_name(th, lines, cols, cell)
    gx = (W - (cols * cell - 2)) / 2
    body = [f'<g transform="translate({gx:.1f},0)">{grid}</g>']
    y = gh + (44 if phone else 54)
    head_size = 30 if phone else 38
    for i, ln in enumerate(wrap('Complex products, made simple.', head_size, 700, W - 8)):
        body.append(T(0, y, ln, head_size, 700, 'url(#g)', end + i * .08))
        y += head_size * 1.18
    y += 6
    sub = ('Senior Product Designer at U.S. News & World Report. I design fintech, insurance and '
           'credit products used by more than 40 million people a year.')
    size = 17 if phone else 18
    for i, ln in enumerate(wrap(sub, size, 400, W - 8)):
        body.append(T(0, y, ln, size, 400, t['muted'], end + .2 + i * .06))
        y += size * 1.45
    H = int(y + 6)
    return svg(W, H, ''.join(body), th)

STATS = [
    ('40M+', 'people a year use the products I design'),
    ('23 → 19', 'form fields became tap-answered questions'),
    ('66 → 88', 'site audit score after the insurance hub rebuild'),
    ('40%', 'less time on research synthesis and prototyping'),
]

def stats(th, phone):
    t = THEMES[th]
    W = 400 if phone else 880
    per_row = 2 if phone else 4
    gap = 12
    cw = (W - gap * (per_row - 1)) / per_row
    big, small = (32, 15) if phone else (34, 15)
    body, rowh = [], 0
    cards = []
    for i, (num, label) in enumerate(STATS):
        ls = wrap(label, small, 400, cw - 32)
        h = 24 + big + 14 + len(ls) * small * 1.4 + 18
        cards.append((num, ls, h))
    rows = [cards[i:i + per_row] for i in range(0, len(cards), per_row)]
    y = 0
    k = 0
    for row in rows:
        rh = max(c[2] for c in row)
        for j, (num, ls, _) in enumerate(row):
            x = j * (cw + gap)
            d = .15 + k * .12
            body.append(f'<g class="fade" style="animation-delay:{d:.2f}s">'
                        f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{rh:.0f}" rx="16" fill="{t["tile"]}"/>'
                        f'<rect x="{x+16:.1f}" y="{y+16}" width="8" height="8" rx="2" fill="url(#g)"/>'
                        + T(f'{x+16:.1f}', y + 24 + big + 4, num, big, 700, t['text'])
                        + ''.join(T(f'{x+16:.1f}', f'{y + 24 + big + 14 + (n+1) * small * 1.4 - 4:.1f}', l, small, 400, t['muted'])
                                  for n, l in enumerate(ls))
                        + '</g>')
            k += 1
        y += rh + gap
    return svg(W, int(y - gap + 2), ''.join(body), th)

def header(th, phone, title, sub):
    t = THEMES[th]
    W = 400 if phone else 880
    body = []
    # a 3x3 pixel mark that builds itself
    for i in range(9):
        c, r = i % 3, i // 3
        body.append(f'<rect class="on" x="{c*9}" y="{14 + r*9}" width="7" height="7" rx="1.5" '
                    f'fill="{grad_at(t["g"], (c + r) / 4)}" style="animation-delay:{.1 + i*.05:.2f}s"/>')
    if phone:
        body.append(T(38, 36, title, 26, 700, t['text'], .35))
        body.append(T(0, 72, sub, 18, 500, t['muted'], .5))
        H = 84
    else:
        tw = width(title, 30, 700) / 1.08
        body.append(T(40, 38, title, 30, 700, t['text'], .35))
        body.append(T(int(40 + tw + 12), 38, sub, 30, 700, t['muted'], .5))
        H = 56
    body.append(f'<line x1="0" x2="{W}" y1="{H-2}" y2="{H-2}" stroke="url(#g)" stroke-width="2" '
                f'class="draw" style="--len:{W};animation-delay:.3s"/>')
    return svg(W, H, ''.join(body), th)

def card(th, phone, img, eyebrow, title, line, cta):
    t = THEMES[th]
    W = 400 if phone else 880
    b64 = base64.b64encode(open(os.path.join(HERE, 'img', img), 'rb').read()).decode()
    body = []
    if phone:
        iw, ih = W - 24, 170
        ix, iy = 12, 12
        tx, tw = 20, W - 40
        y = iy + ih + 32
    else:
        iw, ih = 256, 160
        ix, iy = 16, 16
        tx, tw = ix + iw + 28, W - (ix + iw + 28) - 24
        y = 50
    title_l = wrap(title, 22, 700, tw)
    line_l = wrap(line, 16, 400, tw)
    lines_y = []
    yy = y
    lines_y.append(('eb', yy)); yy += 32
    for l in title_l: lines_y.append(('ti', yy, l)); yy += 28
    yy += 2
    for l in line_l: lines_y.append(('li', yy, l)); yy += 23
    yy += 12
    lines_y.append(('cta', yy))
    H = max(int(yy + 26), iy * 2 + ih) if not phone else int(yy + 26)
    if not phone and H > iy * 2 + ih:
        pass
    clip = (f'<clipPath id="c"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="12"/></clipPath>')
    body.append(f'<g class="fade" style="animation-delay:.1s">'
                f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="{t["tile"]}" stroke="{t["line"]}"/>'
                f'<image x="{ix}" y="{iy}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid slice" '
                f'clip-path="url(#c)" href="data:image/jpeg;base64,{b64}"/></g>')
    # a gradient edge that draws itself around the card
    per = 2 * (W - 2 + H - 2)
    body.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="none" stroke="url(#g)" '
                f'stroke-width="2" stroke-opacity=".9" class="draw" style="--len:{per};animation-delay:.25s"/>')
    d = .35
    for item in lines_y:
        kind = item[0]
        if kind == 'eb':
            body.append(f'<rect class="on" x="{tx}" y="{item[1]-10}" width="9" height="9" rx="2" fill="url(#g)" style="animation-delay:{d:.2f}s"/>')
            body.append(T(tx + 17, item[1], eyebrow, 14, 500, t['muted'], d))
        elif kind == 'ti':
            body.append(T(tx, item[1], item[2], 22, 700, t['text'], d))
        elif kind == 'li':
            body.append(T(tx, item[1], item[2], 16, 400, t['muted'], d))
        else:
            body.append(T(tx, item[1], cta + ' ›', 16, 600, t['link'], d))
        d += .07
    return svg(W, H, ''.join(body), th, clip)

EXP = [
    ('2022 to now', 'U.S. News & World Report',
     'Senior Product Designer, FinTech: credit cards, insurance and loans. Before that, Enterprise Systems and 360 Reviews.'),
    ('2021 to 2022', 'Miami HEAT', 'Digital Experience Designer'),
    ('2019 to 2021', 'Empire Medical Training', 'Senior Graphic Designer, Digital Experience and Brand Strategy'),
    ('2014 to 2019', 'BLU Products', 'Graphic Designer, Product, Retail and Digital Experience'),
    ('Education', 'Florida Atlantic University', 'BFA in Graphic Design'),
]

def experience(th, phone):
    t = THEMES[th]
    W = 400 if phone else 880
    body, y = [], 8
    for i, (when, org, role) in enumerate(EXP):
        d = .1 + i * .12
        sq = f'<rect class="on" x="0" y="{y+4}" width="10" height="10" rx="2" fill="{grad_at(t["g"], i/4)}" style="animation-delay:{d:.2f}s"/>'
        body.append(sq)
        if phone:
            body.append(T(22, y + 14, when, 14, 500, t['muted'], d))
            yy = y + 40
            body.append(T(22, yy, org, 19, 700, t['text'], d + .05))
            for l in wrap(role, 16, 400, W - 30):
                yy += 24; body.append(T(22, yy, l, 16, 400, t['muted'], d + .1))
        else:
            body.append(T(22, y + 14, when, 15, 500, t['muted'], d))
            body.append(T(180, y + 14, org, 19, 700, t['text'], d + .05))
            yy = y + 14
            for l in wrap(role, 16, 400, W - 190):
                yy += 25; body.append(T(180, yy, l, 16, 400, t['muted'], d + .1))
        y = yy + 30
        if i < len(EXP) - 1:
            body.append(f'<line x1="5" x2="5" y1="{y-22}" y2="{y-2}" stroke="{t["line"]}" stroke-width="2"/>')
    return svg(W, int(y - 10), ''.join(body), th)

# ---------- content ----------
WORK = [  # Miami HEAT goes first: it is the featured case study.
    ('work-6', 'miami-heat-homepage', 'Miami HEAT · Content architecture', 'Miami HEAT Homepage',
     'HEAT.com relaunched, editorial and commerce on every gameday.'),
    ('work-1', 'auto-insurance-conversational-flow', 'U.S. News · Conversation design', 'Conversational Insurance Flow',
     '23 form fields became 19 questions you answer with a tap.'),
    ('work-2', 'insurance-landing-page', 'U.S. News · Conversion design', 'Insurance Landing Page',
     'A quote form first, and the site audit score went from 66 to 88.'),
    ('work-3', '360-homepage-redesign', 'U.S. News 360 Reviews · Product discovery', '360 Homepage Redesign',
     'Heatmaps turned a content directory into product discovery.'),
    ('work-4', 'comparison-system', 'U.S. News · Design systems', 'Comparison System',
     'One comparison pattern, from a wide desktop table to a phone.'),
    ('work-5', 'us-news-brand-guide', 'U.S. News · Brand systems', 'U.S. News Brand Guide',
     'A brand nobody owned, turned into a 54 page system.'),
]
MORE = [
    ('mindset-landing-page-strategy', 'Mindset Landing Page Strategy', 'three testable landing page directions and an experiment plan'),
    ('monthly-testing-review', 'Monthly Testing Review', 'experiment operations that turned isolated A/B tests into shared learning'),
    ('arena-rebrand-cms', 'Arena Rebrand and CMS Migration', 'a live arena site kept accurate through a full rebrand and CMS migration'),
    ('blu-products-launch-system', 'BLU Products Launch System', 'more than 20 phone launches, every channel running off one set of parts'),
    ('601-miami-website', '601 Miami Website', 'hospitality UX for a restaurant and private events venue'),
]
BUILT = [
    ('built-chat', 'https://chat.miguelclavel.com/' + U, 'chat.miguelclavel.com', 'A portfolio you can talk to',
     'Answers I wrote myself, never guessed. It matches 2,389 of 2,391 test questions.', 'Try it'),
    ('built-site', 'https://miguelclavel.com/' + U, 'miguelclavel.com', 'Case studies, one long scroll',
     'Rebuilt side by side with Claude, with every interaction written up.', 'Visit the site'),
]
KITS = [
    ('ai-ux-patterns', 'AI UX patterns', 'seven patterns for AI people can trust, each with a live demo'),
    ('claude-skills-for-designers', 'Claude skills for designers', 'ten Claude Code skills from my own process'),
    ('ux-research-skills', 'UX research skills', 'eighteen skills, one per research job'),
    ('ai-prompts-for-designers', 'AI prompts for designers', 'ten prompts, each with the checks to run'),
    ('product-design-playbook', 'Product design playbook', 'eight steps from a vague request to live, with free templates'),
    ('portfolio-chat-starter', 'Portfolio chat starter', 'a portfolio people can talk to, in one file'),
    ('interaction-recipes', 'Interaction recipes', 'twenty small interactions from my portfolios, each with the prompt to build your own'),
]

# ---------- write files ----------
def both(name, fn, *args):
    for th in THEMES:
        write(f'{name}-{th}.svg', fn(th, False, *args))
        write(f'{name}-phone-{th}.svg', fn(th, True, *args))

both('hero', hero)
both('stats', stats)
both('h-work', header, 'Selected work.', 'Case studies.')
both('h-built', header, 'Built with Claude Code.', 'From idea to live.')
both('h-ai', header, 'Designing with AI.', 'Free kits and skills.')
both('h-exp', header, 'Experience.', 'Ten years in design.')
both('exp', experience)
for key, slug, eb, title, line in WORK:
    both(key, card, key + '.jpg', eb, title, line, 'Read the case study')
for key, url, eb, title, line, cta in BUILT:
    both(key, card, key + '.jpg', eb, title, line, cta)

# ---------- README ----------
def pic(name, alt):
    a = esc(alt)
    return (f'<picture>'
            # No space after the colon in the phone query: GitHub's themed-picture rewrites any source
            # whose media holds "prefers-color-scheme: dark" with a space, which would serve the
            # phone art on desktop too (found in PR #1).
            f'<source media="(max-width: 600px) and (prefers-color-scheme:dark)" srcset="{A}{name}-phone-dark.svg">'
            f'<source media="(max-width: 600px)" srcset="{A}{name}-phone-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="{A}{name}-dark.svg">'
            f'<img src="{A}{name}-light.svg" width="100%" alt="{a}"></picture>')

def link(url, inner): return f'<a href="{url}">{inner}</a>'

def btn(name, alt):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/profile/{name}-dark.webp">'
            f'<img src="assets/profile/{name}-light.webp" height="58" alt="{alt}"></picture>')

parts = []
parts.append(pic('hero', 'Miguel Clavel, spelled out in squares like a GitHub contribution graph. Complex products, made simple. '
                 'Senior Product Designer at U.S. News & World Report. I design fintech, insurance and credit products '
                 'used by more than 40 million people a year.'))
parts.append('<p align="center">' + link('https://chat.miguelclavel.com/' + U, btn('btn-chat', 'Ask my portfolio'))
             + link('https://miguelclavel.com/' + U, btn('btn-portfolio', 'View my portfolio')) + '</p>')
parts.append('<p align="center"><a href="https://chat.miguelclavel.com/' + U + '">chat.miguelclavel.com</a> &nbsp;·&nbsp; '
             '<a href="https://www.linkedin.com/in/miguelclavel/">LinkedIn</a> &nbsp;·&nbsp; '
             '<a href="https://miguelclavel.com/assets/Miguel-Clavel-Senior-Product-Designer-Resume-2026.pdf">Resume (PDF)</a> &nbsp;·&nbsp; '
             '<a href="https://miguelclavel.github.io/">Live demos</a> &nbsp;·&nbsp; '
             '<a href="mailto:hello@miguelclavel.com">hello@miguelclavel.com</a></p>')
parts.append(pic('stats', '40M+ people a year use the products I design. 23 form fields became 19 tap-answered questions. '
                 'Site audit score from 66 to 88 after the insurance hub rebuild. 40% less time on research synthesis and prototyping.'))
parts.append(pic('h-work', 'Selected work. Case studies.'))
parts.append('\n\n'.join(link(f'https://miguelclavel.com/work/{slug}{U}', pic(key, f'{title}. {eb}. {line} Read the case study.'))
                         for key, slug, eb, title, line in WORK))
parts.append('<details>\n<summary><b>More case studies</b></summary>\n\n' + '\n'.join(
    f'- [{t}](https://miguelclavel.com/work/{s}{U}): {d}.' for s, t, d in MORE) + '\n\n</details>')
parts.append(pic('h-built', 'Built with Claude Code. From idea to live.'))
parts.append('\n\n'.join(link(url, pic(key, f'{eb}. {title}. {line} {cta}.')) for key, url, eb, title, line, cta in BUILT))
parts.append('How they were built: [chat-portfolio](https://github.com/miguelclavel/chat-portfolio) and its '
             '[build log](https://github.com/miguelclavel/chat-portfolio/blob/main/BUILD-LOG.md) · '
             '[what broke at launch on miguelclavel.com](https://github.com/miguelclavel/miguelclavel.com)')
parts.append(pic('h-ai', 'Designing with AI. Free kits and skills.'))
parts.append('\n'.join(f'- **[{t}](https://github.com/miguelclavel/{r})**: {d}.' for r, t, d in KITS))
parts.append('[Find any of my 28 skills by job](https://github.com/miguelclavel/claude-skills-for-designers/blob/main/SKILLS.md). '
             'They install in Claude Code in two commands:\n\n```\n/plugin marketplace add miguelclavel/claude-skills-for-designers\n'
             '/plugin install claude-skills-for-designers@miguelclavel\n```')
parts.append(pic('h-exp', 'Experience. Ten years in design.'))
parts.append(pic('exp', 'Experience. ' + ' '.join(f'{w}, {o}, {r.rstrip(".")}.' for w, o, r in EXP)))
parts.append('---\n\n<sub>More in the <a href="https://github.com/miguelclavel/miguelclavel/wiki">wiki</a>: every case study, '
             'how I work with AI, and the interaction prompts. Work is shown for portfolio purposes and was produced during my '
             'employment with the companies named. Confidential material has been omitted or altered.</sub>')
with open(README, 'w') as f:
    f.write('\n\n'.join(parts) + '\n')
print('wrote', len(os.listdir(ASSETS)), 'files')
