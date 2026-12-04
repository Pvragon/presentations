#!/usr/bin/env python3
# ---
# template: page-builder
# version: 0.1.4
# summary: "Builds the draft prez page for Jaime's mono-black full-table drain Commander deck: section 1 the five commander finalists with every paper printing (images embedded), section 2 the hub-and-spoke strategy with card counts. Sections 3-4 are placeholders."
# created: 2026-12-03
# last_updated: 2026-12-04
# maintainer: rowan-anicca
# ---
"""Usage: python3 drafts/261203-mono-black-drain.build.py [--self-check]

Inputs: the Scryfall printings captured for the five commanders (PRINTINGS below, image URLs included).
Images are cached in CACHE (downloaded from Scryfall on a miss) and embedded as data URIs, so the page
is self-contained. Counts in section 2 come from the 2026-12-03 Deckwright card-store passes recorded in
projects/deckwright/runtime/.tmp/261203-mono-black-drain/ (strategy_table.py, lifegain.json,
classified.json); they are copied here as constants with their source named.
"""
import base64
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "261203-mono-black-drain.html"
CACHE = Path.home() / "ai-workspace/projects/deckwright/runtime/.tmp/261203-mono-black-drain/scryfall/img"
PRINTINGS_JSON = CACHE.parent / "printings.json"
DATA_JSON = HERE / "261203-mono-black-drain.data.json"
UA = {"User-Agent": "DeckwrightPageBuilder/1.0", "Accept": "*/*"}

ORDER = ["The Speed Demon", "Erebos, God of the Dead", "Nazar, the Velvet Fang"]
EXCLUDED_JSON = HERE / "261203-mono-black-drain.excluded.json"
FEATURED = {"The Speed Demon": ("dft", "339"), "Erebos, God of the Dead": ("sld", "74"),
            "The Frightful Four": ("msc", "349"), "Nazar, the Velvet Fang": ("j25", "43"),
            "Tivash, Gloom Summoner": ("c21", "372")}

NOTES = {
    "The Speed Demon": {
        "gives": "About 24 cards over 12 turns",
        "detail": "Draws 4 a turn once your speed is 4. With a Raceway land or another Start your engines! card down early and a drain each turn, speed reaches 4 by turn 4, so he draws 4 the turn he lands (21 cards if speed only starts with him). Speed is yours, not the card's, so it survives his removal.",
        "needs": "A drain on each of your turns", "looks": "The biggest threat at the table",
    },
    "Erebos, God of the Dead": {
        "gives": "About 11 cards over 12 turns (8 to 14)",
        "detail": "{1}{B} and 2 life per card, at instant speed, as often as you can pay. Indestructible and usually not a creature, so destroy effects and creature wipes miss him. Opponents can't gain life. A god-headed sibling to the Purphoros deck.",
        "needs": "Spare mana and life", "looks": "An enchantment",
    },
    "The Frightful Four": {
        "gives": "27 to 40 life lost across the table",
        "detail": "Each opponent loses life equal to the mana value of their first noncreature spell each turn, on every player's turn, even if the spell is countered. Taxes the tutor, stax piece or combo spell you would otherwise need to answer. Gives you no cards and no life.",
        "needs": "Nothing from the 99", "looks": "A vanilla 4/4",
    },
    "Nazar, the Velvet Fang": {
        "gives": "About 18 cards over 12 turns",
        "detail": "Every life-gain event adds a feeding counter, however much life it gains. When he attacks, remove three to draw 3. The draw is an attack trigger, so blockers don't stop it. Excellent with the hub, a plain 3/3 without it.",
        "needs": "Three life-gain events a round", "looks": "A plain vampire",
    },
    "Tivash, Gloom Summoner": {
        "gives": "About 6 flying Demons over 12 turns",
        "detail": "At your end step, if you gained life, pay that much life for an X/X flying Demon. Your life ends where it started and you gain a big flier each turn. Builds a board rather than drawing cards.",
        "needs": "Life gain on your turn", "looks": "A lifelink 4/4, until the Demons arrive",
    },
}

