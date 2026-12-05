#!/usr/bin/env python3
# ---
# template: build-script
# version: 0.1.0
# summary: Builds the Echo One website page sketches (Echo Billing, custom software) from their markdown copy sources into self-contained HTML styled after echo1solutions.com, with embedded fonts and logo.
# created: 2026-12-04
# last_updated: 2026-12-04
# maintainer: rowan-anicca
# ---
"""Usage: python3 261204-echo-billing.build.py [--self-check]

Reads drafts/261204-echo-billing.md and drafts/261204-echo1-high-compliance.md and writes the .html
beside each. Layout rules, read from the markdown structure:
  # H1                      eyebrow above the hero title (the product name)
  first ## H2 + paragraph   hero title and subtitle; [Request Information] becomes the button
  list right after hero     the icon strip
  a ## with ### children    numbered dark cards
  a ## named in DARK        navy band (compliance proof)
  last ##                   closing call-to-action band
"""
import base64, html, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WS = Path.home() / 'ai-workspace'
BRAND = WS / 'team-lib/context/entities/companies/echo1/brand/assets'
FONTS = HERE / '261204-echo-billing-assets'  # Roboto (Apache 2.0) and Montserrat (OFL) variable fonts, latin subset

PAGES = [
    ('261204-echo-billing', 'Echo Billing | Echo One', 'Echo Billing product page for echo1solutions.com (draft sketch)'),
    ('261204-echo1-high-compliance', 'Custom Software | Echo One', 'Custom software for regulated organizations, page for echo1solutions.com (draft sketch)'),
]
DARK = ('Compliance and Security', 'Echo One in Production')

ICONS = {  # simple line icons, Echo Crimson strokes
    'claims': '<path d="M14 6h16l8 8v28H14z" /><path d="M30 6v8h8" /><path d="M19 24h14M19 30h14M19 36h9" />',
    'invoice': '<rect x="10" y="8" width="28" height="34" rx="2" /><path d="M16 16h16M16 23h16M16 30h10" /><circle cx="33" cy="36" r="6" fill="#DEFF00" />',
    'payment': '<rect x="6" y="13" width="36" height="24" rx="3" /><path d="M6 20h36" /><path d="M12 30h8" /><circle cx="35" cy="30" r="3" fill="#DEFF00" />',
    'audit': '<path d="M24 5l15 6v11c0 10-6 17-15 21C15 39 9 32 9 22V11z" /><path d="M17 23l5 5 9-10" />',
}
ICON_ORDER = ['claims', 'invoice', 'payment', 'audit']


def b64(p):
    return base64.b64encode(Path(p).read_bytes()).decode()


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return t


def parse(md):
    md = re.sub(r'^---\n.*?\n---\n', '', md, flags=re.S)
    md = re.sub(r'<!--.*?-->', '', md, flags=re.S)
    blocks, cur = [], None
    for raw in md.splitlines():
        ln = raw.rstrip()
        if not ln.strip():
            cur = None
            continue
        m = re.match(r'^(#{1,3})\s+(.*)$', ln)
        if m:
            blocks.append(('h%d' % len(m.group(1)), m.group(2)))
            cur = None
        elif ln.startswith('- '):
            if not (cur and cur[0] == 'ul'):
                cur = ['ul', []]
                blocks.append(cur)
            cur[1].append(ln[2:])
        elif ln.strip() == '[Request Information]':
            blocks.append(('cta', 'Request Information'))
            cur = None
        else:
            if cur and cur[0] == 'p':
                cur[1] += ' ' + ln.strip()
            else:
                cur = ['p', ln.strip()]
                blocks.append(cur)
    return blocks


def sections(blocks):
    """Split into eyebrow, hero and a list of H2 sections, each a list of child blocks."""
    eyebrow = next(b[1] for b in blocks if b[0] == 'h1')
    secs = []
    for b in blocks:
        if b[0] == 'h2':
            secs.append({'title': b[1], 'body': []})
        elif secs and b[0] != 'h1':
            secs[-1]['body'].append(b)
    return eyebrow, secs


def ul(items, cls='bullets'):
    return f'<ul class="{cls}">' + ''.join(f'<li>{inline(i)}</li>' for i in items) + '</ul>'


def body_html(body):
    out = []
    for b in body:
        if b[0] == 'p':
            out.append(f'<p>{inline(b[1])}</p>')
        elif b[0] == 'ul':
            out.append(ul(b[1]))
        elif b[0] == 'cta':
            out.append('<a class="btn" href="#contact">Request Information</a>')
    return ''.join(out)


