#!/usr/bin/env python3
"""Generate the Tidewell self-steal site (coastal walking and cycling route atlas) into sites/tidewell/.

    python3 tools/gen_tidewell.py && python3 tools/embed-site.py tidewell

The brand lives in BRAND only. Tracks are synthetic but deterministic (seeded), so a rebuild gives identical files.
Pages use root-relative links and no hostname, because one site is served under many domains.
"""
from __future__ import annotations

import html
import math
import os
import random
import shutil
from dataclasses import dataclass

BRAND = "Tidewell"
SLUG = "tidewell"
TAGLINE = "Coastal routes, surveyed on foot and by bike"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sites", SLUG)
ASSETS = f"/assets/{SLUG}"
NAV = [("index.html", "Atlas"), ("routes.html", "Routes"), ("planner.html", "Tide planner"), ("tides.html", "Reading tides"),
       ("conditions.html", "Seasons & wind"), ("gear.html", "Gear lists"), ("guides.html", "Guides"), ("about.html", "About")]


@dataclass
class Route:
    """One surveyed route with its generated track."""

    slug: str
    name: str
    mode: str
    km: float
    climb_hint: int
    surface: str
    tidal: bool
    start: tuple[float, float]
    heading: float
    seed: int
    summary: str
    stops: list[str]
    notes: list[str]


ROUTES = [
    Route("saltmarsh-loop", "Saltmarsh Loop", "Walk", 11.4, 40, "Grass dyke, gravel", True, (53.412, 5.231), 70, 11,
          "A flat loop along the sea dyke and back through the marsh, best two hours either side of high water.",
          ["Car park at the old sluice", "Bird hide", "Dyke stairs", "Marsh boardwalk"],
          ["The boardwalk floods on spring tides above 2.1 m; check the planner.", "Dogs on leads from March to July."]),
    Route("lighthouse-spit", "Lighthouse Spit", "Walk", 8.2, 25, "Sand, shingle", True, (53.455, 4.98), 300, 12,
          "Out along the spit to the lighthouse and back on the inland track. Sand all the way: allow extra time.",
          ["Dune gate", "Shingle ridge", "Lighthouse", "Inland track"],
          ["The last 600 m to the lighthouse is cut off from 90 minutes before high water.", "No shade and no water on the spit."]),
    Route("north-cliffs", "North Cliffs Path", "Walk", 14.9, 410, "Footpath, steps", False, (54.101, -0.21), 20, 13,
          "The hilliest walk in the atlas: three headlands, two coves and a long staircase down to the harbour.",
          ["Harbour steps", "First headland", "Cove café (seasonal)", "Second headland", "Signal station"],
          ["Path closes after heavy rain when the clay sections slip.", "A bus returns from the signal station on the hour."]),
    Route("estuary-ride", "Estuary Ride", "Ride", 38.0, 120, "Tarmac, compacted gravel", False, (51.812, 1.12), 250, 14,
          "A gentle ride around the estuary on quiet lanes and an old railway line, with two ferry options to shorten it.",
          ["Quay", "Railway path", "Swing bridge", "Village green", "Foot ferry"],
          ["The foot ferry takes bikes between April and October.", "Gravel section is fine on 32 mm tyres."]),
    Route("dune-gravel", "Dune Gravel Traverse", "Ride", 46.5, 90, "Gravel, sand tracks", False, (53.28, 4.75), 30, 15,
          "Gravel tracks through the dune forest with one sandy push near the beach café.",
          ["Forest car park", "Dune lake", "Beach café", "Bunker trail", "Pine junction"],
          ["The sandy push is 400 m; 40 mm tyres make it rideable when damp.", "Forest roads close for fire risk in dry summers."]),
    Route("harbour-to-harbour", "Harbour to Harbour", "Ride", 61.2, 380, "Tarmac", False, (50.731, -1.95), 95, 16,
          "A coast road classic linking three fishing harbours, with one sharp climb out of the middle harbour.",
          ["West harbour", "Coast road", "Middle harbour", "Chapel hill", "East harbour"],
          ["Ride it west to east for the tailwind on most days.", "The chapel hill climb is 1.2 km at 9%."]),
    Route("causeway-crossing", "Causeway Crossing", "Walk", 6.8, 10, "Causeway, sand", True, (55.678, -1.8), 110, 17,
          "A walk across the tidal causeway to the island and back, timed between two low waters.",
          ["Causeway start", "Refuge box", "Island village", "Castle lane"],
          ["Never start across within three hours of high water. The refuge box is for emergencies only.",
           "Crossing times change every day: use the tide planner."]),
    Route("oyster-creeks", "Oyster Creeks", "Ride", 27.3, 60, "Lanes, sea wall", True, (51.76, 0.92), 160, 18,
          "Quiet lanes and a sea wall around the oyster creeks; the sea wall section is gated at high tide.",
          ["Village pub", "Creek bridge", "Sea wall gate", "Oyster sheds"],
          ["Walk bikes on the sea wall when it is busy.", "The gate is locked on tides above 4.5 m."]),
    Route("chalk-headland", "Chalk Headland Circuit", "Walk", 12.6, 290, "Grass downland", False, (50.745, 0.24), 230, 19,
          "Up onto the downs, along the chalk edge and down to the beach for the return along the promenade.",
          ["Beach huts", "Downland gate", "Trig point", "Cliff edge path", "Promenade"],
          ["Keep well back from the cliff edge; it falls without warning.", "Exposed in westerlies: see seasons & wind."]),
    Route("wadden-200", "Wadden 200", "Ride", 198.0, 30, "Tarmac, dyke paths", False, (53.18, 5.4), 45, 20,
          "A long day or a relaxed weekend along the sea dykes, with ferries to two islands as optional extras.",
          ["City station", "Dyke road", "Ferry port", "Island loop", "Fishing village", "Return station"],
          ["Headwind is the real climb. Check the forecast and ride it with the wind behind you.",
           "Water taps at every ferry port; few shops on the dyke sections."]),
]