# (name, status, reason). Status "99" = kept as a possible card in the 99.
EXCLUDED = [
    ("The Frightful Four", "99", "Moved to the 99. Taxes opponents' noncreature spells but gives no cards or life."),
    ("K'rrik, Son of Yawgmoth", "99", "Too popular. In the 99 for cost compression: 2 life for each {B} lands heavy-black pieces together. Does not pay X or generic costs."),
    ("Kokusho, the Evening Star", "99", "Better in the 99, even with recursion."),
    ("Moseo, Vein's New Dean", "99", "Weaker as a commander: one Pest, and recursion needs a stocked graveyard."),
    ("Tivash, Gloom Summoner", "out", "Makes Demon tokens rather than cards, and black has no Demon typal support for drain."),
    ("Savanti Romero, Time's Exile", "out", "Weaker than the finalists."),
    ("Doctor Doom, Unrivaled", "out", "Value pick, not shortlisted."),
    ("Vilis, Broker of Blood", "out", "Value pick at 8 mana, not shortlisted."),
    ("Gonti, Night Minister", "out", "Too dependent on luck."),
    ("Tergrid, God of Fright // Tergrid's Lantern", "out", "Too dependent on luck; a Game Changer."),
    ("Ayara, First of Locthwain", "out", "Cut after the value-versus-strategy comparison."),
    ("Seizan, Perverter of Truth", "out", "Hands opponents 36 cards to your 8."),
    ("Syr Konrad, the Grim", "out", "Damage, not drain; leans on deaths and mill."),
    ("Vito, Thorn of the Dusk Rose", "out", "Too obvious, a common commander."),
    ("Sheoldred, the Apocalypse", "out", "Too popular, too obvious."),
    ("Shredder, Shadow Master", "out", "No Teenage Mutant Ninja Turtles card."),
    ("Crossbones, Malicious Mercenary", "out", "Villain build-around means Marvel."),
    ("Madame Null, Power Broker", "out", "Not wanted."),
    ("Burakos, Party Leader", "out", "Party build-around."),
    ("Whiplash, Vengeful Engineer", "out", "Not an Equipment deck."),
    ("Black Widow, Daring Operative", "out", "Needs creature cards in the graveyard."),
    ("Fandaniel, Telophoroi Ascian", "out", "Leans on spells."),
    ("Ob Nixilis, Unshackled", "out", "Build-around on opponents searching."),
    ("The Destined Black Mage", "out", "Casting-spells engine."),
    ("Radioactive Man", "out", "Halves only one player."),
    ("Tinybones, Trinket Thief", "out", "Discard plan."),
]

CUT = [
    ("K'rrik, Son of Yawgmoth", "popular; kept as a possible 99 card for cost compression (2 life for each {B} lets Exquisite Blood, a converter and Bloodletter land in one turn; he does not pay X or generic costs)"),
    ("Savanti Romero, Time's Exile", "weaker than the finalists"),
    ("Gonti, Night Minister", "too dependent on luck"),
    ("Tergrid, God of Fright", "too dependent on luck"),
    ("Ayara, First of Locthwain", "cut after the value-versus-strategy comparison"),
    ("Seizan, Perverter of Truth", "hands opponents 36 cards to your 8"),
    ("Syr Konrad, the Grim", "damage, not drain; leans on deaths and mill"),
    ("Vito, Thorn of the Dusk Rose", "too obvious, a common commander"),
    ("Sheoldred, the Apocalypse", "too popular, too obvious"),
    ("Shredder, Shadow Master", "no Teenage Mutant Ninja Turtles card"),
    ("Crossbones, Malicious Mercenary", "no Marvel build-around"),
    ("Moseo, Vein's New Dean", "weaker; possible 99 card"),
    ("Madame Null, Burakos, Whiplash, Black Widow, Fandaniel, Kokusho, Ob Nixilis, Tinybones", "each needs a theme we are not building (party, Equipment, graveyard creatures, spells, searching, discard) or belongs in the 99"),
]


def esc(s):
    return html.escape(s, quote=True)


def pip(sym):
    """One mana symbol: black pips dark, Phyrexian black as a wider dark pill, the rest grey."""
    if sym == "B":
        return '<i class="pip pb">B</i>'
    if sym in ("B/P", "P/B"):
        return '<i class="pip pb wide" title="Phyrexian black: B or 2 life">B/P</i>'
    return f'<i class="pip{" wide" if len(sym) > 1 else ""}">{esc(sym)}</i>'


def pips(cost):
    return "".join(pip(sym) for sym in re.findall(r"\{([^}]+)\}", cost or ""))


def text_with_pips(t):
    parts = []
    for line in (t or "").split("\n"):
        line = esc(line)
        line = re.sub(r"\{([^}]+)\}", lambda m: pip(m.group(1)), line)
        parts.append(f"<p>{line}</p>")
    return "".join(parts)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def image(url, fname):
    p = CACHE / fname
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r:
            p.write_bytes(r.read())
        time.sleep(0.12)
    data = p.read_bytes()
    assert data[:3] == b"\xff\xd8\xff", f"not a JPEG: {fname}"
    return "data:image/jpeg;base64," + base64.b64encode(data).decode()


def load_printings():
    """Return {name: [printing dicts]} for paper printings, oldest first; saves a committed copy."""
    if PRINTINGS_JSON.exists():
        raw = json.loads(PRINTINGS_JSON.read_text())
        keep = {}
        for n in ORDER:
            rows = []
            for c in raw[n]:
                if "paper" not in c.get("games", []):
                    continue
                iu = c.get("image_uris") or (c.get("card_faces") or [{}])[0].get("image_uris")
                rows.append({k: c.get(k) for k in ("set", "set_name", "collector_number", "released_at", "artist",
                                                   "illustration_id", "frame_effects", "border_color", "full_art",
                                                   "promo", "set_type", "mana_cost", "type_line", "oracle_text",
                                                   "power", "toughness", "prices", "finishes")}
                            | {"normal": iu["normal"], "art_crop": iu["art_crop"],
                               "uri": (c.get("scryfall_uri") or "").split("?")[0]})
            keep[n] = rows
        DATA_JSON.write_text(json.dumps(keep, indent=1))
    return json.loads(DATA_JSON.read_text())