def render(stem, title, card_desc):
    md = (HERE / f'{stem}.md').read_text()
    eyebrow, secs = sections(parse(md))
    hero, rest = secs[0], secs[1:]
    strip = None
    if rest and len(rest[0]['body']) == 0:
        pass
    hero_body = [b for b in hero['body'] if b[0] != 'ul']
    lists = [b for b in hero['body'] if b[0] == 'ul']
    if lists:
        strip = lists[0][1]

    parts = []
    parts.append(f'''<header class="top"><div class="wrap"><img class="logo" alt="Echo One" src="data:image/png;base64,{b64(BRAND / 'echo1-logo-chr.png')}"></div></header>''')
    sub = ''.join(f'<p class="sub">{inline(b[1])}</p>' for b in hero_body if b[0] == 'p')
    btn = '<a class="btn" href="#contact">Request Information</a>' if any(b[0] == 'cta' for b in hero_body) else ''
    parts.append(f'<section class="hero"><div class="wrap"><div class="eyebrow">{inline(eyebrow)}</div><h1>{inline(hero["title"])}</h1>{sub}{btn}</div></section>')
    if strip:
        cells = ''.join(
            f'<div class="feat"><svg viewBox="0 0 48 48" aria-hidden="true">{ICONS[ICON_ORDER[i % 4]]}</svg><div>{inline(t)}</div></div>'
            for i, t in enumerate(strip))
        parts.append(f'<section class="strip"><div class="wrap feats">{cells}</div></section>')

    alt = False
    for i, s in enumerate(rest):
        last = i == len(rest) - 1
        h3s = [b for b in s['body'] if b[0] == 'h3']
        if last:
            parts.append(f'<section class="closing" id="contact"><div class="wrap"><h2>{inline(s["title"])}</h2>{body_html(s["body"])}</div></section>')
        elif h3s:
            # numbered cards: each h3 owns the blocks after it
            cards, cur = [], None
            intro = []
            for b in s['body']:
                if b[0] == 'h3':
                    cur = {'t': b[1], 'b': []}
                    cards.append(cur)
                elif cur:
                    cur['b'].append(b)
                else:
                    intro.append(b)
            ch = ''
            for c in cards:
                m = re.match(r'^(\d+)\.\s+(.*)$', c['t'])
                num, t = (m.group(1), m.group(2)) if m else ('', c['t'])
                ch += f'<div class="card"><div class="num">{num}</div><h3>{inline(t)}</h3>{body_html(c["b"])}</div>'
            parts.append(f'<section class="band"><div class="wrap"><h2 class="center">{inline(s["title"])}</h2></div></section>'
                         f'<section class="cards-sec"><div class="wrap">{body_html(intro)}<div class="cards">{ch}</div></div></section>')
        elif s['title'] in DARK:
            parts.append(f'<section class="dark"><div class="wrap two"><div class="mark" aria-hidden="true"><img alt="" src="data:image/png;base64,{b64(BRAND / "echo1-icon-wht.png")}"></div><div><h2>{inline(s["title"])}</h2>{body_html(s["body"])}</div></div></section>')
        else:
            alt = not alt
            parts.append(f'<section class="plain{" gray" if alt else ""}"><div class="wrap narrow"><h2>{inline(s["title"])}</h2>{body_html(s["body"])}</div></section>')

    parts.append('<footer><div class="wrap"><img class="logo" alt="Echo One" src="data:image/png;base64,'
                 + b64(BRAND / 'echo1-logo-wht.png') + '"><div class="legal">© 2026 by Echo One Inc</div></div></footer>')

    font_css = (f"@font-face{{font-family:'Montserrat';font-weight:700 800;font-display:swap;src:url(data:font/woff2;base64,{b64(FONTS / 'Montserrat-800.woff2')}) format('woff2')}}"
                f"@font-face{{font-family:'Roboto';font-weight:400 700;font-display:swap;src:url(data:font/woff2;base64,{b64(FONTS / 'Roboto-400.woff2')}) format('woff2')}}")
    doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="prez-date" content="2026-12-04">
