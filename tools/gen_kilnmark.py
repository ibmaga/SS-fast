#!/usr/bin/env python3
"""Generate the Kilnmark self-steal site (ceramics studio and glaze library) into sites/kilnmark/.

    python3 tools/gen_kilnmark.py && python3 tools/embed-site.py kilnmark

The brand lives in BRAND only, so renaming the site for a new domain is a single edit.
Pages use root-relative links and no hostname, because one site is served under many domains.
"""
from __future__ import annotations

import html
import os
import shutil
from dataclasses import dataclass, field

BRAND = "Kilnmark"
SLUG = "kilnmark"
TAGLINE = "Ceramics studio & open glaze library"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sites", SLUG)
ASSETS = f"/assets/{SLUG}"
NAV = [("index.html", "Studio"), ("glazes.html", "Glaze library"), ("firing.html", "Firing"),
       ("classes.html", "Classes"), ("pieces.html", "Pieces"), ("journal.html", "Journal"), ("visit.html", "Visit")]


@dataclass
class Glaze:
    """One tested glaze recipe with its firing data and swatch colours."""

    slug: str
    name: str
    cone: str
    atmosphere: str
    surface: str
    colours: tuple[str, str]
    base: list[tuple[str, float]]
    adds: list[tuple[str, float]]
    summary: str
    notes: list[str]
    pairs: list[str] = field(default_factory=list)