PRICE_DATE = "2026-12-04"


def price_text(p):
    """Scryfall prices (TCGplayer market, USD) for one printing, by finish."""
    pr = p.get("prices") or {}
    fin = p.get("finishes") or []
    bits = []
    for key, label, finish in (("usd", "", "nonfoil"), ("usd_foil", "foil ", "foil"), ("usd_etched", "etched ", "etched")):
        if pr.get(key):
            bits.append(f"{label}${pr[key]}")
        elif finish in fin:
            bits.append(f"{label}no price".strip())
    return " · ".join(bits) or "no price"


def cheapest(prints):
    vals = [float(v) for p in prints for k, v in (p.get("prices") or {}).items() if k in ("usd", "usd_foil", "usd_etched") and v]
    return f"${min(vals):.2f}" if vals else "no price"


def large(normal_url):
    """Scryfall's larger scan of the same printing, loaded only when a reader opens the viewer."""
    return normal_url.replace("/normal/", "/large/")


def variant(p):
    fx = set(p.get("frame_effects") or [])
    bits = []
    if p.get("border_color") == "borderless":
        bits.append("borderless")
    if "showcase" in fx:
        bits.append("showcase")
    if "extendedart" in fx:
        bits.append("extended art")
    if p.get("set_type") == "memorabilia" or p["set"].startswith("a"):
        bits.append("art series card")
    if p.get("promo"):
        bits.append("promo")
    if p.get("border_color") == "yellow":
        bits.append("gold border")
    if "inverted" in fx and not bits:
        bits.append("alternate frame")
    return ", ".join(bits) or "regular"


def commander_block(rank, name, prints):
    base = prints[-1] if not prints[0].get("oracle_text") else prints[0]
    for p in prints:
        if p.get("oracle_text"):
            base = p
            break
    fset, fnum = FEATURED[name]
    feat = next(p for p in prints if p["set"] == fset and p["collector_number"] == fnum)
    fbase = f"{slug(name)}-{feat['set']}-{slug(feat['collector_number'])}"
    n = NOTES[name]
    arts = len({p.get("illustration_id") for p in prints})
    gallery = []
    for p in prints:
        b = f"{slug(name)}-{p['set']}-{slug(p['collector_number'])}"
        gallery.append(
            f'<figure class="print"><img class="zoom" tabindex="0" role="button" data-large="{esc(large(p["normal"]))}" src="{image(p["normal"], b + "-normal.jpg")}" '
            f'alt="{esc(name)}, {esc(p["set_name"])} {esc(p["collector_number"])}">'
            f'<figcaption><b>{esc(p["set_name"])}</b> #{esc(p["collector_number"])}<br>'
            f'{esc(p["released_at"])} · {esc(variant(p))}<br><span class="price">{esc(price_text(p))}</span><br><span>Art: {esc(p.get("artist") or "")}</span></figcaption></figure>')
    pt = f'{base.get("power")}/{base.get("toughness")}' if base.get("power") else ""
    return f"""
<article class="cmdr" id="{slug(name)}">
  <div class="cmdr-art zoom" tabindex="0" role="button" aria-label="{esc(name)}: view the art" data-large="{esc(feat['art_crop'])}" style="background-image:url('{image(feat['art_crop'], fbase + '-artcrop.jpg')}')"><span class="rank">{rank}</span></div>
  <div class="cmdr-main">
    <figure class="cmdr-card"><img class="zoom" tabindex="0" role="button" data-large="{esc(large(feat['normal']))}" src="{image(feat['normal'], fbase + '-normal.jpg')}" alt="{esc(name)}, featured printing"><figcaption>Featured: {esc(feat['set_name'])} #{esc(feat['collector_number'])}, {esc(variant(feat))}, art by {esc(feat.get('artist') or '')}. {esc(price_text(feat))}. Cheapest printing {esc(cheapest(prints))}.</figcaption></figure>
    <div class="cmdr-info">
      <h3>{esc(name)} <span class="cost">{pips(base.get('mana_cost'))}</span></h3>
      <p class="type">{esc(base.get('type_line') or '')}{(' · ' + pt) if pt else ''}</p>
      <div class="oracle">{text_with_pips(base.get('oracle_text'))}</div>
      <dl class="facts">
        <div><dt>Gives</dt><dd>{esc(n['gives'])}</dd></div>
        <div><dt>Needs</dt><dd>{esc(n['needs'])}</dd></div>
        <div><dt>Looks like</dt><dd>{esc(n['looks'])}</dd></div>
      </dl>
      <p class="detail">{text_with_pips(n['detail'])}</p>
    </div>
  </div>
  <details class="prints" open><summary>{len(prints)} paper printing{'s' if len(prints) != 1 else ''} · {arts} unique art{'s' if arts != 1 else ''}</summary><div class="gallery">{''.join(gallery)}</div></details>
</article>"""