GUIDES = [
    ("first-tidal-walk", "Your first tidal walk", ["Tidal routes look easy on a map and are serious on the ground.",
     "Pick a route with a fixed path inland, check the planner for the day, and turn around at the time you set at home, not the time you feel like.",
     "Tell someone your route and your turn-around time."]),
    ("reading-gpx", "Using our GPX files", ["Every route has a GPX track you can load into a phone app or bike computer.",
     "Tracks are recorded on the ground and smoothed to remove GPS wander. Elevation comes from the same recording.",
     "If a path has moved since we surveyed it, follow the signs on the ground and tell us about it."]),
    ("wind-and-bikes", "Riding with the wind", ["On a flat coast the wind decides the day.",
     "Plan loops so the headwind comes first while legs are fresh, or pick a point-to-point route with a train home.",
     "A 25 km/h headwind roughly doubles the effort on a dyke road."]),
    ("winter-coast", "The coast in winter", ["Winter is the best time for birds and the worst time for daylight.",
     "Shorten routes to fit four hours of good light, carry a head torch, and expect closed cafés.",
     "Storm surges can close dyke paths at short notice."]),
]


def esc(text: str) -> str:
    """HTML-escape a string."""
    return html.escape(text, quote=True)


def track(r: Route) -> list[tuple[float, float, float]]:
    """Return a deterministic (lat, lon, elevation_m) track whose length roughly matches the route distance."""
    rnd = random.Random(r.seed)
    n = max(60, int(r.km * 10))
    step_km = r.km / n
    lat, lon = r.start
    head = math.radians(r.heading)
    pts = []
    ele = 3.0 + rnd.random() * 5
    loop = r.slug.endswith("loop") or "circuit" in r.slug or r.mode == "Walk"
    for i in range(n + 1):
        turn = math.pi * 2 / n if loop else 0.0
        head += turn + rnd.uniform(-0.12, 0.12)
        lat += step_km / 111.0 * math.cos(head)
        lon += step_km / (111.0 * math.cos(math.radians(lat))) * math.sin(head)
        ele += rnd.uniform(-1.0, 1.0) * r.climb_hint / n * 6 + math.sin(i / n * math.pi * 3) * r.climb_hint / n * 2
        ele = max(0.0, ele)
        pts.append((lat, lon, ele))
    raw = [p[2] for p in pts]
    smooth = [sum(raw[max(0, i - 6):i + 7]) / len(raw[max(0, i - 6):i + 7]) for i in range(len(raw))]
    lo, hi = min(smooth), max(smooth)
    top = max(6.0, r.climb_hint * 0.35)
    return [(la, lo_, 2.0 + (e - lo) / ((hi - lo) or 1.0) * top) for (la, lo_, _), e in zip(pts, smooth)]