GLAZES = [
    Glaze("harbour-celadon", "Harbour Celadon", "10", "Reduction", "Glossy", ("#b9cfb4", "#7f9d84"),
          [("Custer feldspar", 25), ("Silica", 30), ("Whiting", 20), ("EPK kaolin", 25)], [("Red iron oxide", 1)],
          "A pale sea-green that pools darker in carved lines and thins to grey on edges.",
          ["Apply to a dry thickness of about 0.8 mm; thicker coats craze on our porcelain.",
           "Reduce from cone 010 at a steady light reduction; heavy reduction turns it olive.",
           "Looks its best over carved or stamped surfaces where it can pool."], ["snowline-white", "tenmoku-field"]),
    Glaze("oat-matte", "Oat Matte", "6", "Oxidation", "Matte", ("#d9c9a8", "#b29a70"),
          [("Nepheline syenite", 20), ("Wollastonite", 18), ("Talc", 12), ("EPK kaolin", 20), ("Silica", 20),
           ("Frit 3134", 10)], [("Rutile", 4), ("Red iron oxide", 1)],
          "A soft oatmeal matte with rutile speckle that breaks warm over texture.",
          ["Our everyday outside glaze for mugs and bowls; it is food safe on the outside only.",
           "Slow cooling (see the C6 slow-cool schedule) grows the matte crystals that give the surface its feel.",
           "Fast cooling leaves it satin rather than matte."], ["salt-path-clear", "tidal-blue"]),
    Glaze("ember-shino", "Ember Shino", "10", "Reduction", "Satin", ("#e2a36d", "#b5653a"),
          [("Nepheline syenite", 45), ("Spodumene", 15), ("Soda ash", 5), ("EPK kaolin", 15), ("Ball clay", 15),
           ("Silica", 5)], [],
          "A carbon-trap shino that runs from white to ember orange depending on where the flame touched it.",
          ["Mix with warm water; the soda ash makes the slurry thicken if it sits overnight.",
           "Start body reduction early, around cone 012, so carbon is trapped before the glaze seals.",
           "Every piece comes out different, which is the point."], ["tenmoku-field"]),
    Glaze("tidal-blue", "Tidal Blue", "6", "Oxidation", "Glossy", ("#4f7fb0", "#1f3f66"),
          [("Frit 3134", 20), ("Custer feldspar", 20), ("Silica", 20), ("Wollastonite", 15), ("EPK kaolin", 15),
           ("Talc", 10)], [("Cobalt carbonate", 1), ("Rutile", 5)],
          "Variegated blue with streaks of milky rutile; our most requested glaze in classes.",
          ["Two dipped coats give the movement; one coat stays flat and dark.",
           "It moves at cone 6, so keep it 1 cm above the foot or use a cookie.",
           "Layered under Oat Matte it turns stormy grey-green."], ["oat-matte", "snowline-white"]),
    Glaze("graphite-satin", "Graphite Satin", "6", "Oxidation", "Satin", ("#4b4a48", "#232221"),
          [("Custer feldspar", 30), ("Silica", 25), ("Whiting", 15), ("Talc", 10), ("EPK kaolin", 20)],
          [("Red iron oxide", 4), ("Cobalt carbonate", 1), ("Manganese dioxide", 2), ("Chrome oxide", 1)],
          "A deep charcoal satin that reads black in daylight and brown at the rim.",
          ["Wear a mask when mixing: it contains manganese and chrome.",
           "Pairs well with a clear liner on the inside of functional ware.",
           "Shows fingerprints if glazed by hand; use tongs."], ["salt-path-clear"]),
    Glaze("snowline-white", "Snowline White", "6", "Oxidation", "Glossy", ("#f4f1ea", "#d8d3c7"),
          [("Frit 3134", 18), ("Nepheline syenite", 22), ("Silica", 30), ("Wollastonite", 10), ("EPK kaolin", 20)],
          [("Zircopax", 10)],
          "Our liner glaze: a stable, glossy white that does not craze on the studio stoneware.",
          ["Tested for crazing with an ice-water and boiling cycle; passes on Studio Buff and Porcelain 6.",
           "Breaks slightly brown over iron-rich clays, which most people like.",
           "The base for most of our layering tests."], ["tidal-blue", "harbour-celadon"]),
    Glaze("moss-crawl", "Moss Crawl", "6", "Oxidation", "Textured", ("#8aa067", "#4e6338"),
          [("Nepheline syenite", 30), ("Magnesium carbonate", 30), ("EPK kaolin", 20), ("Silica", 20)],
          [("Chrome oxide", 1)],
          "A lichen-like crawl glaze for sculpture and planters; not for surfaces that touch food.",
          ["Apply thickly and let it dry fully before firing; cracks in the raw coat become the pattern.",
           "Handle the raw coat as little as possible; it flakes.",
           "Fire on a cookie; beads can drop."], []),
    Glaze("tenmoku-field", "Tenmoku Field", "10", "Reduction", "Glossy", ("#5a3420", "#1e120c"),
          [("Custer feldspar", 40), ("Silica", 30), ("Whiting", 15), ("EPK kaolin", 10), ("Talc", 5)],
          [("Red iron oxide", 10)],
          "Classic glossy tenmoku: black where thick, rust where it breaks on rims and throwing lines.",
          ["Thin rims to rust by wiping them with a damp sponge before firing.",
           "A slow cool from 1100 °C brings out iron crystals in the black.",
           "Fires reliably in every position of the gas kiln."], ["harbour-celadon", "ember-shino"]),
    Glaze("copper-fog", "Copper Fog", "10", "Reduction", "Satin", ("#b2434b", "#6e2129"),
          [("Custer feldspar", 40), ("Silica", 25), ("Whiting", 15), ("Gerstley borate", 10), ("EPK kaolin", 10)],
          [("Copper carbonate", 0.5), ("Tin oxide", 1)],
          "A copper red with a soft satin skin; it flashes to clear where reduction was light.",
          ["Copper reds are moody. Expect one in five pieces to come out clear or liver-coloured.",
           "Keep it away from the burner ports; direct flame bleaches it.",
           "Re-firing a pale piece in reduction often rescues it."], []),
    Glaze("rust-shore", "Rust Shore", "6", "Oxidation", "Satin", ("#a45a2f", "#6b3418"),
          [("Custer feldspar", 35), ("Silica", 25), ("Whiting", 15), ("Talc", 5), ("EPK kaolin", 20)],
          [("Red iron oxide", 9)],
          "An iron-saturate satin that grows rust crystals on a slow cool.",
          ["Use the C6 slow-cool schedule; a fast cool leaves it plain brown.",
           "Thickness matters more than with any other glaze in the library: test first.",
           "Stunning on textured stoneware."], ["oat-matte"]),
    Glaze("sea-glass", "Sea Glass", "6", "Oxidation", "Glossy", ("#9fd3c7", "#5aa595"),
          [("Frit 3134", 25), ("Custer feldspar", 25), ("Silica", 25), ("Wollastonite", 10), ("EPK kaolin", 15)],
          [("Copper carbonate", 1.5)],
          "A translucent aqua that pools like old bottle glass in the bottom of a bowl.",
          ["Food safety: copper glazes can leach; we use it on outsides and decorative pieces only.",
           "Over white clay it is bright; over buff clay it turns olive.",
           "Two thin coats beat one thick coat."], ["snowline-white"]),
    Glaze("salt-path-clear", "Salt Path Clear", "6", "Oxidation", "Glossy", ("#eef0ec", "#cdd3cc"),
          [("Frit 3134", 25), ("Custer feldspar", 20), ("Silica", 30), ("Wollastonite", 10), ("EPK kaolin", 15)], [],
          "A durable clear for underglaze work and liners; tested on every studio clay body.",
          ["Apply at a specific gravity of 1.42.",
           "Slightly milky if applied too thick; aim for a coat you can just see the clay through.",
           "Our default inside glaze for mugs."], ["oat-matte", "graphite-satin"]),
]
G = {g.slug: g for g in GLAZES}