HUB_SVG = """
<svg class="hubsvg" viewBox="0 0 760 470" role="img" aria-label="Hub and spoke: the life-gain hub in the centre, three spokes feeding it, recursion as an optional substitute, amplifiers and finishers around them">
  <g class="spoke-lines">
    <line x1="380" y1="235" x2="150" y2="95"/><line x1="380" y1="235" x2="610" y2="95"/>
    <line x1="380" y1="235" x2="380" y2="420"/><line class="opt" x1="380" y1="235" x2="120" y2="370"/>
  </g>
  <circle class="hub" cx="380" cy="235" r="96"/>
  <text class="hub-t" x="380" y="215" text-anchor="middle">Life-gain hub</text>
  <text class="hub-s" x="380" y="243" text-anchor="middle">about 12 cards</text>
  <text class="hub-s" x="380" y="265" text-anchor="middle">7 converters</text>
  <text class="hub-s" x="380" y="285" text-anchor="middle">2 loop pieces</text>
  <g class="spoke"><rect x="40" y="55" width="220" height="80" rx="10"/><text x="150" y="88" text-anchor="middle" class="sp-t">Creatures entering</text><text x="150" y="114" text-anchor="middle" class="sp-s">42 drain cards · 24 gain life</text></g>
  <g class="spoke"><rect x="500" y="55" width="220" height="80" rx="10"/><text x="610" y="88" text-anchor="middle" class="sp-t">Attacking</text><text x="610" y="114" text-anchor="middle" class="sp-s">37 drain cards · 13 gain life</text></g>
  <g class="spoke"><rect x="270" y="385" width="220" height="80" rx="10"/><text x="380" y="418" text-anchor="middle" class="sp-t">Every-turn clocks</text><text x="380" y="444" text-anchor="middle" class="sp-s">32 drain cards · 13 gain life</text></g>
  <g class="spoke opt"><rect x="20" y="330" width="200" height="80" rx="10"/><text x="120" y="363" text-anchor="middle" class="sp-t">Recursion (option)</text><text x="120" y="389" text-anchor="middle" class="sp-s">46 cards · 24 gain life</text></g>
  <g class="ring"><rect x="530" y="292" width="215" height="62" rx="10"/><text x="637" y="317" text-anchor="middle" class="sp-t">Amplifiers</text><text x="637" y="340" text-anchor="middle" class="sp-s">4 echo and doubling cards</text></g>
  <g class="ring"><rect x="530" y="368" width="215" height="62" rx="10"/><text x="637" y="393" text-anchor="middle" class="sp-t">Finishers</text><text x="637" y="416" text-anchor="middle" class="sp-s">loop, halve-echo, X drain</text></g>
</svg>"""