def stats(pts: list[tuple[float, float, float]]) -> tuple[int, int, int]:
    """Return total climb, maximum and minimum elevation in metres."""
    climb = sum(max(0.0, b[2] - a[2]) for a, b in zip(pts, pts[1:]))
    return round(climb), round(max(p[2] for p in pts)), round(min(p[2] for p in pts))


def gpx(r: Route, pts: list[tuple[float, float, float]]) -> str:
    """Return a GPX 1.1 document for a route."""
    body = "\n".join(f'      <trkpt lat="{la:.6f}" lon="{lo:.6f}"><ele>{e:.1f}</ele></trkpt>' for la, lo, e in pts)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="{BRAND} atlas" '
            f'xmlns="http://www.topografix.com/GPX/1/1">\n  <metadata><name>{esc(r.name)}</name>'
            f'<desc>{esc(r.summary)}</desc></metadata>\n  <trk><name>{esc(r.name)}</name><type>{r.mode.lower()}</type>\n'
            f'    <trkseg>\n{body}\n    </trkseg>\n  </trk>\n</gpx>\n')


def profile_svg(r: Route, pts: list[tuple[float, float, float]]) -> str:
    """Return an inline SVG elevation profile."""
    w, h = 640, 160
    top = max(p[2] for p in pts) + 5
    coords = " ".join(f"{i / (len(pts) - 1) * w:.1f},{h - p[2] / top * (h - 20):.1f}" for i, p in enumerate(pts))
    return (f'<svg class="profile" viewBox="0 0 {w} {h}" role="img" aria-label="Elevation profile of {esc(r.name)}">'
            f'<polygon points="0,{h} {coords} {w},{h}" fill="#cfe6e3"/><polyline points="{coords}" fill="none" '
            f'stroke="#0d6e6e" stroke-width="2"/><text x="6" y="14" font-size="11" fill="#355">{round(top)} m</text>'
            f'<text x="{w - 6}" y="{h - 6}" font-size="11" fill="#355" text-anchor="end">{r.km:g} km</text></svg>')


def map_svg(r: Route, pts: list[tuple[float, float, float]]) -> str:
    """Return an inline SVG sketch map of the track on a grid."""
    w, h = 640, 380
    lats, lons = [p[0] for p in pts], [p[1] for p in pts]
    la0, la1, lo0, lo1 = min(lats), max(lats), min(lons), max(lons)
    span = max(la1 - la0, (lo1 - lo0) * math.cos(math.radians(la0)), 1e-6)
    sx = (w - 60) / span
    xy = [((lo - lo0) * math.cos(math.radians(la0)) * sx + 30, h - 30 - (la - la0) * sx) for la, lo, _ in pts]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    grid = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}"/>' for x in range(0, w, 64)) + \
        "".join(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}"/>' for y in range(0, h, 64))
    sx0, sy0 = xy[0]
    return (f'<svg class="map" viewBox="0 0 {w} {h}" role="img" aria-label="Sketch map of {esc(r.name)}">'
            f'<rect width="{w}" height="{h}" fill="#e8f2f1"/><g stroke="#d3e4e2" stroke-width="1">{grid}</g>'
            f'<polyline points="{line}" fill="none" stroke="#c2462e" stroke-width="3" stroke-linejoin="round"/>'
            f'<circle cx="{sx0:.1f}" cy="{sy0:.1f}" r="6" fill="#0d6e6e"/>'
            f'<text x="{sx0 + 10:.1f}" y="{sy0 - 8:.1f}" font-size="12" fill="#123">Start</text></svg>')


