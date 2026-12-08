#!/usr/bin/env python3
"""Generate the Driftreel self-steal site (documentary streaming service) into sites/driftreel/.

    python3 tools/gen_driftreel.py && python3 tools/embed-site.py driftreel

Why streaming: a self-steal site should explain the traffic seen on the address. Long sessions,
gigabytes downstream and steady TLS on 443 are exactly what a streaming service produces.
The player loads a real HLS master playlist and then asks the viewer to sign in, like any paid service.
BRAND is the only place the name lives. No hostname appears in pages; links are root-relative.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import shutil
from dataclasses import dataclass, field

BRAND = "Driftreel"
SLUG = "driftreel"
TAGLINE = "Independent documentaries, streamed in 4K"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sites", SLUG)
A = f"/assets/{SLUG}"
NAV = [("index.html", "Home"), ("browse.html", "Browse"), ("collections.html", "Collections"),
       ("plans.html", "Plans"), ("devices.html", "Devices"), ("help.html", "Help")]
ISO = {"English": "en", "German": "de", "French": "fr", "Spanish": "es", "Dutch": "nl", "Japanese": "ja", "Italian": "it",
       "Polish": "pl", "Hebrew": "he"}
LADDER = [("240p", 426, 240, 400), ("360p", 640, 360, 800), ("480p", 854, 480, 1400), ("720p", 1280, 720, 3000),
          ("1080p", 1920, 1080, 6000), ("1440p", 2560, 1440, 10000), ("2160p", 3840, 2160, 16000)]


@dataclass
class Title:
    """A film or series in the catalogue."""

    slug: str
    name: str
    year: int
    country: str
    director: str
    minutes: int
    genre: str
    uhd: bool
    synopsis: str
    long: str
    audio: list[str]
    subs: list[str]
    episodes: list[tuple[str, int, str]] = field(default_factory=list)


T = [
    Title("salt-and-iron", "Salt and Iron", 2025, "Norway", "Ingrid Solvang", 94, "Society", True,
          "A year aboard the last steel trawler of a fishing town that is learning to live without fish.",
          "Shot over four seasons, the film follows a crew of six who keep a 1974 trawler working while quotas shrink and the harbour turns into a marina. It is a portrait of craft, debt and stubborn friendship.",
          ["Norwegian", "English (AD)"], ["English", "German", "French", "Spanish"]),
    Title("the-quiet-glacier", "The Quiet Glacier", 2024, "Iceland", "Bragi Hálfdanarson", 78, "Nature", True,
          "Seismic microphones listen to a glacier as it thins, crack by crack, over a single summer.",
          "Using hydrophones and geophones placed by a small research team, the film turns the slow retreat of an outlet glacier into sound. No narration: just the ice, the scientists and the weather.",
          ["Icelandic", "English"], ["English", "German", "Japanese"]),
    Title("night-shift-radio", "Night Shift Radio", 2023, "Portugal", "Marta Correia", 86, "Music", False,
          "Inside a pirate radio station that has broadcast fado to taxi drivers every night since 1989.",
          "Three hosts, one transmitter on a rooftop and a phone line that never stops ringing. The film rides along with the drivers who call in, and the music that keeps them awake.",
          ["Portuguese"], ["English", "Spanish", "French"]),
    Title("orbit-of-small-things", "Orbit of Small Things", 2025, "Germany", "Lukas Brenner", 102, "Science", True,
          "Students build a shoebox-sized satellite and wait two years for a launch slot.",
          "From soldering irons to a clean room in French Guiana, a university team learns how space hardware fails and how a ten-centimetre cube becomes their whole life.",
          ["German", "English"], ["English", "French", "Italian", "Polish"]),
    Title("long-way-to-the-sea", "Long Way to the Sea", 2022, "Mongolia", "Oyun Batbayar", 111, "Nature", True,
          "A river followed from a steppe spring to the Arctic Ocean over 4,000 kilometres.",
          "Herders, ferrymen, a hydropower engineer and a family of fishermen live along one river. Each tells the part of it they know.",
          ["Mongolian", "Russian", "English"], ["English", "German", "French"]),
    Title("the-last-cinema", "The Last Cinema", 2024, "Italy", "Paolo Ferri", 88, "Society", False,
          "A single-screen cinema in the Apennines shows its final season of films to a village of 300.",
          "The projectionist is 79. The audience is often five. The film watches them watch, and asks what a town loses when its screen goes dark.",
          ["Italian"], ["English", "French", "German"]),
    Title("signal-in-the-noise", "Signal in the Noise", 2025, "Netherlands", "Femke de Wit", 97, "Science", True,
          "Radio astronomers spend a winter chasing a repeating burst from deep space.",
          "Between coffee, snow on the dishes and a data pipeline that crashes every Sunday, a small observatory tries to tell a real signal from interference.",
          ["Dutch", "English"], ["English", "German", "French", "Spanish"]),
    Title("hands-of-the-weavers", "Hands of the Weavers", 2023, "Morocco", "Youssef Amrani", 73, "History", False,
          "Three generations of carpet weavers in the Atlas mountains, and the patterns they refuse to sell.",
          "Patterns here are records: births, marriages, droughts. The film follows one carpet from shearing to the loom, and the argument about whether it should ever leave the family.",
          ["Arabic", "Tamazight", "French"], ["English", "French", "Spanish"]),
    Title("finish-line-at-dawn", "Finish Line at Dawn", 2024, "Kenya", "Wanjiru Kamau", 92, "Sport", True,
          "Young runners in a highland training camp, one season before the trials that decide everything.",
          "Five a.m. runs, borrowed shoes and a coach who has seen champions come and go. The film is about the ones who almost make it.",
          ["Swahili", "English"], ["English", "French", "German"]),
    Title("underground-orchestra", "Underground Orchestra", 2025, "Czechia", "Tomáš Novák", 81, "Music", True,
          "A symphony orchestra rehearses in a disused metro station while its concert hall is rebuilt.",
          "Echo, trains, damp and a conductor who decides the station sounds better than the hall. A season of music in the wrong place.",
          ["Czech", "English"], ["English", "German", "Polish"]),
    Title("the-mapmakers", "The Mapmakers", 2022, "Canada", "Claire Tremblay", 99, "History", False,
          "Indigenous cartographers redraw a coastline their grandparents named.",
          "Place names, tides and old survey errors: a community map project becomes a negotiation with the state about who gets to name the land.",
          ["English", "French", "Inuktitut"], ["English", "French"]),
    Title("bread-for-the-city", "Bread for the City", 2023, "Georgia", "Nino Beridze", 76, "Society", False,
          "A twenty-four-hour bakery in Tbilisi and the city that passes through its door.",
          "Shot entirely from behind the counter, the film follows one bakery through a year of elections, weddings and power cuts.",
          ["Georgian", "Russian"], ["English", "German"]),
    Title("tidewater", "Tidewater", 2025, "United Kingdom", "Eleanor Hughes", 0, "Nature", True,
          "A six-part series about the estuaries where rivers meet the sea.",
          "Each episode spends one tide cycle in a different estuary, from salt marshes to oil terminals.",
          ["English"], ["English", "German", "French", "Spanish", "Dutch"],
          [("Salt marsh", 48, "Birds, mud and the farmers who drained it."), ("The working river", 51, "Cranes, dredgers and a port that never sleeps."),
           ("Seagrass", 46, "Divers replant the meadows that once fed the coast."), ("Flood", 52, "A barrier, a storm and the town behind it."),
           ("Night tide", 47, "Eels, poachers and the bailiffs who chase them."), ("Return", 55, "One estuary, forty years after the factory closed.")]),
    Title("kitchen-atlas", "Kitchen Atlas", 2024, "France", "Camille Laurent", 0, "Society", True,
          "Eight home cooks, eight cities, eight dishes that carry a family's migration.",
          "A series filmed in home kitchens, with the cooks narrating their own recipes and the routes that brought them.",
          ["French", "English", "Arabic", "Vietnamese"], ["English", "French", "German"],
          [("Marseille", 38, "Couscous on a Friday."), ("Lyon", 41, "Pho from a market stall recipe."), ("Lille", 36, "A Congolese moambe."),
           ("Toulouse", 39, "Armenian dolma."), ("Nantes", 37, "Senegalese thieboudienne."), ("Paris", 42, "A Lebanese breakfast."),
           ("Bordeaux", 40, "Portuguese bacalhau."), ("Strasbourg", 44, "Turkish lahmacun.")]),
    Title("deep-field", "Deep Field", 2025, "Chile", "Andrés Morales", 0, "Science", True,
          "Four episodes on the observatories of the Atacama desert.",
          "From mirror polishing to the night shift, the series shows what it takes to look further than anyone has before.",
          ["Spanish", "English"], ["English", "Spanish", "German", "Japanese"],
          [("Dry air", 49, "Why the driest desert on Earth sees the most stars."), ("Mirror", 52, "Eight years to polish 8.4 metres of glass."),
           ("Night shift", 47, "Twelve hours, one target, a cloud from nowhere."), ("Data", 50, "Petabytes leave the desert every year.")]),
    Title("voices-of-the-archive", "Voices of the Archive", 2022, "Poland", "Agnieszka Wróbel", 84, "History", False,
          "Restorers recover voices from 1930s wax cylinders found in a farmhouse attic.",
          "Laser scanners, cracked wax and a family that hears a great-grandmother sing for the first time.",
          ["Polish", "Yiddish", "English"], ["English", "German", "Hebrew"]),
]
TBY = {t.slug: t for t in T}
COLLECTIONS = [
    ("cold-places", "Cold places", "Ice, snow and the people who work in it.", ["the-quiet-glacier", "salt-and-iron", "long-way-to-the-sea"]),
    ("sound-and-music", "Sound and music", "Films to watch with good headphones.", ["night-shift-radio", "underground-orchestra", "the-quiet-glacier", "voices-of-the-archive"]),
    ("looking-up", "Looking up", "Space, signals and the patience it takes.", ["orbit-of-small-things", "signal-in-the-noise", "deep-field"]),
    ("everyday-work", "Everyday work", "Bakers, weavers, projectionists and crews.", ["bread-for-the-city", "hands-of-the-weavers", "the-last-cinema", "salt-and-iron"]),
    ("water", "Water", "Rivers, tides and the sea.", ["tidewater", "long-way-to-the-sea", "salt-and-iron"]),
    ("new-this-month", "New this month", "Added in the last four weeks.", ["salt-and-iron", "orbit-of-small-things", "signal-in-the-noise", "tidewater", "deep-field", "underground-orchestra"]),
]
HELP = [
    ("data-usage", "How much data does streaming use?", "Playback",
     "<p>Driftreel adjusts picture quality to your connection every few seconds. The table shows typical use per hour of viewing.</p>"
     "<table><thead><tr><th>Quality</th><th>Resolution</th><th class=n>Per hour</th></tr></thead><tbody>"
     "<tr><td>Data saver</td><td>360p</td><td class=n>0.3 GB</td></tr><tr><td>Standard</td><td>720p</td><td class=n>1.3 GB</td></tr>"
     "<tr><td>HD</td><td>1080p</td><td class=n>2.7 GB</td></tr><tr><td>4K HDR</td><td>2160p</td><td class=n>up to 7.2 GB</td></tr></tbody></table>"
     "<p>Downloads for offline viewing use the same amount once, when the file is saved. Set a quality limit per device in <a href=\"/account.html\">Account → Playback</a>.</p>"),
    ("buffering", "Fixing buffering and low quality", "Playback",
     "<ol><li>Run the connection check on the <a href=\"/devices.html#check\">devices page</a>.</li><li>Move closer to your router or use a cable for TVs.</li>"
     "<li>Pause other large downloads on the same network.</li><li>Restart the app: it re-measures your connection when it starts.</li></ol>"
     "<p>Driftreel streams over a single encrypted connection on port 443, so it works on most office, hotel and mobile networks.</p>"),
    ("network-requirements", "Network requirements", "Playback",
     "<table><thead><tr><th>Quality</th><th class=n>Sustained speed</th></tr></thead><tbody><tr><td>720p</td><td class=n>3 Mbit/s</td></tr>"
     "<tr><td>1080p</td><td class=n>6 Mbit/s</td></tr><tr><td>4K HDR</td><td class=n>16–25 Mbit/s</td></tr></tbody></table>"
     "<p>All video, audio, subtitles and artwork are delivered over HTTPS (TLS 1.3) on TCP port 443. Players keep one connection open for the whole session and fetch the next segments ahead of time, so a two-hour film is one long download rather than many short ones.</p>"),
    ("offline", "Downloading for offline viewing", "Playback",
     "<p>On phones and tablets, tap the download icon on a film or episode. Downloads stay available for 30 days and 48 hours after you start watching. Up to 25 titles per account can be stored at once.</p>"),
    ("subtitles", "Subtitles and audio description", "Playback",
     "<p>Choose subtitles and audio tracks from the speech-bubble menu in the player. Audio description (AD) is available on titles marked AD. Subtitle size and background can be changed in Account → Accessibility.</p>"),
    ("devices-supported", "Supported devices", "Devices",
     "<p>Web browsers (current Chrome, Firefox, Safari, Edge), iOS 16+, Android 10+, Android TV, Apple TV, Fire TV and recent Samsung and LG smart TVs. 4K HDR needs a 4K plan and a 4K HDR device.</p>"),
    ("casting", "Casting to a TV", "Devices",
     "<p>Start a film on your phone and tap the cast icon. The TV fetches the stream directly, so your phone can go to sleep without stopping playback.</p>"),
    ("sharing", "Profiles and sharing", "Account",
     "<p>Plans include up to five profiles. The number of screens that can play at the same time depends on the plan. Sharing outside your household is not allowed by the <a href=\"/terms.html\">terms</a>.</p>"),
    ("billing", "Billing and payment", "Account",
     "<p>Plans renew monthly or yearly on the date you joined. We accept major cards and gift codes. Prices include VAT where it applies.</p>"),
    ("cancel", "Cancelling your plan", "Account",
     "<p>Cancel any time in Account → Plan. You keep access until the end of the billing period. Downloads are removed when access ends.</p>"),
    ("filmmakers", "Submitting a film", "Filmmakers",
     "<p>We review feature and series documentaries completed in the last three years. See <a href=\"/filmmakers.html\">for filmmakers</a> for delivery specifications.</p>"),
    ("security", "Keeping your account safe", "Account",
     "<p>Use a unique password and turn on sign-in codes in Account → Security. Sign out of all devices from the same page if you lose a phone.</p>"),
]

CSS = """
:root{--bg:#0e0f12;--panel:#17191e;--line:#262a31;--text:#e9e6df;--dim:#9a9a96;--accent:#e8b04a;--accent2:#d0643c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 Inter,"Segoe UI",Roboto,system-ui,sans-serif}
a{color:var(--text)}a:hover{color:var(--accent)}
.bar{position:sticky;top:0;z-index:5;background:rgba(14,15,18,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.bar .in{max-width:1320px;margin:0 auto;padding:12px 24px;display:flex;align-items:center;gap:26px;flex-wrap:wrap}
.brand{font-weight:800;letter-spacing:.18em;text-transform:uppercase;text-decoration:none;color:var(--accent);font-size:18px}
.bar nav{display:flex;gap:18px;flex-wrap:wrap;font-size:14px}.bar nav a{text-decoration:none;color:var(--dim)}.bar nav a.cur{color:var(--text)}
.bar .act{margin-left:auto;display:flex;gap:10px}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--accent);color:#16120a;text-decoration:none;font-weight:700;padding:10px 18px;border-radius:4px;border:0;cursor:pointer;font-size:15px}
.btn.alt{background:transparent;color:var(--text);border:1px solid #3a3e46}.btn:hover{color:#16120a;filter:brightness(1.08)}.btn.alt:hover{color:var(--accent)}
main{max-width:1320px;margin:0 auto;padding:28px 24px 64px}
.hero{position:relative;border-radius:8px;overflow:hidden;min-height:440px;display:flex;align-items:flex-end;margin-bottom:34px}
.hero svg{position:absolute;inset:0;width:100%;height:100%}.hero .txt{position:relative;padding:40px;max-width:640px;background:linear-gradient(90deg,rgba(0,0,0,.65),transparent)}
h1{font-size:clamp(30px,4.6vw,56px);line-height:1.05;margin:0 0 14px;letter-spacing:-.02em}h2{font-size:22px;margin:38px 0 14px}
.muted{color:var(--dim)}.small{font-size:13px;color:var(--dim)}
.row{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(200px,1fr);gap:14px;overflow-x:auto;padding-bottom:8px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:18px}
.tile{text-decoration:none;display:block}.tile svg{width:100%;height:auto;border-radius:6px;display:block;transition:transform .15s}
.tile:hover svg{transform:translateY(-3px)}.tile b{display:block;margin-top:8px;font-size:15px}.tile span{font-size:13px;color:var(--dim)}
.detail{display:grid;grid-template-columns:320px 1fr;gap:40px;align-items:start}.detail svg{width:100%;height:auto;border-radius:8px}
.tags span{display:inline-block;border:1px solid #3a3e46;border-radius:3px;font-size:12px;padding:3px 7px;margin:0 6px 6px 0;color:var(--dim)}
.tags .k{border-color:var(--accent);color:var(--accent)}
table{width:100%;border-collapse:collapse;background:var(--panel);border-radius:6px;overflow:hidden;font-size:15px}
th,td{padding:11px 14px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--dim);font-weight:600;font-size:13px;text-transform:uppercase;letter-spacing:.06em}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.eps li{display:grid;grid-template-columns:44px 1fr 70px;gap:12px;padding:12px 0;border-bottom:1px solid var(--line)}.eps{list-style:none;padding:0}
.eps .no{color:var(--accent);font-weight:700}
.plans{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}
.plan{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:24px}.plan.hi{border-color:var(--accent)}
.plan .price{font-size:34px;font-weight:800}.plan ul{padding-left:18px;color:var(--dim)}
.search{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 24px}
input,select{background:var(--panel);color:var(--text);border:1px solid #3a3e46;border-radius:4px;padding:9px 11px;font:15px system-ui,sans-serif}
.player{position:relative;background:#000;border-radius:8px;overflow:hidden;aspect-ratio:16/9}
.player svg.poster{position:absolute;inset:0;width:100%;height:100%;opacity:.55}
.player .ui{position:absolute;left:0;right:0;bottom:0;padding:14px 18px;background:linear-gradient(transparent,rgba(0,0,0,.8));display:flex;gap:14px;align-items:center;font-size:14px}
.player .track{flex:1;height:4px;background:#444;border-radius:2px;position:relative}.player .track i{position:absolute;left:0;top:0;bottom:0;width:0;background:var(--accent);border-radius:2px}
.player .gate{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:12px;padding:20px}
.player .gate[hidden]{display:none}.log{font:12px/1.6 ui-monospace,Menlo,Consolas,monospace;color:var(--dim);background:var(--panel);border-radius:6px;padding:12px;white-space:pre-wrap;min-height:60px}
.form{max-width:420px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:26px}.form label{display:block;margin:12px 0 4px;font-size:14px;color:var(--dim)}
.form input{width:100%}.err{color:var(--accent2);min-height:22px;font-size:14px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:26px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:20px}
.foot{border-top:1px solid var(--line);color:var(--dim);font-size:14px}.foot .in{max-width:1320px;margin:0 auto;padding:30px 24px;display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:18px}
.foot a{color:var(--dim);text-decoration:none;display:block;margin:4px 0}.foot b{color:var(--text)}
@media (max-width:760px){.detail{grid-template-columns:1fr}.hero{min-height:360px}.hero .txt{padding:22px}.bar .act{margin-left:0}}
"""

JS = r"""
(function(){
  function $(s,r){return (r||document).querySelector(s)}
  var cat=$('[data-catalog]');
  if(cat){fetch('/assets/driftreel/catalog.json').then(function(r){return r.json()}).then(function(items){
    var q=$('[name=q]'),g=$('[name=genre]'),k=$('[name=uhd]'),out=$('[data-count]');
    function draw(){var s=(q.value||'').toLowerCase(),n=0;cat.innerHTML='';
      items.forEach(function(t){if(g.value&&t.genre!==g.value)return;if(k.checked&&!t.uhd)return;
        if(s&&(t.name+' '+t.director+' '+t.country+' '+t.synopsis).toLowerCase().indexOf(s)<0)return;n++;
        var a=document.createElement('a');a.className='tile';a.href='/films/'+t.slug+'.html';
        a.innerHTML='<img src="/assets/driftreel/posters/'+t.slug+'.svg" alt="" width="200" height="300" style="width:100%;height:auto;border-radius:6px"><b></b><span></span>';
        a.querySelector('b').textContent=t.name;a.querySelector('span').textContent=t.year+' · '+t.country+(t.uhd?' · 4K':'');cat.appendChild(a);});
      out.textContent=n+' titles';}
    [q,g,k].forEach(function(e){e.addEventListener('input',draw)});draw();});}
  var pl=$('[data-player]');
  if(pl){var slug=new URLSearchParams(location.search).get('t')||pl.dataset.default,log=$('.log'),gate=$('.gate',pl);
    function w(m){log.textContent+=m+'\n'}
    var title=$('[data-title]');if(title)title.textContent=(pl.dataset.names?JSON.parse(pl.dataset.names)[slug]:'')||'';
    w('session: probing bandwidth…');var t0=performance.now();
    fetch('/stream/'+slug+'/master.m3u8',{cache:'no-store'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.text()}).then(function(m){
      var ms=Math.max(1,performance.now()-t0),lines=m.split('\n'),v=lines.filter(function(l){return l.indexOf('#EXT-X-STREAM-INF')===0});
      w('manifest: '+v.length+' renditions, '+m.length+' bytes in '+ms.toFixed(0)+' ms');
      var est=(m.length*8/ms).toFixed(1);w('estimate: '+est+' kbit/s (manifest only, refining on first segment)');
      v.forEach(function(l){var b=/BANDWIDTH=(\d+)/.exec(l),res=/RESOLUTION=(\d+x\d+)/.exec(l);w('  '+(res?res[1]:'?')+' @ '+(b?(b[1]/1e6).toFixed(1):'?')+' Mbit/s')});
      var pick=v.length>3?lines[lines.indexOf(v[3])+1]:'720p/index.m3u8';
      return fetch('/stream/'+slug+'/'+pick,{cache:'no-store'}).then(function(r){w('rendition '+pick+': HTTP '+r.status+' — a signed-in session is required');gate.hidden=false;});
    }).catch(function(e){w('manifest error: '+e.message);gate.hidden=false;});}
  var f=$('[data-signin]');
  if(f){f.addEventListener('submit',function(e){e.preventDefault();var b=f.querySelector('button');b.disabled=true;b.textContent='Checking…';
    setTimeout(function(){$('.err',f).textContent='That email and password do not match an account.';b.disabled=false;b.textContent='Sign in';},900);});}
  var chk=$('[data-check]');
  if(chk){chk.addEventListener('click',function(){var o=$('[data-check-out]');o.textContent='Measuring…';var t0=performance.now();
    fetch('/assets/driftreel/catalog.json?'+Date.now(),{cache:'no-store'}).then(function(r){return r.text()}).then(function(t){
      var ms=performance.now()-t0;o.textContent='Round trip '+ms.toFixed(0)+' ms. The app measures throughput on the first video segment and picks a quality automatically.';});});}
})();
"""


def esc(s: str) -> str:
    """HTML-escape a string."""
    return html.escape(s, quote=True)


def hue(slug: str) -> int:
    """Return a stable hue for a slug."""
    return int(hashlib.sha256(slug.encode()).hexdigest()[:4], 16) % 360


def poster(t: Title, w: int = 200, h: int = 300) -> str:
    """Return a standalone SVG poster for a title."""
    a, b = hue(t.slug), (hue(t.slug) + 40) % 360
    words = t.name.upper().split()
    lines, cur = [], ""
    for word in words:
        if len(cur) + len(word) > 11 and cur:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    lines.append(cur)
    text = "".join(f'<text x="16" y="{h - 70 - (len(lines) - 1 - i) * 24}" font-family="Inter,Arial,sans-serif" '
                   f'font-size="21" font-weight="800" fill="#fff" letter-spacing="1">{esc(line)}</text>' for i, line in enumerate(lines))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs><linearGradient id="p" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="hsl({a},45%,32%)"/>'
            f'<stop offset="1" stop-color="hsl({b},55%,12%)"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#p)"/>'
            f'<circle cx="{w * 0.72:.0f}" cy="{h * 0.3:.0f}" r="{w * 0.36:.0f}" fill="hsl({a},60%,60%)" opacity=".18"/>'
            f'<path d="M0 {h * 0.62:.0f} Q {w * 0.5:.0f} {h * 0.5:.0f} {w} {h * 0.6:.0f} V {h} H 0 Z" fill="#000" opacity=".35"/>'
            f'{text}<text x="16" y="{h - 40}" font-family="Inter,Arial,sans-serif" font-size="11" fill="#ddd">{esc(t.director.upper())}</text>'
            f'<text x="16" y="{h - 20}" font-family="Inter,Arial,sans-serif" font-size="11" fill="#e8b04a">{t.year}{" · 4K HDR" if t.uhd else ""}</text></svg>\n')


def img(t: Title) -> str:
    """Return an <img> tag for a title poster."""
    return f'<img src="{A}/posters/{t.slug}.svg" alt="{esc(t.name)} poster" width="200" height="300" style="width:100%;height:auto;border-radius:6px">'


def tile(t: Title) -> str:
    """Return a catalogue tile linking to a title."""
    meta = f"{t.year} · {t.country}" + (f" · {len(t.episodes)} episodes" if t.episodes else f" · {t.minutes} min")
    return f'<a class="tile" href="/films/{t.slug}.html">{img(t)}<b>{esc(t.name)}</b><span>{meta}</span></a>'


def page(path: str, title: str, body: str, desc: str, cur: str = "") -> None:
    """Write a page with the shared header and footer."""
    nav = "".join(f'<a href="/{h}"{" class=\"cur\"" if h == cur else ""}>{n}</a>' for h, n in NAV)
    full = BRAND if title == BRAND else f"{title} · {BRAND}"
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0e0f12">
<link rel="icon" href="{A}/icon.svg" type="image/svg+xml">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="{A}/app.css">
</head>
<body>
<header class="bar"><div class="in"><a class="brand" href="/index.html">{BRAND}</a><nav aria-label="Primary">{nav}</nav>
<div class="act"><a class="btn alt" href="/signin.html">Sign in</a><a class="btn" href="/plans.html">Start watching</a></div></div></header>
<main>
{body}
</main>
<footer class="foot"><div class="in"><div><b>{BRAND}</b><p>{TAGLINE}.</p></div>
<div><b>Watch</b><a href="/browse.html">Browse</a><a href="/collections.html">Collections</a><a href="/devices.html">Devices</a></div>
<div><b>Company</b><a href="/about.html">About</a><a href="/filmmakers.html">For filmmakers</a><a href="/press.html">Press</a></div>
<div><b>Help</b><a href="/help.html">Help centre</a><a href="/help/data-usage.html">Data usage</a><a href="/account.html">Account</a></div>
<div><b>Legal</b><a href="/terms.html">Terms of use</a><a href="/privacy.html">Privacy</a><a href="/cookies.html">Cookies</a></div></div></footer>
<script src="{A}/app.js" defer></script>
</body>
</html>
"""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(doc)


def write(path: str, text: str) -> None:
    """Write a non-page file under the site root."""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)


def master(t: Title) -> str:
    """Return an HLS master playlist for a title (variant playlists require a signed-in session)."""
    top = len(LADDER) if t.uhd else 5
    out = ["#EXTM3U", "#EXT-X-VERSION:7", "#EXT-X-INDEPENDENT-SEGMENTS",
           f'#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="aac",NAME="{t.audio[0]}",DEFAULT=YES,AUTOSELECT=YES,URI="audio/aac-128/index.m3u8"']
    for lang in t.subs:
        out.append(f'#EXT-X-MEDIA:TYPE=SUBTITLES,GROUP-ID="subs",NAME="{lang}",LANGUAGE="{ISO[lang]}",AUTOSELECT=NO,URI="subs/{ISO[lang]}/index.m3u8"')
    for name, w, h, kbps in LADDER[:top]:
        codec = "hvc1.2.4.L150.B0" if h >= 1440 else "avc1.640028"
        out.append(f'#EXT-X-STREAM-INF:BANDWIDTH={kbps * 1000},AVERAGE-BANDWIDTH={int(kbps * 820)},RESOLUTION={w}x{h},'
                   f'CODECS="{codec},mp4a.40.2",FRAME-RATE=25.000,AUDIO="aac",SUBTITLES="subs"')
        out.append(f"{name}/index.m3u8")
    return "\n".join(out) + "\n"


def build_titles() -> None:
    """Write title pages, posters, manifests and the catalogue JSON."""
    for t in T:
        write(f"assets/{SLUG}/posters/{t.slug}.svg", poster(t))
        write(f"stream/{t.slug}/master.m3u8", master(t))
        tags = f'<span class="k">{t.genre}</span>' + ("<span class=k>4K HDR</span>" if t.uhd else "<span>HD</span>") + \
            f"<span>{t.year}</span><span>{esc(t.country)}</span>" + (f"<span>{t.minutes} min</span>" if t.minutes else f"<span>{len(t.episodes)} episodes</span>")
        eps = ""
        if t.episodes:
            eps = "<h2>Episodes</h2><ol class=eps>" + "".join(
                f'<li><span class=no>{i + 1:02d}</span><div><a href="/watch.html?t={t.slug}"><b>{esc(n)}</b></a><br><span class=small>{esc(d)}</span></div><span class=small>{m} min</span></li>'
                for i, (n, m, d) in enumerate(t.episodes)) + "</ol>"
        more = "".join(tile(TBY[s]) for s in [x.slug for x in T if x.genre == t.genre and x.slug != t.slug][:5])
        body = f"""<div class="detail"><div>{img(t)}</div><div><p class="small"><a href="/browse.html">Browse</a> / {t.genre}</p><h1>{esc(t.name)}</h1>
<div class="tags">{tags}</div><p style="font-size:19px">{esc(t.synopsis)}</p><p class="muted">{esc(t.long)}</p>
<p><a class="btn" href="/watch.html?t={t.slug}">▶ Play</a> <a class="btn alt" href="/plans.html">Add to list</a></p>
<table><tbody><tr><th>Director</th><td>{esc(t.director)}</td></tr><tr><th>Audio</th><td>{esc(", ".join(t.audio))}</td></tr>
<tr><th>Subtitles</th><td>{esc(", ".join(t.subs))}</td></tr><tr><th>Best quality</th><td>{"2160p HDR10 · Dolby Atmos" if t.uhd else "1080p · stereo"}</td></tr>
<tr><th>Data per hour</th><td>{"up to 7.2 GB in 4K, 2.7 GB in HD" if t.uhd else "up to 2.7 GB in HD"}</td></tr></tbody></table></div></div>
{eps}<h2>More {t.genre.lower()}</h2><div class="row">{more}</div>"""
        page(f"films/{t.slug}.html", t.name, body, t.synopsis, "browse.html")
    cat = [{"slug": t.slug, "name": t.name, "year": t.year, "country": t.country, "director": t.director, "genre": t.genre,
            "uhd": t.uhd, "minutes": t.minutes, "episodes": len(t.episodes), "synopsis": t.synopsis} for t in T]
    write(f"assets/{SLUG}/catalog.json", json.dumps(cat, ensure_ascii=False, indent=1) + "\n")
    genres = sorted({t.genre for t in T})
    body = f"""<h1>Browse</h1><p class="muted">{len(T)} films and series from {len({t.country for t in T})} countries.</p>
<form class="search" onsubmit="return false"><input name="q" type="search" placeholder="Search titles, directors, countries" aria-label="Search">
<select name="genre" aria-label="Genre"><option value="">All genres</option>{"".join(f"<option>{g}</option>" for g in genres)}</select>
<label class="small"><input type="checkbox" name="uhd"> 4K only</label><span class="small" data-count></span></form>
<div class="grid" data-catalog>{"".join(tile(t) for t in T)}</div>"""
    page("browse.html", "Browse", body, "Search and filter the full documentary catalogue.", "browse.html")


def build_pages() -> None:
    """Write home, collections, player, plans, devices, help, account and company pages."""
    feature = TBY["salt-and-iron"]
    a = hue(feature.slug)
    hero = (f'<svg viewBox="0 0 1200 500" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="h" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="hsl({a},40%,28%)"/><stop offset="1" stop-color="#07080a"/></linearGradient></defs><rect width="1200" height="500" fill="url(#h)"/>'
            '<path d="M0 360 Q 300 300 600 340 T 1200 330 V500 H0Z" fill="#000" opacity=".45"/><path d="M760 330 h260 l-30 -40 h-60 v-60 h-30 v60 h-110z" fill="#000" opacity=".6"/>'
            '<circle cx="980" cy="120" r="60" fill="#e8b04a" opacity=".25"/></svg>')
    rows = "".join(f'<h2><a href="/collections/{s}.html" style="text-decoration:none">{esc(n)} ›</a></h2><div class="row">{"".join(tile(TBY[x]) for x in items)}</div>'
                   for s, n, _, items in COLLECTIONS[:4])
    body = f"""<section class="hero">{hero}<div class="txt"><p class="small" style="color:#e8b04a">NEW · {feature.genre.upper()} · 4K HDR</p><h1>{esc(feature.name)}</h1>
<p>{esc(feature.synopsis)}</p><p><a class="btn" href="/watch.html?t={feature.slug}">▶ Play</a> <a class="btn alt" href="/films/{feature.slug}.html">Details</a></p></div></section>
<h2>New this month</h2><div class="row">{"".join(tile(TBY[x]) for x in COLLECTIONS[-1][3])}</div>{rows}
<div class="cols" style="margin-top:40px"><div class="card"><h3>Watch anywhere</h3><p class="muted">Phones, tablets, TVs and the web. Start on one, finish on another.</p><a href="/devices.html">Devices</a></div>
<div class="card"><h3>Download and go</h3><p class="muted">Save up to 25 titles for flights and trains.</p><a href="/help/offline.html">How downloads work</a></div>
<div class="card"><h3>Made by filmmakers</h3><p class="muted">Half of every subscription goes to the people who made what you watch.</p><a href="/about.html">About {BRAND}</a></div></div>"""
    page("index.html", BRAND, body, f"{BRAND}: {TAGLINE.lower()}. Films and series from independent filmmakers.", "index.html")
    cards = "".join(f'<a class="card" href="/collections/{s}.html" style="text-decoration:none"><h3>{esc(n)}</h3><p class="muted">{esc(d)}</p><span class=small>{len(i)} titles</span></a>'
                    for s, n, d, i in COLLECTIONS)
    page("collections.html", "Collections", f'<h1>Collections</h1><p class="muted">Hand-picked by our programmers every month.</p><div class="cols">{cards}</div>',
         "Curated collections of documentaries.", "collections.html")
    for s, n, d, items in COLLECTIONS:
        page(f"collections/{s}.html", n, f'<p class="small"><a href="/collections.html">Collections</a></p><h1>{esc(n)}</h1><p class="muted">{esc(d)}</p><div class="grid">{"".join(tile(TBY[x]) for x in items)}</div>',
             d, "collections.html")
    names = json.dumps({t.slug: t.name for t in T}, ensure_ascii=False)
    body = f"""<h1 data-title></h1><div class="player" data-player data-default="salt-and-iron" data-names='{esc(names)}'>
<svg class="poster" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="1600" height="900" fill="#1b1d22"/><circle cx="800" cy="450" r="260" fill="#e8b04a" opacity=".06"/></svg>
<div class="gate" hidden><h2 style="margin:0">Sign in to keep watching</h2><p class="muted">Your plan includes this title in up to 4K HDR.</p><p><a class="btn" href="/signin.html">Sign in</a> <a class="btn alt" href="/plans.html">See plans</a></p></div>
<div class="ui"><span>▶</span><span>00:00</span><div class="track"><i></i></div><span>Auto</span><span>CC</span><span>⛶</span></div></div>
<h2>Playback log</h2><div class="log" aria-live="polite"></div><p class="small">Streaming uses adaptive bitrate over HTTPS. See <a href="/help/data-usage.html">data usage</a>.</p>"""
    page("watch.html", "Watch", body, "Watch documentaries in up to 4K HDR.")
    plans = [("Mobile", "€4.99", ["1 screen at a time", "Phones and tablets", "720p", "10 downloads"], False),
             ("Standard", "€8.99", ["2 screens at a time", "All devices", "1080p", "25 downloads"], True),
             ("Premium", "€12.99", ["4 screens at a time", "All devices", "4K HDR and Dolby Atmos", "25 downloads per device"], False)]
    pl = "".join(f'<div class="plan{" hi" if hi else ""}"><h3>{n}</h3><div class="price">{p}<span class=small> / month</span></div><ul>{"".join(f"<li>{x}</li>" for x in f)}</ul><a class="btn{"" if hi else " alt"}" href="/signin.html">Choose {n}</a></div>'
                 for n, p, f, hi in plans)
    page("plans.html", "Plans", f"""<h1>Choose a plan</h1><p class="muted">No adverts. Cancel any time. Yearly plans get two months free.</p><div class="plans">{pl}</div>
<h2>Compare</h2><table><thead><tr><th></th><th>Mobile</th><th>Standard</th><th>Premium</th></tr></thead><tbody>
<tr><td>Best picture</td><td>720p</td><td>1080p</td><td>2160p HDR</td></tr><tr><td>Typical data per hour</td><td>1.3 GB</td><td>2.7 GB</td><td>up to 7.2 GB</td></tr>
<tr><td>Screens at once</td><td>1</td><td>2</td><td>4</td></tr><tr><td>Profiles</td><td>5</td><td>5</td><td>5</td></tr></tbody></table>""", "Streaming plans and prices.", "plans.html")
    page("devices.html", "Devices", """<h1>Watch on any screen</h1><div class="cols">
<div class="card"><h3>Smart TVs</h3><p class="muted">Samsung (2019+), LG webOS 5+, Android TV, Google TV.</p></div><div class="card"><h3>Streaming players</h3><p class="muted">Apple TV 4K, Fire TV, Chromecast with Google TV.</p></div>
<div class="card"><h3>Phones and tablets</h3><p class="muted">iOS 16+, iPadOS 16+, Android 10+. Downloads available.</p></div><div class="card"><h3>Web</h3><p class="muted">Chrome, Firefox, Safari and Edge. 4K in Edge and Safari on supported hardware.</p></div></div>
<h2 id="check">Connection check</h2><p class="muted">Checks how quickly this device reaches our servers.</p><p><button class="btn" data-check type="button">Run check</button></p><p data-check-out class="small"></p>
<h2>What your connection needs</h2><table><thead><tr><th>Quality</th><th class=n>Speed</th><th class=n>Data per hour</th></tr></thead><tbody>
<tr><td>720p</td><td class=n>3 Mbit/s</td><td class=n>1.3 GB</td></tr><tr><td>1080p</td><td class=n>6 Mbit/s</td><td class=n>2.7 GB</td></tr><tr><td>4K HDR</td><td class=n>16–25 Mbit/s</td><td class=n>up to 7.2 GB</td></tr></tbody></table>""",
         "Supported devices and connection requirements.", "devices.html")
    groups: dict[str, list[tuple[str, str]]] = {}
    for s, q, g, _ in HELP:
        groups.setdefault(g, []).append((s, q))
    hl = "".join(f'<div class="card"><h3>{g}</h3>' + "".join(f'<a href="/help/{s}.html" style="display:block;margin:6px 0">{esc(q)}</a>' for s, q in items) + "</div>"
                 for g, items in groups.items())
    page("help.html", "Help centre", f'<h1>Help centre</h1><p class="muted">Answers to the questions we get most.</p><div class="cols">{hl}</div>', "Help with playback, devices and your account.", "help.html")
    for s, q, g, content in HELP:
        page(f"help/{s}.html", q, f'<p class="small"><a href="/help.html">Help</a> / {g}</p><h1>{esc(q)}</h1><div style="max-width:760px">{content}</div>', q, "help.html")
    page("signin.html", "Sign in", """<h1>Sign in</h1><form class="form" data-signin><label for="e">Email</label><input id="e" type="email" autocomplete="username" required>
<label for="p">Password</label><input id="p" type="password" autocomplete="current-password" required><p class="err"></p><button class="btn" type="submit">Sign in</button>
<p class="small"><a href="/help/security.html">Forgot password?</a> · New here? <a href="/plans.html">Choose a plan</a></p></form>""", "Sign in to your account.")
    page("account.html", "Account", '<h1>Account</h1><p class="muted">Sign in to manage your plan, profiles, playback quality, downloads and devices.</p><p><a class="btn" href="/signin.html">Sign in</a></p>', "Manage your account.")
    page("about.html", "About", f"""<h1>About {BRAND}</h1><p style="font-size:19px;max-width:760px">{BRAND} is a subscription service for independent documentaries. We license films directly from the people who made them and pay half of subscription revenue back to filmmakers, by minutes watched.</p>
<div class="cols"><div class="card"><h3>{len(T)} titles</h3><p class="muted">Added at a pace of four to six per month.</p></div><div class="card"><h3>Mastered for home</h3><p class="muted">Every title is re-graded and re-mixed for TVs and headphones.</p></div><div class="card"><h3>No adverts</h3><p class="muted">Subscribers only. No tracking for advertising.</p></div></div>""",
         f"About {BRAND}.")
    page("filmmakers.html", "For filmmakers", """<h1>For filmmakers</h1><p class="muted" style="max-width:760px">We review documentary features and series completed in the last three years. Programmers answer every submission within eight weeks.</p>
<h2>Delivery specification</h2><table><tbody><tr><th>Picture</th><td>ProRes 4444 XQ or DNxHR 444, UHD 3840×2160 preferred, HDR10 or Dolby Vision</td></tr><tr><th>Sound</th><td>5.1 or Atmos ADM BWF, plus stereo mix and M&E</td></tr>
<tr><th>Captions</th><td>Timed text (TTML or SRT) in the original language</td></tr><tr><th>Upload</th><td>Resumable upload in the filmmaker portal; typical delivery 300–900 GB</td></tr></tbody></table>""",
         "Submission and delivery specifications for filmmakers.")
    page("press.html", "Press", '<h1>Press</h1><p class="muted">Stills, posters and screeners are available to accredited press through the press portal.</p><h2>Recent</h2><ul><li>Salt and Iron premieres on the service in December.</li><li>Tidewater series added in 4K HDR.</li><li>Deep Field wins a festival audience award.</li></ul>', "Press resources.")
    page("terms.html", "Terms of use", "<h1>Terms of use</h1><ol><li>Your plan is for personal, non-commercial viewing in your household.</li><li>Content may not be copied, recorded or redistributed.</li><li>We may change the catalogue; titles can leave the service when licences end.</li><li>You can cancel at any time; access continues to the end of the billing period.</li></ol>", "Terms of use.")
    page("privacy.html", "Privacy", "<h1>Privacy</h1><p>We process account, billing and viewing data to run the service. Viewing history powers your Continue Watching row and is never sold or used for advertising. Server logs are kept for 30 days.</p>", "Privacy policy.")
    page("cookies.html", "Cookies", "<h1>Cookies</h1><p>We use one cookie to keep you signed in and one to remember playback settings. No advertising or analytics cookies.</p>", "Cookies policy.")
    page("404.html", "Not found", '<h1>Scene missing</h1><p class="muted">This page is not in our catalogue. <a href="/browse.html">Browse films</a> instead.</p>', "Page not found.")
    write(f"assets/{SLUG}/app.css", CSS.strip() + "\n")
    write(f"assets/{SLUG}/app.js", JS.strip() + "\n")
    write(f"assets/{SLUG}/icon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#0e0f12"/><path d="M11 8l14 8-14 8z" fill="#e8b04a"/></svg>\n')
    write("site.webmanifest", json.dumps({"name": BRAND, "short_name": BRAND, "start_url": "/index.html", "display": "standalone",
                                          "background_color": "#0e0f12", "theme_color": "#0e0f12",
                                          "icons": [{"src": f"{A}/icon.svg", "sizes": "any", "type": "image/svg+xml"}]}, indent=1) + "\n")
    write("robots.txt", "User-agent: *\nDisallow: /stream/\nDisallow: /account.html\n")


def main() -> None:
    """Rebuild sites/driftreel from scratch."""
    shutil.rmtree(ROOT, ignore_errors=True)
    os.makedirs(ROOT)
    build_titles()
    build_pages()


if __name__ == "__main__":
    main()