def strategy_section():
    rows = [
        ("Creatures entering", "42", "24", "Spoke", "Gray Merchant of Asphodel, Malakir Bloodwitch, Pactdoll Terror, Grim Guardian"),
        ("Attacking", "37", "13", "Spoke", "Sanctum Seeker, Within Range, Throne of the God-Pharaoh"),
        ("Every-turn clocks", "32", "13", "Possible third spoke", "Subversion, Palace Siege, Dogged Pursuit"),
        ("Recursion (graveyard churn)", "46", "24", "Substitute spoke", "re-buys the best entering drainers"),
        ("Extort group", "5", "5", "Only casting payoffs kept", "Thrull Parasite, Basilica Screecher, Crypt Ghast, Syndicate Enforcer, Pontiff of Blight"),
        ("Draw-drain", "4 (+3)", "2", "Amplifier slots", "Psychosis Crawler, Gixian Puppeteer, Raven Eagle, Kami of Jealous Thirst"),
    ]
    trs = "".join(f"<tr><td>{esc(a)}</td><td class='num'>{esc(b)}</td><td class='num'>{esc(c)}</td><td>{esc(d)}</td><td class='ex'>{esc(e)}</td></tr>" for a, b, c, d, e in rows)
    return f"""
<section aria-labelledby="strat-h">
  <h2 id="strat-h"><span class="sn">3</span> Strategy: one hub, two or three spokes</h2>
  <p class="lede2">Drain each opponent in small amounts every turn so nobody feels singled out, stop anyone locking the game or winning outright, then end it in one surprising turn. Be the threat without looking like the threat.</p>
  {HUB_SVG}
  <div class="two">
    <div class="box"><span class="eyebrow">Hub · about 12 cards</span><h3>Life gain turns into table drain</h3>
      <p>Most black drain already says "and you gain that much life." The converters turn each of those gains into a second drain on the whole table, and two loop pieces turn it into a win.</p>
      <ul>
        <li><b>7 converters</b> make every opponent lose life when you gain: Marauding Blight-Priest, Starscape Cleric, Epicure of Blood, South Wind Avatar, Defiling Daemogoth, Gollum, Obsessed Stalker, Leech Collector.</li>
        <li><b>2 loop pieces</b> give life back when opponents lose it: Exquisite Blood, Bloodthirsty Conqueror. Either one with any converter is a two-card loop that kills the table; Commander Spellbook lists 9 mono-black pairs for each.</li>
        <li><b>747 mono-black cards gain life</b>, 477 of them repeatedly: 123 repeatable drain-and-gain cards, 113 lifelink creatures, 81 that give lifelink, 35 Food makers.</li>
      </ul>
      <p class="note">Converters count gain events, not points: gaining 4 at once still drains each opponent 1. The deck wants many small gains.</p></div>
    <div class="box"><span class="eyebrow">Spokes · smaller packages</span><h3>Engines that feed the hub</h3>
      <p>Each spoke's drain cards trigger on their own, and the ones that also gain life set off the hub for a second drain. Spokes share few cards, so the overlap that matters is life gain.</p>
      <ul>
        <li><b>Creatures entering</b> and <b>attacking</b> share one creature base: bodies drain when they enter and again when they swing.</li>
        <li><b>Every-turn clocks</b> need no enabler, so a few fit any version as a third spoke.</li>
        <li><b>Recursion</b> can replace a spoke: reanimation re-buys the best entering drainers.</li>
      </ul>
      <p class="note">A package needs about 7 cards to show up by turn 6 in 61% of games (Deckwright's architecture floor). Section 4 will set the real sizes.</p></div>
  </div>
  <div class="scroll"><table>
    <thead><tr><th>Engine</th><th class="num">Drain cards</th><th class="num">Also gain life</th><th>Role</th><th>Examples</th></tr></thead>
    <tbody>{trs}</tbody></table></div>
  <p class="meta">Counts: mono-black Commander-legal cards whose own text drains the whole table through that engine; discard lines excluded. One pass over the Deckwright card store (Scryfall data to 2026-11-01).</p>
  <div class="three">
    <div class="box"><span class="eyebrow">Amplifiers · 4</span><p>Wound Reflection and Archfiend of Despair make each opponent lose again what they lost that turn, at every end step. Warlock Class does it at level 3, on your end step. Bloodletter of Aclazotz doubles all opponent life loss during your turn.</p></div>
    <div class="box"><span class="eyebrow">Finishers</span><p>The Exquisite Blood loop. Halve then echo: Fraying Omnipotence with Wound Reflection, or a kicked Scourge of the Skyclaves with Bloodletter. Exsanguinate for a big X.</p></div>
    <div class="box"><span class="eyebrow">Speed and burst</span><p>12 usable Start your engines! cards (3 Raceway lands, Gas Guzzler, Walking Sarcophagus, Starting Column) get speed going before The Speed Demon lands. Burst mana for X spells: Cabal Coffers, Crypt Ghast, Nirkana Revenant, Nykthos, Dark and Cabal Ritual.</p></div>
  </div>
  <div class="box rules"><span class="eyebrow">House rules for this deck</span>
    <ul>
      <li>Bracket 4, no tutors.</li>
      <li>No discard or hand attack. Playing opponents' cards is fine.</li>
      <li>Death triggers are fine. Sacrifice stays a small sub-theme, used only for strong combos and finishers.</li>
      <li>Casting-spell payoffs are out, except the extort group.</li>
      <li>Lesser-known commanders preferred; no Marvel or Teenage Mutant Ninja Turtles build-arounds.</li>
    </ul></div>
</section>"""