def page(path: str, title: str, body: str, description: str, active: str = "") -> None:
    """Write one HTML page with the sidebar layout."""
    nav = "".join(f'<li><a href="/{href}"{" class=\"on\"" if href == active else ""}>{label}</a></li>' for href, label in NAV)
    full_title = BRAND if title == BRAND else f"{title} | {BRAND}"
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(description)}">
<title>{esc(full_title)}</title>
<link rel="stylesheet" href="{ASSETS}/atlas.css">
<link rel="icon" href="{ASSETS}/favicon.svg" type="image/svg+xml">
</head>
<body>
<div class="shell">
<aside class="side"><a class="logo" href="/index.html"><span class="wave" aria-hidden="true">≈</span> {BRAND}</a>
<p class="sub">{TAGLINE}</p><nav aria-label="Sections"><ul>{nav}</ul></nav>
<p class="side-note">Routes are checked on the ground at least once a year. Last full survey: autumn 2026.</p></aside>
<main class="content" id="content">
{body}
<footer class="legal"><a href="/survey.html">How we survey</a><a href="/privacy.html">Privacy</a><a href="/terms.html">Use of routes</a><span>© {BRAND} atlas</span></footer>
</main>
</div>
<script src="{ASSETS}/atlas.js"></script>
</body>
</html>
"""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)


def build_routes() -> None:
    """Write the routes index, route pages and GPX files."""
    gdir = os.path.join(ROOT, "assets", SLUG, "gpx")
    os.makedirs(gdir, exist_ok=True)
    rows = []
    for r in ROUTES:
        pts = track(r)
        climb, top, low = stats(pts)
        with open(os.path.join(gdir, f"{r.slug}.gpx"), "w", encoding="utf-8") as f:
            f.write(gpx(r, pts))
        hours = r.km / (4.2 if r.mode == "Walk" else 17.0) + climb / (500 if r.mode == "Walk" else 900)
        rows.append(f'<tr data-mode="{r.mode}" data-km="{r.km}" data-tidal="{"yes" if r.tidal else "no"}"><td><a href="/routes/{r.slug}.html">{esc(r.name)}</a></td>'
                    f'<td>{r.mode}</td><td class="num">{r.km:g} km</td><td class="num">{climb} m</td><td>{"Tidal" if r.tidal else "—"}</td></tr>')
        stops = "".join(f"<li>{esc(s)}</li>" for s in r.stops)
        notes = "".join(f"<li>{esc(n)}</li>" for n in r.notes)
        tidal = ('<div class="warn"><strong>Tidal route.</strong> Parts of this route are cut off around high water. '
                 'Work out a safe window in the <a href="/planner.html">tide planner</a> before you go.</div>') if r.tidal else ""
        body = f"""<p class="path"><a href="/routes.html">Routes</a> › {esc(r.name)}</p>
<h1>{esc(r.name)}</h1><p class="intro">{esc(r.summary)}</p>{tidal}
<dl class="facts"><div><dt>Type</dt><dd>{r.mode}</dd></div><div><dt>Distance</dt><dd>{r.km:g} km</dd></div><div><dt>Climb</dt><dd>{climb} m</dd></div>
<div><dt>Highest</dt><dd>{top} m</dd></div><div><dt>Surface</dt><dd>{esc(r.surface)}</dd></div><div><dt>Allow</dt><dd>{hours:.1f} h</dd></div></dl>
{map_svg(r, pts)}
<h2>Elevation</h2>{profile_svg(r, pts)}
<p><a class="btn" href="{ASSETS}/gpx/{r.slug}.gpx" download>Download GPX track</a> <span class="small">{len(pts)} points · recorded and smoothed</span></p>
<h2>Waypoints</h2><ol class="stops">{stops}</ol><h2>Know before you go</h2><ul>{notes}</ul>"""
        page(f"routes/{r.slug}.html", r.name, body, r.summary, "routes.html")
    body = f"""<h1>Routes</h1><p class="intro">{len(ROUTES)} surveyed routes: short tidal walks to a two-day ride. Every route has a GPX track and an elevation profile.</p>