CLASSES = [
    ("wheel-foundations", "Wheel foundations", "Tuesdays 18:30–21:00", "8 weeks", "€320",
     "Centering, opening, pulling walls and trimming. You leave with six finished pieces glazed from the library.",
     ["Week 1–2: wedging and centering", "Week 3–4: cylinders and bowls", "Week 5: trimming feet",
      "Week 6: handles and spouts", "Week 7: glazing from the library", "Week 8: kiln opening and critique"]),
    ("handbuilding-forms", "Handbuilding forms", "Saturdays 10:00–13:00", "6 weeks", "€240",
     "Pinch, coil and slab techniques for vessels, tiles and small sculpture.",
     ["Pinch pots and surface texture", "Coil building a tall form", "Slab plates with templates",
      "Joining and repair", "Glazing and wax resist", "Kiln opening"]),
    ("glaze-chemistry", "Glaze chemistry for makers", "Thursdays 19:00–21:00", "5 weeks", "€260",
     "Read a recipe, understand fluxes and silica, and run your own line blend test.",
     ["Materials and what they do", "Unity formula without fear", "Line blends and triaxials",
      "Colourants and opacifiers", "Reading your test tiles"]),
    ("kiln-loading", "Kiln loading & firing", "One Sunday, 10:00–16:00", "1 day", "€95",
     "Load, program and unload our electric kilns; required before booking independent firing.",
     ["Shelf layout and posts", "Witness cones", "Programming a schedule", "Safety and unloading"]),
]

PIECES = [
    ("harbour-bowl", "Harbour bowl", "Porcelain, Harbour Celadon", "Ø 18 cm, h 8 cm", "€64", "harbour-celadon", True),
    ("tidal-mug", "Tidal mug", "Stoneware, Tidal Blue over Snowline White", "350 ml", "€38", "tidal-blue", True),
    ("ember-jar", "Ember lidded jar", "Stoneware, Ember Shino", "h 16 cm", "€120", "ember-shino", False),
    ("graphite-plate", "Graphite plate", "Stoneware, Graphite Satin with clear well", "Ø 26 cm", "€52", "graphite-satin", True),
    ("rust-vase", "Rust Shore vase", "Textured stoneware, Rust Shore", "h 24 cm", "€140", "rust-shore", True),
    ("moss-planter", "Moss planter", "Stoneware, Moss Crawl, drainage hole", "Ø 14 cm", "€58", "moss-crawl", False),
]

JOURNAL = [
    ("three-thicknesses", "Why we test every glaze in three thicknesses", "12 Nov 2026",
     ["Most glaze disappointments are thickness problems. A recipe that looks perfect at one coat can crawl at three.",
      "Every tile in our library is dipped once, twice and three times, in bands. You can see on the swatch where the glaze "
      "changes character, and pick the band that matches how you glaze.",
      "When you ask for a test tile at the studio desk, ask for the one marked with the coat count you use."]),
    ("even-heat", "Loading a kiln for even heat", "28 Oct 2026",
     ["Our largest electric kiln has a top-to-bottom spread of almost a full cone when it is packed badly.",
      "Dense pieces near the elements, open space in the middle, and a witness cone pack on every shelf took the spread "
      "down to a quarter cone.",
      "The kiln loading class walks through the layout we now use every week."]),
    ("reclaim", "Reclaiming clay without the mess", "9 Oct 2026",
     ["Every trimming, failed pull and collapsed cylinder goes into the reclaim bin. Nothing is wasted.",
      "We slake dry scraps in water for a week, pour the slurry onto plaster bats and wedge it back to throwing condition.",
      "Reclaimed clay throws better than new clay: it has aged."]),
    ("winter-celadons", "A winter of celadons", "20 Sep 2026",
     ["This winter the gas kiln is booked for celadon tests: four bases, three iron levels, two reduction schedules.",
      "Results will appear in the library as they come out of the kiln, with photos of every tile.",
      "If you want to add a base to the test, bring a 500 g batch to the studio desk before the first firing."]),
]

CONES = [("06", 999), ("05", 1046), ("04", 1060), ("03", 1101), ("02", 1120), ("01", 1137), ("1", 1154), ("2", 1162),
         ("3", 1168), ("4", 1186), ("5", 1196), ("6", 1222), ("7", 1240), ("8", 1263), ("9", 1280), ("10", 1305)]