CSS = """
:root{--bg:#eeece9;--surface:#faf9f7;--ink:#17141a;--muted:#5f5866;--rule:#d6d1cc;--accent:#7a2433;--accent-soft:#f3e3e5;--violet:#4b3f63;--violet-soft:#e8e3f0;--pip-b:#2b2530;--pip-c:#8a8f96;--pip-ink:#fff;
--display:"Grenze",Georgia,"Times New Roman",serif;--body:"IBM Plex Sans",ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;--mono:"IBM Plex Mono",ui-monospace,"SFMono-Regular",Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0f0d11;--surface:#17141b;--ink:#e9e4ee;--muted:#a097aa;--rule:#2d2733;--accent:#e58595;--accent-soft:#2c171c;--violet:#b8a9da;--violet-soft:#221d2e;--pip-b:#4a4152;--pip-c:#6b7079;color-scheme:dark}}
*{box-sizing:border-box}
html,body{margin:0;overflow-x:hidden;max-width:100%}
img{max-width:100%;height:auto;display:block}
body{background:var(--bg);color:var(--ink);font-family:var(--body);font-size:15px;line-height:1.55}
.wrap{max-width:1080px;margin:0 auto;padding:72px max(16px,env(safe-area-inset-left,0px)) 64px;display:grid;gap:48px}
h1,h2,h3{font-family:var(--display);margin:0;line-height:1.1;text-wrap:balance}
h1{font-size:clamp(34px,6vw,58px)} h2{font-size:clamp(24px,3.2vw,31px)} h3{font-size:21px}
p{margin:0;max-width:72ch}
header,section{display:grid;gap:16px;min-width:0}
.eyebrow{font-family:var(--mono);font-size:12px;letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}
.lede{font-size:18px} .lede2{font-size:16.5px}
.meta,.note{font-family:var(--mono);font-size:12.5px;color:var(--muted)}
.sn{display:inline-grid;place-items:center;width:1.4em;height:1.4em;border-radius:6px;background:var(--accent);color:#fff;font-size:.8em;margin-right:.3em}
.pip{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;font-style:normal;font-family:var(--mono);font-size:10.5px;font-weight:600;color:var(--pip-ink);background:var(--pip-c);margin-left:2px;vertical-align:middle}
.pip.pb{background:var(--pip-b)} .pip.wide{width:auto;padding:0 5px;border-radius:9px}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:var(--rule);border:1px solid var(--rule);border-radius:8px;overflow:hidden}
.fig{background:var(--surface);padding:14px 16px;display:grid;gap:2px;align-content:start}
.fig b{font-family:var(--display);font-size:32px;line-height:1;font-variant-numeric:tabular-nums}
.fig span{font-size:13px;color:var(--muted)} .fig small{font-family:var(--mono);font-size:11px;color:var(--muted)}
.box{background:var(--surface);border:1px solid var(--rule);border-radius:8px;padding:18px;display:grid;gap:10px;min-width:0;align-content:start}
.box ul{margin:0;padding-left:1.1em;display:grid;gap:6px}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.three{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.scroll{overflow-x:auto;background:var(--surface);border:1px solid var(--rule);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:8px 12px;border-bottom:1px solid var(--rule);vertical-align:top}
thead th{font-family:var(--mono);font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap} td.ex{color:var(--muted);min-width:220px}
.cmdr{background:var(--surface);border:1px solid var(--rule);border-radius:12px;overflow:hidden;display:grid;min-width:0}
.cmdr-art{height:180px;background-size:cover;background-position:center 30%;position:relative}
.cmdr-art .rank{position:absolute;left:16px;bottom:-22px;width:46px;height:46px;border-radius:50%;background:var(--accent);color:#fff;display:grid;place-items:center;font-family:var(--display);font-size:24px;border:3px solid var(--surface)}
.cmdr-main{display:grid;grid-template-columns:minmax(200px,280px) 1fr;gap:24px;padding:30px 20px 18px}
.cmdr-card{margin:0;display:grid;gap:6px} .cmdr-card img{border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,.25)}
.cmdr-card figcaption{font-size:12px;color:var(--muted)}
.cmdr-info{display:grid;gap:12px;align-content:start;min-width:0}
.cost{white-space:nowrap} .type{font-family:var(--mono);font-size:13px;color:var(--muted)}
.oracle{background:var(--violet-soft);border-left:3px solid var(--violet);border-radius:6px;padding:10px 14px;display:grid;gap:6px}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:0}
.facts div{border:1px solid var(--rule);border-radius:6px;padding:8px 10px}
.facts dt{font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)} .facts dd{margin:2px 0 0;font-weight:600}
.detail p{max-width:68ch}
.prints{border-top:1px solid var(--rule);padding:12px 20px}
.prints summary{cursor:pointer;font-family:var(--mono);font-size:13px;color:var(--accent)}
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px;padding-top:14px}
.print{margin:0;display:grid;gap:6px} .print img{border-radius:8px}
.print figcaption{font-size:12px;line-height:1.35} .print figcaption span{color:var(--muted)} .print figcaption span.price{color:var(--ink);font-family:var(--mono);font-weight:600}
.cut{display:grid;gap:4px;margin:0;padding-left:1.1em}
.excl-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:16px}
.excl{margin:0;display:grid;gap:6px;align-content:start} .excl img{border-radius:8px}
.excl figcaption{font-size:12.5px;line-height:1.4;display:grid;gap:3px}
.excl .why{color:var(--muted)}
.tag{justify-self:start;font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;padding:1px 7px;border-radius:999px}
.t99{background:var(--violet-soft);color:var(--violet);border:1px solid var(--violet)} .tout{background:var(--accent-soft);color:var(--accent);border:1px solid var(--accent)}
.hubsvg{width:100%;height:auto;display:block;background:var(--surface);border:1px solid var(--rule);border-radius:8px}
.hubsvg line{stroke:var(--muted);stroke-width:2} .hubsvg line.opt{stroke-dasharray:6 6}
.hubsvg .hub{fill:var(--accent-soft);stroke:var(--accent);stroke-width:3}
.hubsvg .hub-t{font-family:var(--display);font-size:26px;fill:var(--ink)} .hubsvg .hub-s{font-family:var(--mono);font-size:13px;fill:var(--muted)}
.hubsvg .spoke rect{fill:var(--surface);stroke:var(--violet);stroke-width:2} .hubsvg .spoke.opt rect{stroke-dasharray:6 6}
.hubsvg .ring rect{fill:var(--violet-soft);stroke:var(--rule)}
.hubsvg .sp-t{font-family:var(--display);font-size:19px;fill:var(--ink)} .hubsvg .sp-s{font-family:var(--mono);font-size:12px;fill:var(--muted)}
.later{border-style:dashed;color:var(--muted)}
.zoom{cursor:zoom-in} .zoom:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.lb{position:fixed;inset:0;z-index:2147483000;background:rgba(8,6,10,.88);display:grid;place-items:center;align-content:center;gap:10px;padding:24px}
.lb[hidden]{display:none}
.lb img{max-width:min(92vw,900px);max-height:84vh;width:auto;height:auto;border-radius:14px;box-shadow:0 20px 60px rgba(0,0,0,.6);cursor:zoom-out}
.lb p{color:#e9e4ee;font-family:var(--mono);font-size:13px;text-align:center;max-width:80ch;margin:0}
.lb-x{position:fixed;top:14px;right:18px;width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.3);background:rgba(0,0,0,.4);color:#fff;font-size:28px;line-height:1;cursor:pointer}
@media (max-width:640px){.cmdr-main{grid-template-columns:1fr}.cmdr-card{max-width:300px}.cmdr-art{height:130px}}
"""