<div class="filter" data-route-filter><label>Type <select name="mode"><option value="">All</option><option>Walk</option><option>Ride</option></select></label>
<label>Max distance <select name="km"><option value="">Any</option><option value="15">15 km</option><option value="50">50 km</option><option value="100">100 km</option></select></label>
<label><input type="checkbox" name="tidal"> Hide tidal routes</label><span class="count"></span></div>
<table class="list"><thead><tr><th>Route</th><th>Type</th><th class="num">Distance</th><th class="num">Climb</th><th>Tide</th></tr></thead><tbody>{"".join(rows)}</tbody></table>"""
    page("routes.html", "Routes", body, "Surveyed coastal walking and cycling routes with GPX tracks.", "routes.html")


def build_pages() -> None:
    """Write the home, planner, tides, conditions, gear, guides, about, survey, legal and 404 pages."""
    feat = "".join(f'<li><a href="/routes/{r.slug}.html">{esc(r.name)}</a><span>{r.mode} · {r.km:g} km</span><p>{esc(r.summary)}</p></li>'
                   for r in ROUTES[:4])
    home = f"""<section class="lead"><h1>Walk and ride the edge of the land.</h1>
<p class="intro">{BRAND} is an independent atlas of coastal routes. Every route is surveyed on the ground, timed against real tides and published with a GPX track.</p>
<p><a class="btn" href="/routes.html">Browse routes</a> <a class="btn ghost" href="/planner.html">Plan around the tide</a></p></section>
<h2>Start here</h2><ul class="cards">{feat}</ul>
<div class="cols"><section><h2>Why tides matter</h2><p>Three of our routes cross ground that the sea covers twice a day. We publish safe windows and explain how to read a tide table yourself.</p><p><a href="/tides.html">Reading tides</a></p></section>
<section><h2>Gear lists</h2><p>Printable lists for a day walk, a day ride and an overnight ride.</p><p><a href="/gear.html">Gear lists</a></p></section></div>"""
    page("index.html", BRAND, home, f"{BRAND}: an independent atlas of surveyed coastal walking and cycling routes with GPX tracks.", "index.html")
    tidal_opts = "".join(f'<option value="{r.slug}">{esc(r.name)}</option>' for r in ROUTES if r.tidal)
    planner = f"""<h1>Tide planner</h1><p class="intro">Enter the time of high water from your local tide table. The planner shows when each tidal route is safe to start and when you must be off the tidal section.</p>
<form class="planner" data-planner><label>Route <select name="route">{tidal_opts}</select></label>
<label>High water <input type="time" name="hw" value="14:20"></label><label>Your pace <select name="pace"><option value="1">Usual</option><option value="1.3">Relaxed</option><option value="0.85">Brisk</option></select></label>
<output class="result"></output></form>
<div class="warn">The planner is a planning aid, not a safety device. Weather, surges and wind can bring the sea in early. If in doubt, do not cross.</div>
<h2>How the windows are worked out</h2><p>For each tidal section we recorded the water level at which the path floods and the time it takes to walk or ride it at a usual pace. The safe window ends early enough that you are off the section with a one-hour margin.</p>"""
    page("planner.html", "Tide planner", planner, "Work out safe start times for tidal routes from the time of high water.", "planner.html")
    page("tides.html", "Reading tides", """<h1>Reading a tide table</h1><p class="intro">Ten minutes with a tide table is the most useful preparation for a coastal day.</p>
<h2>High and low water</h2><p>Most coasts have two high and two low waters a day, about 6 hours 12 minutes apart. Times shift later by roughly 50 minutes each day.</p>
<h2>Springs and neaps</h2><p>Around new and full moon, tides are bigger (springs): higher highs, lower lows and faster flows. A week later they are smaller (neaps). Tidal paths flood sooner on springs.</p>
<h2>The rule of twelfths</h2><table class="list"><thead><tr><th>Hour after low water</th><th class="num">Share of the rise</th></tr></thead><tbody>
<tr><td>1st</td><td class="num">1/12</td></tr><tr><td>2nd</td><td class="num">2/12</td></tr><tr><td>3rd</td><td class="num">3/12</td></tr><tr><td>4th</td><td class="num">3/12</td></tr><tr><td>5th</td><td class="num">2/12</td></tr><tr><td>6th</td><td class="num">1/12</td></tr></tbody></table>
<p>The middle two hours bring half the water. That is when causeways disappear fastest.</p>
<h2>Surge and wind</h2><p>Onshore gales and low pressure raise the sea above the predicted level. Add a margin on stormy days or choose an inland route.</p>""",
         "How to read a tide table, springs and neaps, and the rule of twelfths.", "tides.html")
    page("conditions.html", "Seasons & wind", """<h1>Seasons and wind</h1><p class="intro">What to expect on the coast through the year.</p>