<meta name="prez-topic" content="Echo One website">
<meta name="prez-summary" content="{html.escape(card_desc)}">
<style>{font_css}{CSS}</style></head>
<body>
<div class="draftbar">Draft sketch for the Echo One website (echo1solutions.com) · copy and layout for review · Dec 4, 2026</div>
{''.join(parts)}
</body></html>
'''
    (HERE / f'{stem}.html').write_text(doc)
    return HERE / f'{stem}.html'


CSS = '''
:root{--crimson:#2F6869;--crimson-l:#459A9C;--crimson-d:#183536;--navy:#003865;--navy-d:#0C1A22;--ink:#1A2230;--volt:#DEFF00;--text:#303030;--muted:#5C5C5C;--line:#DAD9D9;--soft:#F5F5F5;--pale:#E8F4F4}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Roboto,Arial,sans-serif;color:var(--text);background:#fff;line-height:1.6;font-size:17px}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}
.narrow{max-width:820px}
h1,h2,h3{font-family:Roboto,Arial,sans-serif;font-weight:700;line-height:1.15}
h2{color:var(--crimson);font-size:34px;margin-bottom:18px}
h2.center{text-align:center;color:#fff;font-size:38px}
p{margin:0 0 14px}
.draftbar{background:var(--volt);color:#1A2230;font:600 13px/1.4 Roboto,Arial,sans-serif;text-align:center;padding:6px 12px}
.top{background:#fff;border-bottom:1px solid var(--line)}
.top .wrap{height:58px;display:flex;align-items:center}
.logo{height:22px;width:auto;display:block}
.hero{background:linear-gradient(35deg,var(--crimson-d) 0%,#173B64 60%,var(--navy-d) 100%);color:#fff;padding:92px 0 96px;position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;right:-120px;top:-80px;width:520px;height:520px;border-radius:50%;border:64px solid rgba(222,255,0,.10)}
.eyebrow{font-family:Montserrat,Arial,sans-serif;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--volt);font-size:14px;margin-bottom:14px}
.hero h1{font-size:50px;max-width:760px;margin-bottom:16px}
.hero .sub{font-size:19px;max-width:640px;color:#E3EEF0;margin-bottom:26px}
.btn{display:inline-block;background:var(--volt);color:#1A2230;font:700 15px Montserrat,Arial,sans-serif;padding:11px 26px;border-radius:4px;text-decoration:none}
.btn:hover{background:#EBE730}
.strip{padding:44px 0;border-bottom:1px solid var(--line)}
.feats{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;text-align:center}
.feat svg{width:58px;height:58px;fill:none;stroke:var(--crimson);stroke-width:2.4;stroke-linejoin:round;stroke-linecap:round;margin-bottom:10px}
.feat div{color:var(--crimson);font-weight:700;font-size:17px}
.plain{padding:72px 0}
.plain.gray{background:var(--soft)}
.plain p{font-size:18px}
.bullets{list-style:none;margin:6px 0 10px}
.bullets li{position:relative;padding-left:26px;margin:9px 0}
.bullets li:before{content:"";position:absolute;left:0;top:.55em;width:12px;height:12px;background:var(--volt);border:2px solid var(--crimson);border-radius:2px}
.band{background:var(--ink);padding:56px 0}
.cards-sec{padding:56px 0 76px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:36px}
.card{background:var(--ink);color:#E6ECEF;padding:52px 26px 26px;border-radius:4px;position:relative}
.card .num{position:absolute;top:-30px;left:50%;transform:translateX(-50%);width:60px;height:60px;border-radius:50%;background:#4A5260;color:#fff;font:700 26px/60px Roboto,Arial,sans-serif;text-align:center;border:4px solid #fff}
.card h3{color:#fff;font-size:20px;text-align:center;margin-bottom:12px}
.card p{font-size:15.5px;line-height:1.6}
.dark{background:var(--navy);color:#E6ECEF;padding:76px 0}
.dark .two{display:grid;grid-template-columns:260px 1fr;gap:56px;align-items:start}
.dark h2{color:#fff}
.dark p{font-size:18px}
.dark .bullets li:before{border-color:#fff}
.mark{background:var(--crimson);aspect-ratio:1;display:flex;align-items:center;justify-content:center;box-shadow:14px 14px 0 var(--volt)}
.mark img{width:46%;height:auto}
.closing{background:linear-gradient(160deg,#20242C,#171A20);color:#fff;text-align:center;padding:92px 0}
.closing h2{color:#fff;font-size:40px;margin-bottom:28px}
footer{background:linear-gradient(90deg,var(--navy-d),var(--crimson));color:#C9D6DA;padding:44px 0}
footer .wrap{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}
footer .logo{height:30px}
.legal{font-size:13px}
@media (max-width:860px){
 .feats{grid-template-columns:repeat(2,1fr)}
 .cards{grid-template-columns:1fr;gap:44px}
 .dark .two{grid-template-columns:1fr;gap:28px}
 .mark{max-width:180px}
 .hero{padding:64px 0 70px}
 .hero h1{font-size:36px}
 h2,h2.center,.closing h2{font-size:28px}
}
'''


def self_check():
    b = parse('---\nx: 1\n---\n<!-- c -->\n# P\n\n## Hero\n\nSub line.\n\n[Request Information]\n\n- A\n- B\n\n## S\n\n### 1. One\n\nBody.\n\n## End\n\n[Request Information]\n')
    e, s = sections(b)
    assert e == 'P' and [x['title'] for x in s] == ['Hero', 'S', 'End'], s
    assert ('cta', 'Request Information') in s[0]['body'] and ['ul', ['A', 'B']] in s[0]['body']
    assert s[1]['body'][0] == ('h3', '1. One')
    assert inline('**HIPAA**: x & y') == '<strong>HIPAA</strong>: x &amp; y'
    print('self-check ok')


if __name__ == '__main__':
    if '--self-check' in sys.argv:
        self_check()
        sys.exit(0)
    for stem, title, desc in PAGES:
        print('wrote', render(stem, title, desc))