CSS = """
:root{--paper:#f6f1e7;--ink:#2b2420;--muted:#6f625a;--clay:#b5653a;--line:#e2d8c8;--card:#fffaf2}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.65 Georgia,"Iowan Old Style","Palatino Linotype",serif}
a{color:var(--clay)}a:hover{color:var(--ink)}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:#fff;padding:8px}
.top{border-bottom:1px solid var(--line);background:var(--card)}
.top .in{max-width:1080px;margin:0 auto;padding:18px 20px;display:flex;flex-wrap:wrap;align-items:center;gap:14px 28px}
.mark{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-size:22px;letter-spacing:.04em}
.mark svg{width:34px;height:34px}
.top nav{display:flex;flex-wrap:wrap;gap:4px 18px;font:15px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif}
.top nav a{color:var(--muted);text-decoration:none;padding:4px 0;border-bottom:2px solid transparent}
.top nav a[aria-current=page]{color:var(--ink);border-color:var(--clay)}
main{max-width:1080px;margin:0 auto;padding:36px 20px 60px}
h1{font-size:clamp(32px,5vw,52px);line-height:1.1;margin:0 0 16px;font-weight:normal}
h2{font-size:26px;font-weight:normal;margin:40px 0 12px}h3{font-size:19px;margin:22px 0 6px}
.kicker{font:13px/1.4 system-ui,sans-serif;text-transform:uppercase;letter-spacing:.14em;color:var(--clay);margin:0 0 10px}
.lede{font-size:20px;color:var(--muted);max-width:640px}
.hero{display:grid;grid-template-columns:1.2fr 1fr;gap:40px;align-items:center;padding:20px 0 10px}
.hero svg{width:100%;height:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:18px}
.card h3{margin-top:10px}.card p{margin:6px 0 0;font-size:15px;color:var(--muted)}
.swatch{display:block;width:100%;height:auto;border-radius:2px}
.meta{font:13px/1.5 system-ui,sans-serif;color:var(--muted)}
.pill{display:inline-block;font:12px/1 system-ui,sans-serif;border:1px solid var(--line);border-radius:20px;padding:5px 9px;margin:0 6px 6px 0;background:#fff}
table{border-collapse:collapse;width:100%;font:15px/1.5 system-ui,sans-serif;background:var(--card)}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line)}th{font-weight:600}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.two{display:grid;grid-template-columns:1fr 1fr;gap:40px}
.filters{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0;font:14px system-ui,sans-serif}
select,input{font:15px system-ui,sans-serif;padding:7px 9px;border:1px solid var(--line);border-radius:3px;background:#fff}
.calc{background:var(--card);border:1px solid var(--line);padding:20px;border-radius:4px}
.calc output{display:block;font:22px/1.4 system-ui,sans-serif;margin-top:12px}
.note{border-left:3px solid var(--clay);padding:4px 16px;margin:18px 0;color:var(--muted)}
.foot{border-top:1px solid var(--line);font:14px/1.6 system-ui,sans-serif;color:var(--muted)}
.foot .in{max-width:1080px;margin:0 auto;padding:24px 20px;display:flex;flex-wrap:wrap;gap:10px 26px;justify-content:space-between}
.foot a{color:var(--muted)}
.crumbs{font:14px system-ui,sans-serif;color:var(--muted);margin-bottom:14px}
.sold{color:#8a2d2d}
@media (max-width:760px){.hero,.two{grid-template-columns:1fr}body{font-size:16px}}
"""

JS = """
(function(){
  var f=document.querySelector('[data-glaze-filter]');
  if(f){var cards=[].slice.call(document.querySelectorAll('[data-cone]'));
    function run(){var c=f.querySelector('[name=cone]').value,s=f.querySelector('[name=surface]').value,n=0;
      cards.forEach(function(el){var ok=(!c||el.dataset.cone===c)&&(!s||el.dataset.surface===s);el.hidden=!ok;if(ok)n++});
      f.querySelector('output').textContent=n+' of '+cards.length+' glazes';}
    f.addEventListener('change',run);run();}
  var k=document.querySelector('[data-firing-calc]');
  if(k){function calc(){var t=+k.querySelector('[name=cone]').value,start=+k.querySelector('[name=start]').value||20,
      fast=+k.querySelector('[name=fast]').value||150,slow=+k.querySelector('[name=slow]').value||60,
      hold=+k.querySelector('[name=hold]').value||0,mid=Math.min(t,Math.max(start,t-100));
      var h=(mid-start)/fast+(t-mid)/slow+hold/60;
      k.querySelector('output').textContent='Peak '+t+' °C · about '+h.toFixed(1)+' h to peak';}
    k.addEventListener('input',calc);calc();}
})();
"""

LOGO = ('<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M8 34h24l-3-18c-1-5-4-8-9-8s-8 3-9 8z" fill="#b5653a"/>'
        '<path d="M13 15h14" stroke="#f6f1e7" stroke-width="2"/><circle cx="20" cy="24" r="3" fill="#f6f1e7"/></svg>')


def esc(text: str) -> str:
    """HTML-escape a string."""
    return html.escape(text, quote=True)