<table class="list"><thead><tr><th>Season</th><th>Daylight</th><th>Typical wind</th><th>Notes</th></tr></thead><tbody>
<tr><td>Spring</td><td>11–15 h</td><td>Variable, often cold north-easterly</td><td>Ground-nesting birds: dogs on leads on marsh routes.</td></tr>
<tr><td>Summer</td><td>15–17 h</td><td>Light sea breezes in the afternoon</td><td>Busy car parks; forest roads may close for fire risk.</td></tr>
<tr><td>Autumn</td><td>10–13 h</td><td>Westerly, gusty</td><td>Best light; first storm surges.</td></tr>
<tr><td>Winter</td><td>7–9 h</td><td>Strong westerlies</td><td>Short days, closed cafés, superb birdwatching.</td></tr></tbody></table>
<h2>Wind on a flat coast</h2><p>On dyke roads the wind is the climb. See <a href="/guides/wind-and-bikes.html">riding with the wind</a> for loop planning.</p>""",
         "Daylight, wind and seasonal notes for coastal routes.", "conditions.html")
    lists = {"day-walk": ["Waterproof jacket", "Warm layer", "1 litre of water per 10 km", "Snacks", "Phone with the GPX loaded",
                          "Paper map of the area", "Tide times written down", "Sun cream and hat", "Small first-aid kit"],
             "day-ride": ["Helmet", "Lights front and rear", "Spare tube and pump", "Tyre levers and multitool", "Two bottles",
                          "Windproof", "Food every hour", "Lock for café stops", "Phone and GPX"],
             "overnight-ride": ["Everything from the day ride list", "Sleeping bag rated for the night temperature", "Mat",
                                "Shelter or booking confirmation", "Stove or a plan for dinner", "Power bank", "Chain lube", "Spare brake pads"]}
    cdir = os.path.join(ROOT, "assets", SLUG, "lists")
    os.makedirs(cdir, exist_ok=True)
    blocks = []
    for key, items in lists.items():
        title = key.replace("-", " ").capitalize()
        with open(os.path.join(cdir, f"{key}.txt"), "w", encoding="utf-8") as f:
            f.write(f"{BRAND} gear list: {title}\n" + "".join(f"[ ] {i}\n" for i in items))
        blocks.append(f'<section><h2>{title}</h2><ul class="check">{"".join(f"<li>{esc(i)}</li>" for i in items)}</ul>'
                      f'<p><a href="{ASSETS}/lists/{key}.txt" download>Download as text</a></p></section>')
    page("gear.html", "Gear lists", '<h1>Gear lists</h1><p class="intro">What we carry on survey days.</p><div class="cols">' + "".join(blocks) + "</div>",
         "Printable gear lists for coastal walks and rides.", "gear.html")
    items = "".join(f'<li><a href="/guides/{s}.html">{esc(t)}</a><p>{esc(p[0])}</p></li>' for s, t, p in GUIDES)
    page("guides.html", "Guides", f'<h1>Guides</h1><ul class="cards">{items}</ul>', "Guides to tidal walking, GPX files, wind and winter on the coast.", "guides.html")
    for s, t, paras in GUIDES:
        page(f"guides/{s}.html", t, f'<p class="path"><a href="/guides.html">Guides</a> › {esc(t)}</p><h1>{esc(t)}</h1>' + "".join(f"<p>{esc(x)}</p>" for x in paras),
             paras[0], "guides.html")
    page("about.html", "About", f"""<h1>About {BRAND}</h1><p class="intro">A small volunteer team that walks and rides every route before publishing it.</p>