def excluded_section():
    data = json.loads(EXCLUDED_JSON.read_text())
    cards = []
    for name, status, reason in EXCLUDED:
        d = data[name]
        img = image(d["normal"], f"excl-{slug(name)}-normal.jpg")
        tag = '<span class="tag t99">In the 99</span>' if status == "99" else '<span class="tag tout">Out</span>'
        cards.append(f'<figure class="excl"><img class="zoom" tabindex="0" role="button" data-large="{esc(large(d["normal"]))}" src="{img}" alt="{esc(d["name"])}">'
                     f'<figcaption>{tag}<b>{esc(d["name"].split(" // ")[0])}</b> <span class="cost">{pips(d["mana_cost"])}</span>'
                     f'<span class="why">{text_with_pips(reason)[3:-4]}</span></figcaption></figure>')
    n99 = sum(1 for _, s, _ in EXCLUDED if s == "99")
    return f"""
<section aria-labelledby="excl-h">
  <h2 id="excl-h"><span class="sn">2</span> Considered and excluded</h2>
  <p>{len(EXCLUDED)} commanders were looked at and set aside, with the reason each one went. {n99} stay in play as possible cards in the 99.</p>
  <div class="excl-grid">{''.join(cards)}</div>
</section>"""


LIGHTBOX_JS = """
(function(){
  var lb=document.getElementById('lb'),img=document.getElementById('lb-img'),cap=document.getElementById('lb-cap'),last=null;
  function srcOf(el){
    if(el.tagName==='IMG')return el.currentSrc||el.src;
    var m=getComputedStyle(el).backgroundImage.match(/url\\(["']?(.*?)["']?\\)$/);return m?m[1]:'';
  }
  function open(el){
    last=el;var small=srcOf(el),big=el.getAttribute('data-large');
    img.onerror=null;img.src=small;img.alt=el.getAttribute('alt')||el.getAttribute('aria-label')||'';
    cap.textContent=img.alt;lb.hidden=false;document.body.style.overflow='hidden';
    if(big){var pre=new Image();pre.onload=function(){if(!lb.hidden&&last===el)img.src=big;};pre.src=big;}
    lb.querySelector('.lb-x').focus();
  }
  function close(){lb.hidden=true;img.src='';document.body.style.overflow='';if(last)last.focus();}
  document.addEventListener('click',function(e){var z=e.target.closest('.zoom');if(z){e.preventDefault();open(z);}});
  document.addEventListener('keydown',function(e){
    if(!lb.hidden&&e.key==='Escape'){close();return;}
    var z=e.target.closest&&e.target.closest('.zoom');if(z&&(e.key==='Enter'||e.key===' ')){e.preventDefault();open(z);}
  });
  lb.addEventListener('click',function(e){if(e.target!==img)close();});
})();
"""


def build():
    prints = load_printings()
    total = sum(len(prints[n]) for n in ORDER)
    blocks = "".join(commander_block(i + 1, n, prints[n]) for i, n in enumerate(ORDER))
    cut = "".join(f"<li><b>{esc(a)}</b>: {text_with_pips(b)[3:-4]}</li>" for a, b in CUT)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mono-Black Table Drain · commander and strategy (draft)</title>