def page(path: str, title: str, body: str, description: str, active: str = "") -> None:
    """Write one HTML page wrapped in the shared header and footer."""
    nav = "".join(f'<a href="/{href}"{" aria-current=\"page\"" if href == active else ""}>{label}</a>'
                  for href, label in NAV)
    full_title = BRAND if title == BRAND else f"{title} — {BRAND}"
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="icon" href="{ASSETS}/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{ASSETS}/studio.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="in"><a class="mark" href="/index.html">{LOGO}<span>{BRAND}</span></a>
<nav aria-label="Main">{nav}</nav></div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="in"><span>{BRAND} · {TAGLINE}</span>
<span><a href="/faq.html">FAQ</a> · <a href="/care.html">Caring for pottery</a> · <a href="/privacy.html">Privacy</a> · <a href="/terms.html">Studio terms</a></span></div></footer>
<script src="{ASSETS}/studio.js" defer></script>
</body>
</html>
"""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)


def swatch(g: Glaze, w: int = 240, h: int = 150) -> str:
    """Return an inline SVG test tile with three dip thickness bands for a glaze."""
    a, b = g.colours
    gid = f"g-{g.slug}"
    return (f'<svg class="swatch" viewBox="0 0 {w} {h}" role="img" aria-label="Test tile of {esc(g.name)}">'
            f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset="1" stop-color="{b}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="#cdbfa9"/>'
            f'<rect y="{h*0.18:.0f}" width="{w}" height="{h*0.82:.0f}" fill="url(#{gid})" opacity=".55"/>'
            f'<rect y="{h*0.42:.0f}" width="{w}" height="{h*0.58:.0f}" fill="url(#{gid})" opacity=".8"/>'
            f'<rect y="{h*0.68:.0f}" width="{w}" height="{h*0.32:.0f}" fill="url(#{gid})"/>'
            f'<text x="8" y="{h-8}" font-family="system-ui,sans-serif" font-size="11" fill="#fff" opacity=".85">'
            f'cone {g.cone} · 1/2/3 coats</text></svg>')


def recipe_csv(g: Glaze) -> str:
    """Return the downloadable CSV recipe for a glaze."""
    rows = ["material,percent,role"] + [f"{m},{p:g},base" for m, p in g.base] + [f"{m},{p:g},addition" for m, p in g.adds]
    return "\n".join([f"# {BRAND} glaze library — {g.name}", f"# cone {g.cone} {g.atmosphere.lower()}, {g.surface.lower()}"]
                     + rows) + "\n"


def build_glazes() -> None:
    """Write the glaze library index, one page per glaze, and CSV downloads."""
    cards = "".join(
        f'<article class="card" data-cone="{g.cone}" data-surface="{g.surface}">{swatch(g)}'
        f'<h3><a href="/glazes/{g.slug}.html">{esc(g.name)}</a></h3>'
        f'<p class="meta">Cone {g.cone} · {g.atmosphere} · {g.surface}</p><p>{esc(g.summary)}</p></article>' for g in GLAZES)
    surfaces = sorted({g.surface for g in GLAZES})
    body = f"""<p class="kicker">Open glaze library</p><h1>Every glaze we fire, with the recipe.</h1>
<p class="lede">Twelve glazes tested on our studio clays, each fired in three thicknesses. Recipes are free to use; download the CSV and scale it to your batch.</p>
<form class="filters" data-glaze-filter><label>Cone <select name="cone"><option value="">Any</option><option value="6">Cone 6</option><option value="10">Cone 10</option></select></label>
<label>Surface <select name="surface"><option value="">Any</option>{"".join(f'<option>{s}</option>' for s in surfaces)}</select></label><output></output></form>
<div class="grid">{cards}</div>
<h2>How to read a tile</h2><p>The top band is one dip, the middle two, the bottom three. Tiles are fired upright, so runny glazes show their movement. Ask at the studio desk to hold the real tile before you commit a batch.</p>"""
    page("glazes.html", "Glaze library", body, "Twelve tested cone 6 and cone 10 glaze recipes with downloadable CSV files.", "glazes.html")
    for g in GLAZES:
        os.makedirs(os.path.join(ROOT, "assets", SLUG, "recipes"), exist_ok=True)
        with open(os.path.join(ROOT, "assets", SLUG, "recipes", f"{g.slug}.csv"), "w", encoding="utf-8") as f:
            f.write(recipe_csv(g))
        total = sum(p for _, p in g.base)
        rows = "".join(f"<tr><td>{esc(m)}</td><td class=n>{p:g}</td><td class=n>{p * 50:g} g</td></tr>" for m, p in g.base)
        rows += f"<tr><th>Base total</th><th class=n>{total:g}</th><th class=n>{total * 50:g} g</th></tr>"
        rows += "".join(f"<tr><td>+ {esc(m)}</td><td class=n>{p:g}</td><td class=n>{p * 50:g} g</td></tr>" for m, p in g.adds)
        pairs = "".join(f'<li><a href="/glazes/{s}.html">{esc(G[s].name)}</a> — {esc(G[s].summary)}</li>' for s in g.pairs)
        notes = "".join(f"<li>{esc(n)}</li>" for n in g.notes)
        body = f"""<p class="crumbs"><a href="/glazes.html">Glaze library</a> / {esc(g.name)}</p>