<p>We started by sharing tide-safe walking times with friends and kept going. Today the atlas covers ten routes, from a one-hour causeway walk to a two-day ride along the sea dykes.</p>
<p>The atlas has no adverts and no accounts. Route corrections come in from people who use it; see <a href="/survey.html">how we survey</a>.</p>""",
         f"About the {BRAND} coastal route atlas.", "about.html")
    page("survey.html", "How we survey", """<h1>How we survey</h1><ol class="stops"><li>Walk or ride the route with two GPS units and a written log.</li>
<li>Note every gate, step, surface change and tidal section with the water level that closes it.</li><li>Smooth the track, compare both recordings and remove wander.</li>
<li>Re-check tidal timings on a spring tide.</li><li>Publish, then re-survey at least once a year.</li></ol>
<p>Spotted a change? Corrections are welcome; note the waypoint name and what you saw on the ground.</p>""", "How routes in the atlas are surveyed and checked.")
    page("privacy.html", "Privacy", "<h1>Privacy</h1><p>No cookies, no analytics, no accounts. The server keeps access logs for up to fourteen days for security, then deletes them. GPX downloads are not logged per person.</p>",
         "Privacy notice for the atlas.")
    page("terms.html", "Use of routes", "<h1>Use of routes</h1><p>Routes and tracks are free for personal use. You are responsible for your own safety: conditions on the coast change quickly, paths erode and tides vary with the weather.</p><p>Do not rely on a GPX track or the tide planner alone near the sea.</p>",
         "Terms for using routes and GPX tracks.")
    page("404.html", "Off the map", '<h1>Off the map</h1><p class="intro">This page has been washed away. Head back to the <a href="/routes.html">route list</a>.</p>', "Page not found.")


ATLAS_CSS = """
:root{--sea:#0d6e6e;--deep:#0b2d3a;--sand:#f7f4ee;--text:#1c2a30;--soft:#5d6f75;--rule:#dfe7e6;--warn:#c2462e}
*{box-sizing:border-box}body{margin:0;background:var(--sand);color:var(--text);font:16px/1.6 "Helvetica Neue",Arial,system-ui,sans-serif}
a{color:var(--sea)}.shell{display:grid;grid-template-columns:260px 1fr;min-height:100vh}
.side{background:var(--deep);color:#cfe1e3;padding:28px 22px;position:sticky;top:0;height:100vh;overflow:auto}
.logo{color:#fff;text-decoration:none;font-weight:700;font-size:22px;letter-spacing:.02em}.wave{color:#6fd0c8}
.sub{font-size:13px;color:#9fbcc0;margin:6px 0 26px}.side ul{list-style:none;padding:0;margin:0}
.side li a{display:block;color:#cfe1e3;text-decoration:none;padding:7px 10px;border-radius:6px}
.side li a:hover,.side li a.on{background:#134656;color:#fff}.side-note{font-size:12px;color:#86a4a9;margin-top:30px}
.content{padding:40px clamp(18px,4vw,56px) 30px;max-width:980px}
h1{font-size:clamp(30px,4.4vw,44px);line-height:1.15;margin:0 0 14px;letter-spacing:-.01em}h2{font-size:21px;margin:36px 0 10px}
.intro{font-size:19px;color:var(--soft);max-width:680px}.path{font-size:14px;color:var(--soft)}
.btn{display:inline-block;background:var(--sea);color:#fff;text-decoration:none;padding:9px 16px;border-radius:999px;font-weight:600;margin:4px 6px 4px 0}
.btn.ghost{background:transparent;color:var(--sea);border:2px solid var(--sea)}
.cards{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.cards li{background:#fff;border-radius:10px;padding:16px;box-shadow:0 1px 0 var(--rule)}.cards li a{font-weight:700;font-size:18px}
.cards span{display:block;font-size:13px;color:var(--soft)}.cards p{margin:6px 0 0;font-size:15px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:26px}
.list{width:100%;border-collapse:collapse;background:#fff;border-radius:10px;overflow:hidden}
.list th,.list td{padding:10px 12px;border-bottom:1px solid var(--rule);text-align:left}.list th{background:#eef4f3;font-size:13px;text-transform:uppercase;letter-spacing:.06em}
.num{text-align:right;font-variant-numeric:tabular-nums}
.facts{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin:20px 0}
.facts div{background:#fff;border-radius:8px;padding:10px 12px}.facts dt{font-size:12px;color:var(--soft);text-transform:uppercase}.facts dd{margin:2px 0 0;font-weight:700}
.map,.profile{width:100%;height:auto;border-radius:10px;display:block;margin:10px 0}
.warn{border:2px solid var(--warn);border-radius:10px;padding:12px 16px;background:#fff6f3;margin:18px 0}
.filter,.planner{display:flex;flex-wrap:wrap;gap:12px;align-items:center;background:#fff;padding:14px;border-radius:10px;margin:18px 0}
select,input{font:15px system-ui,sans-serif;padding:6px 8px;border:1px solid #c6d3d2;border-radius:6px}
.result{display:block;width:100%;font-size:18px;font-weight:600;color:var(--deep)}.count,.small{font-size:13px;color:var(--soft)}
.stops li{margin:4px 0}.check{list-style:"☐ "}
.legal{margin-top:60px;padding-top:16px;border-top:1px solid var(--rule);font-size:13px;color:var(--soft);display:flex;flex-wrap:wrap;gap:16px}
.legal a{color:var(--soft)}
@media (max-width:820px){.shell{grid-template-columns:1fr}.side{position:static;height:auto}.side ul{display:flex;flex-wrap:wrap;gap:4px}}
"""

ATLAS_JS = """
document.addEventListener('DOMContentLoaded',function(){
  var f=document.querySelector('[data-route-filter]');
  if(f){var rows=Array.prototype.slice.call(document.querySelectorAll('tr[data-mode]'));
    var apply=function(){var m=f.mode.value,k=parseFloat(f.km.value)||Infinity,t=f.tidal.checked,n=0;
      rows.forEach(function(r){var ok=(!m||r.dataset.mode===m)&&parseFloat(r.dataset.km)<=k&&!(t&&r.dataset.tidal==='yes');
        r.style.display=ok?'':'none';if(ok)n++;});f.querySelector('.count').textContent=n+' routes';};
    f.addEventListener('change',apply);apply();}
  var p=document.querySelector('[data-planner]');
  if(p){var W={'saltmarsh-loop':[-4.5,-2,1.2],'lighthouse-spit':[-4,-1.5,0.8],'causeway-crossing':[-6,-3,1.1],'oyster-creeks':[-5,-1,0.9]};
    var fmt=function(m){m=((m%1440)+1440)%1440;var h=Math.floor(m/60),mm=Math.round(m%60);return (h<10?'0':'')+h+':'+(mm<10?'0':'')+mm;};
    var run=function(){var v=p.hw.value.split(':'),hw=(+v[0])*60+(+v[1]),w=W[p.route.value],pace=+p.pace.value;
      var from=hw+w[0]*60,until=hw+w[1]*60-w[2]*60*(pace-1);
      p.querySelector('.result').textContent='Start the tidal section after '+fmt(from)+' and be off it by '+fmt(until)+'.';};
    p.addEventListener('input',run);p.addEventListener('change',run);run();}
});
"""

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0b2d3a"/>'
           '<path d="M5 13c4-4 7 4 11 0s7 4 11 0M5 20c4-4 7 4 11 0s7 4 11 0" stroke="#6fd0c8" stroke-width="2.4" fill="none"/></svg>\n')


def main() -> None:
    """Rebuild sites/tidewell from scratch."""
    shutil.rmtree(ROOT, ignore_errors=True)
    adir = os.path.join(ROOT, "assets", SLUG)
    os.makedirs(adir)
    for name, text in (("atlas.css", ATLAS_CSS.strip() + "\n"), ("atlas.js", ATLAS_JS.strip() + "\n"), ("favicon.svg", FAVICON)):
        with open(os.path.join(adir, name), "w", encoding="utf-8") as f:
            f.write(text)
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n")
    build_routes()
    build_pages()


if __name__ == "__main__":
    main()