<meta name="prez-date" content="2026-12-03"><meta name="prez-topic" content="Mono-Black Table Drain">
<meta name="prez-summary" content="Commander choice and hub-and-spoke strategy for a bracket 4 mono-black deck that drains the whole table.">
<meta name="prez-comments" content="on">
<style>{CSS}</style></head><body><div class="wrap">
<header>
  <div class="eyebrow">Commander deck · mono-black · full-table drain · target bracket 4, no tutors · draft 2026-12-04 · sections 1 to 3 of 5</div>
  <h1>Mono-Black Table Drain</h1>
  <p class="lede">A bracket 4 deck that drains every opponent a little each turn, punishes anyone trying to lock the game, and wins in one surprising turn. A god-headed sibling to the Purphoros deck is on the table.</p>
  <p class="meta">Card data and images: Scryfall, fetched 2026-12-03 · prices: Scryfall (TCGplayer market, USD), {PRICE_DATE} · counts: Deckwright card store, Scryfall data to 2026-11-01 · card readings: card-reading tool · estimates: 12-turn model, cast on curve, removed after three turns, recast up to 8 mana</p>
</header>
<section aria-label="Key figures"><div class="figs">
  <div class="fig"><b>{len(ORDER)}</b><span>commander finalists</span><small>{total} paper printings shown</small></div>
  <div class="fig"><b>{len(EXCLUDED)}</b><span>commanders excluded</span><small>{sum(1 for _, s, _ in EXCLUDED if s == "99")} kept for the 99</small></div>
  <div class="fig"><b>7</b><span>life-to-drain converters</span><small>plus 2 loop pieces</small></div>
  <div class="fig"><b>747</b><span>mono-black cards gain life</span><small>477 repeatable</small></div>
  <div class="fig"><b>3</b><span>spokes</span><small>42 · 37 · 32 drain cards</small></div>
  <div class="fig"><b>18</b><span>two-card loop combos</span><small>Commander Spellbook, mono-black</small></div>
  <div class="fig"><b>0</b><span>finalists owned</span><small>collection export 2026-11-18</small></div>
</div></section>
<section aria-labelledby="cmdr-h">
  <h2 id="cmdr-h"><span class="sn">1</span> Choosing the commander</h2>
  <p>Three finalists, in Jaime's order. The Speed Demon draws the most, Erebos is the most durable and the god-headed option, and Nazar is the life-gain engine that needs the hub. Whichever two are not chosen can still go in the 99. Every paper printing of each card is shown under it, with its art, artist and price.</p>
  {blocks}
</section>
{excluded_section()}
{strategy_section()}
<section aria-labelledby="arch-h"><h2 id="arch-h"><span class="sn">4</span> Architecture</h2><div class="box later"><p>Next session: exactly how the 64 nonland slots are spent, package by package, set with Deckwright's architecture tool once the commander is chosen.</p></div></section>
<section aria-labelledby="list-h"><h2 id="list-h"><span class="sn">5</span> The 99</h2><div class="box later"><p>Later: the decklist, checked for legality and bracket, with owned cards marked.</p></div></section>
</div>
<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Card view" hidden><button class="lb-x" type="button" aria-label="Close">&times;</button><img id="lb-img" alt=""><p id="lb-cap"></p></div>
<script>{LIGHTBOX_JS}</script>
<script src="/prez-header.js" defer></script></body></html>"""
    OUT.write_text(doc, encoding="utf-8")
    return OUT, total


def self_check():
    ok = pips("{3}{B}{B}").count('class="pip pb"') == 2 and pips("{3}{B}").count("<i") == 2
    ok &= "wide" in pips("{B/P}") and "wide" not in pips("{4}")
    ok &= slug("Nazar, the Velvet Fang") == "nazar-the-velvet-fang"
    ok &= variant({"set": "dft", "border_color": "borderless", "frame_effects": ["inverted"]}) == "borderless"
    ok &= variant({"set": "c21", "border_color": "black", "frame_effects": ["extendedart"]}) == "extended art"
    ok &= price_text({"prices": {"usd": "0.78", "usd_foil": "2.16"}, "finishes": ["nonfoil", "foil"]}) == "$0.78 · foil $2.16"
    ok &= price_text({"prices": {"usd": "0.29"}, "finishes": ["nonfoil", "foil"]}) == "$0.29 · foil no price"
    ok &= price_text({"prices": {}, "finishes": ["nonfoil"]}) == "no price"
    ok &= cheapest([{"prices": {"usd_foil": "8.63"}}, {"prices": {"usd": "0.78"}}]) == "$0.78"
    ok &= large("https://cards.scryfall.io/normal/front/a/b/x.jpg") == "https://cards.scryfall.io/large/front/a/b/x.jpg"
    names = {n for n, _, _ in EXCLUDED}
    ok &= not (names & set(ORDER)) and len(names) == len(EXCLUDED)
    if EXCLUDED_JSON.exists():
        ok &= names <= set(json.loads(EXCLUDED_JSON.read_text()))
    print("self-check", "ok" if ok else "FAILED")
    return ok


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(0 if self_check() else 1)
    out, total = build()
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, {total} printings)")