<div class="two"><div><p class="kicker">Cone {g.cone} · {g.atmosphere}</p><h1>{esc(g.name)}</h1><p class="lede">{esc(g.summary)}</p>
<p><span class="pill">{g.surface}</span><span class="pill">Cone {g.cone}</span><span class="pill">{g.atmosphere}</span></p>
<p><a href="{ASSETS}/recipes/{g.slug}.csv" download>Download recipe (CSV)</a></p></div><div>{swatch(g, 480, 300)}</div></div>
<h2>Recipe</h2><table><thead><tr><th>Material</th><th class=n>%</th><th class=n>5 kg batch</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Studio notes</h2><ul>{notes}</ul>
{f'<h2>Layers well with</h2><ul>{pairs}</ul>' if pairs else ''}
<p class="note">Firing: see the <a href="/firing.html">cone {g.cone} schedule</a>. Additions are on top of the 100% base.</p>"""
        page(f"glazes/{g.slug}.html", g.name, body, f"{g.name}: cone {g.cone} {g.atmosphere.lower()} glaze recipe and notes.", "glazes.html")


def build_firing() -> None:
    """Write the firing schedules page with the cone calculator."""
    cones = "".join(f'<option value="{t}"{" selected" if c == "6" else ""}>Cone {c} · {t} °C</option>' for c, t in CONES)
    chart = "".join(f"<tr><td>Cone {c}</td><td class=n>{t} °C</td></tr>" for c, t in CONES)
    body = f"""<p class="kicker">Firing</p><h1>Schedules we actually use.</h1>
<p class="lede">Our electric kilns run three programs every week. The gas kiln fires cone 10 reduction once a month.</p>
<h2>Bisque, cone 04</h2><table><thead><tr><th>Segment</th><th class=n>Rate</th><th class=n>To</th><th class=n>Hold</th></tr></thead><tbody>
<tr><td>Candle</td><td class=n>50 °C/h</td><td class=n>120 °C</td><td class=n>2 h</td></tr><tr><td>Water smoking</td><td class=n>80 °C/h</td><td class=n>600 °C</td><td class=n>—</td></tr>
<tr><td>Carbon burnout</td><td class=n>150 °C/h</td><td class=n>1000 °C</td><td class=n>—</td></tr><tr><td>Finish</td><td class=n>60 °C/h</td><td class=n>1060 °C</td><td class=n>10 min</td></tr></tbody></table>
<h2>Glaze, cone 6 with slow cool</h2><table><thead><tr><th>Segment</th><th class=n>Rate</th><th class=n>To</th><th class=n>Hold</th></tr></thead><tbody>
<tr><td>Warm up</td><td class=n>150 °C/h</td><td class=n>1100 °C</td><td class=n>—</td></tr><tr><td>Finish</td><td class=n>60 °C/h</td><td class=n>1222 °C</td><td class=n>15 min</td></tr>
<tr><td>Drop</td><td class=n>full</td><td class=n>1100 °C</td><td class=n>—</td></tr><tr><td>Slow cool</td><td class=n>60 °C/h</td><td class=n>760 °C</td><td class=n>—</td></tr></tbody></table>
<p class="note">Matte and crystalline glazes (<a href="/glazes/oat-matte.html">Oat Matte</a>, <a href="/glazes/rust-shore.html">Rust Shore</a>) depend on the slow cool.</p>
<h2>Gas, cone 10 reduction</h2><p>Body reduction at cone 012 for 30 minutes, then light reduction to cone 10 down. Witness cones on every shelf. Shinos are placed at the top and back where the flame passes first.</p>
<h2>Time to peak</h2><form class="calc" data-firing-calc><div class="filters"><label>Target <select name="cone">{cones}</select></label>
<label>Start °C <input name="start" type="number" value="20" min="0" max="900"></label><label>Fast rate <input name="fast" type="number" value="150" min="10" max="600"></label>
<label>Final rate <input name="slow" type="number" value="60" min="10" max="300"></label><label>Hold, min <input name="hold" type="number" value="15" min="0" max="240"></label></div><output></output>
<p class="meta">The last 100 °C are counted at the final rate. Cooling is not included.</p></form>
<h2>Cone chart</h2><p class="meta">Approximate temperatures for self-supporting cones at 60 °C/h in the final hour.</p><table><tbody>{chart}</tbody></table>"""
    page("firing.html", "Firing schedules", body, "Bisque, cone 6 slow cool and cone 10 reduction schedules with a time-to-peak calculator.", "firing.html")


def build_classes() -> None:
    """Write the classes index and one page per class."""
    rows = "".join(f'<tr><td><a href="/classes/{s}.html">{esc(n)}</a></td><td>{w}</td><td>{d}</td><td class=n>{p}</td></tr>'
                   for s, n, w, d, p, _, _ in CLASSES)
    body = f"""<p class="kicker">Classes</p><h1>Learn on the wheel, at the table and at the kiln.</h1>
<p class="lede">Small groups of eight, all materials and two firings included. Terms start in January, April and September.</p>
<table><thead><tr><th>Class</th><th>When</th><th>Length</th><th class=n>Fee</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Booking</h2><p>Places are booked at the studio desk during <a href="/visit.html">opening hours</a>. We keep a waiting list for every class and call in order.</p>"""
    page("classes.html", "Classes", body, "Wheel, handbuilding, glaze chemistry and kiln classes in small groups.", "classes.html")
    for s, n, w, d, p, about, plan in CLASSES:
        items = "".join(f"<li>{esc(x)}</li>" for x in plan)
        body = f"""<p class="crumbs"><a href="/classes.html">Classes</a> / {esc(n)}</p><p class="kicker">{w} · {d}</p><h1>{esc(n)}</h1>
<p class="lede">{esc(about)}</p><p><span class="pill">{p}</span><span class="pill">Max 8 people</span><span class="pill">Materials included</span></p>
<h2>Plan</h2><ol>{items}</ol><h2>What to bring</h2><p>Clothes you do not mind getting muddy, short nails and a towel. Aprons and tools are provided.</p>
<p class="note">Missed a session? Come to open studio on Friday afternoon to catch up with a tutor.</p>"""
        page(f"classes/{s}.html", n, body, f"{n}: {about}", "classes.html")


def build_pieces() -> None:
    """Write the pieces index and one page per piece."""
    cards = "".join(f'<article class="card">{swatch(G[g])}<h3><a href="/pieces/{s}.html">{esc(n)}</a></h3>'
                    f'<p class="meta">{esc(size)} · {price}{"" if ok else " · <span class=sold>sold</span>"}</p><p>{esc(desc)}</p></article>'
                    for s, n, desc, size, price, g, ok in PIECES)
    body = f"""<p class="kicker">Pieces</p><h1>From this month's kiln.</h1><p class="lede">Made by studio members from library glazes. Pieces are collected at the studio.</p>
<div class="grid">{cards}</div>"""
    page("pieces.html", "Pieces", body, "Pottery from the studio kilns, glazed from the open library.", "pieces.html")
    for s, n, desc, size, price, g, ok in PIECES:
        body = f"""<p class="crumbs"><a href="/pieces.html">Pieces</a> / {esc(n)}</p><div class="two"><div>{swatch(G[g], 480, 300)}</div>
<div><h1>{esc(n)}</h1><p class="lede">{esc(desc)}</p><p class="meta">{esc(size)} · {price}</p>
<p>{"Available at the studio desk." if ok else "<span class=sold>Sold.</span> Similar pieces come out of most glaze firings."}</p>
<p>Glaze: <a href="/glazes/{g}.html">{esc(G[g].name)}</a></p><p><a href="/care.html">Care instructions</a></p></div></div>"""
        page(f"pieces/{s}.html", n, body, f"{n} — {desc}", "pieces.html")


def build_journal() -> None:
    """Write the journal index and posts."""
    items = "".join(f'<article class="card"><p class="meta">{d}</p><h3><a href="/journal/{s}.html">{esc(t)}</a></h3><p>{esc(p[0])}</p></article>'
                    for s, t, d, p in JOURNAL)
    page("journal.html", "Journal", f'<p class="kicker">Journal</p><h1>Notes from the studio.</h1><div class="grid">{items}</div>',
         "Notes on glaze testing, kiln loading and studio practice.", "journal.html")
    for s, t, d, paras in JOURNAL:
        text = "".join(f"<p>{esc(x)}</p>" for x in paras)
        page(f"journal/{s}.html", t, f'<p class="crumbs"><a href="/journal.html">Journal</a> / {d}</p><h1>{esc(t)}</h1>{text}',
             paras[0], "journal.html")


def build_static() -> None:
    """Write the home, visit, FAQ, care, privacy, terms and 404 pages plus assets."""
    hero = ('<svg viewBox="0 0 420 300" role="img" aria-label="Three glazed vessels on a shelf">'
            '<rect width="420" height="300" fill="#efe4d2"/><rect y="238" width="420" height="14" fill="#c9b79c"/>'
            '<path d="M60 238h80l-8-90c-2-22-14-34-32-34s-30 12-32 34z" fill="#4f7fb0"/>'
            '<path d="M170 238h90c0-40-10-90-45-90s-45 50-45 90z" fill="#b9cfb4"/>'
            '<path d="M290 238h70l-6-60c-1-12-10-20-29-20s-28 8-29 20z" fill="#a45a2f"/>'
            '<rect x="195" y="132" width="40" height="18" rx="4" fill="#b9cfb4"/></svg>')
    feat = "".join(f'<article class="card">{swatch(G[s])}<h3><a href="/glazes/{s}.html">{esc(G[s].name)}</a></h3><p>{esc(G[s].summary)}</p></article>'
                   for s in ("tidal-blue", "oat-matte", "harbour-celadon"))
    body = f"""<section class="hero"><div><p class="kicker">{TAGLINE}</p><h1>Clay, fire and recipes we share.</h1>
<p class="lede">A working pottery with three electric kilns, a gas kiln and a library of tested glazes. Take a class, book firing space or borrow a recipe.</p>
<p><a href="/glazes.html">Browse the glaze library</a> · <a href="/classes.html">See classes</a></p></div>{hero}</section>
<h2>From the library</h2><div class="grid">{feat}</div>
<div class="two"><div><h2>Open studio</h2><p>Members get a shelf, wheel time and space in every glaze firing. Firing for non-members is charged by shelf.</p><p><a href="/visit.html">Hours and membership</a></p></div>
<div><h2>This term</h2><ul>{"".join(f'<li><a href="/classes/{s}.html">{esc(n)}</a> — {w}</li>' for s, n, w, *_ in CLASSES)}</ul></div></div>"""
    page("index.html", BRAND, body, f"{BRAND}: pottery classes, kiln firing and an open library of tested glaze recipes.", "index.html")
    page("visit.html", "Visit & membership", """<p class="kicker">Visit</p><h1>Come in, the kettle is on.</h1>
<div class="two"><div><h2>Opening hours</h2><table><tbody><tr><td>Tuesday – Friday</td><td>12:00 – 21:30</td></tr><tr><td>Saturday</td><td>10:00 – 18:00</td></tr>
<tr><td>Sunday</td><td>10:00 – 16:00 (kiln class days)</td></tr><tr><td>Monday</td><td>closed for kiln loading</td></tr></tbody></table></div>
<div><h2>Membership</h2><table><tbody><tr><td>Studio member</td><td class=n>€85 / month</td></tr><tr><td>Shelf only</td><td class=n>€30 / month</td></tr>
<tr><td>Firing, per shelf</td><td class=n>€18</td></tr><tr><td>Gas firing, per shelf</td><td class=n>€26</td></tr></tbody></table></div></div>
<h2>Before your first visit</h2><p>Members take the <a href="/classes/kiln-loading.html">kiln loading class</a> before booking independent firing. Everyone signs the <a href="/terms.html">studio terms</a> at the desk.</p>""",
         "Opening hours, membership and firing prices.", "visit.html")
    faqs = [("Are the glazes food safe?", "Glazes marked as liners have been tested for leaching on our clays. Copper and manganese glazes are for outsides and decoration only; each recipe page says so."),
            ("Can I use the recipes commercially?", "Yes. The library is free to use. A mention is appreciated but not required."),
            ("Do you fire work made elsewhere?", "Yes, if the clay and glaze are rated for the cone. Bring the clay bag label so we can check."),
            ("Why did my glaze crawl?", "Usually too thick, dusty bisque or glaze applied over a greasy fingerprint. See the thickness bands on each library tile."),
            ("Can children join classes?", "Our classes are for 16+. We run family handbuilding days in school holidays.")]
    page("faq.html", "Questions", '<p class="kicker">FAQ</p><h1>Questions we hear at the desk.</h1>' + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faqs),
         "Answers about glazes, firing, classes and the studio.")
    page("care.html", "Caring for pottery", """<p class="kicker">Care</p><h1>Look after your pots.</h1>
<h2>Every day</h2><ul><li>Glossy and satin glazes are dishwasher safe; matte glazes keep their surface longer when washed by hand.</li><li>Avoid sudden temperature changes: no cold pots into a hot oven.</li><li>Unglazed feet can scratch tables; a felt pad or a rub with fine wet sandpaper fixes it.</li></ul>
<h2>Stains and marks</h2><p>Cutlery marks on matte glazes come off with a non-scratch cream cleaner. Tea stains in crazed glazes lift with a soak in diluted bicarbonate of soda.</p>
<h2>Planters</h2><p>Moss Crawl planters are frost resistant but should be emptied before a hard freeze.</p>""", "How to wash, use and store handmade pottery.")
    page("privacy.html", "Privacy", """<h1>Privacy</h1><p>This website does not use cookies, analytics or tracking. The server keeps standard access logs for up to fourteen days to keep the site running and secure, then deletes them.</p>
<p>Bookings are taken in person at the studio desk; we store your name and phone number for the duration of the class and the following term's waiting list.</p>""", "How the studio handles personal data.")
    page("terms.html", "Studio terms", """<h1>Studio terms</h1><ol><li>Members book firing space in advance; unbooked work on kiln shelves is moved to the collection rack.</li>
<li>Work left uncollected for eight weeks after firing is donated to the reclaim bin or the seconds shelf.</li><li>Glaze buckets are mixed by the studio. Please do not add water or materials to shared buckets.</li>
<li>Kilns are loaded only by staff or members who have completed the kiln loading class.</li><li>Class fees are refundable up to seven days before the first session.</li></ol>""", "Studio rules for members, firing and classes.")
    page("404.html", "Not found", '<h1>This page cracked in the kiln.</h1><p class="lede">The page you asked for is not here. Try the <a href="/glazes.html">glaze library</a> or the <a href="/index.html">studio home page</a>.</p>',
         "Page not found.")
    adir = os.path.join(ROOT, "assets", SLUG)
    os.makedirs(adir, exist_ok=True)
    with open(os.path.join(adir, "studio.css"), "w", encoding="utf-8") as f:
        f.write(CSS.strip() + "\n")
    with open(os.path.join(adir, "studio.js"), "w", encoding="utf-8") as f:
        f.write(JS.strip() + "\n")
    with open(os.path.join(adir, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"') + "\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n")


def main() -> None:
    """Rebuild sites/kilnmark from scratch."""
    shutil.rmtree(ROOT, ignore_errors=True)
    os.makedirs(ROOT)
    build_static()
    build_glazes()
    build_firing()
    build_classes()
    build_pieces()
    build_journal()


if __name__ == "__main__":
    main()
