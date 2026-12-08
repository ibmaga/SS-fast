#!/usr/bin/env python3
"""Generate the Lumarack self-steal site (cloud GPU workstations streamed to the browser) into sites/lumarack/.

    python3 tools/gen_lumarack.py && python3 tools/embed-site.py lumarack

Why remote workstations: a remote desktop session is one long TLS connection on 443 carrying tens of Mbit/s down
and a steady stream up for hours, which is what a self-steal address carries. The docs say so in plain words.
BRAND is the only place the name lives. No hostname appears in pages; links are root-relative.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import random
import shutil

BRAND = "Lumarack"
SLUG = "lumarack"
TAGLINE = "GPU workstations in the cloud, streamed to any screen"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sites", SLUG)
A = f"/assets/{SLUG}"
NAV = [("product/workstations.html", "Workstations"), ("product/streaming.html", "Streaming"), ("pricing.html", "Pricing"),
       ("docs.html", "Docs"), ("customers.html", "Customers"), ("status.html", "Status")]
MACHINES = [("v-office", "Office", 4, 16, "—", 0.19, "Email, browsers, office suites, light editing"),
            ("v-design", "Design", 8, 32, "RTX A2000 6 GB", 0.62, "Figma, Photoshop, Illustrator, 2D CAD"),
            ("v-studio", "Studio", 16, 64, "RTX A4000 16 GB", 1.24, "Premiere, DaVinci Resolve, Blender, 3D CAD"),
            ("v-render", "Render", 32, 128, "RTX A6000 48 GB", 2.95, "Unreal, Houdini, heavy simulation, 8K grading")]
REGIONS = [("eu-ams", "Amsterdam", "Europe"), ("eu-fra", "Frankfurt", "Europe"), ("eu-war", "Warsaw", "Europe"),
           ("eu-sto", "Stockholm", "Europe"), ("eu-hel", "Helsinki", "Europe"), ("eu-mad", "Madrid", "Europe"),
           ("us-nyc", "New York", "North America"), ("us-dal", "Dallas", "North America"), ("ap-sgp", "Singapore", "Asia Pacific")]
DOCS = [
    ("getting-started", "Getting started", "Basics",
     "<ol><li>Create a workspace and invite your team.</li><li>Pick a machine type and a region close to you.</li>"
     "<li>Open the session in the browser or the desktop client. The first boot takes about 90 seconds; later starts take 15.</li>"
     "<li>Install your software once: the system disk persists between sessions.</li></ol>"),
    ("network-requirements", "Network requirements", "Basics",
     "<p>A session streams your workstation's display as an adaptive H.265 or AV1 video and sends keyboard, mouse, pen, audio and file "
     "transfers back. Everything is multiplexed over <b>one TLS 1.3 connection to TCP port 443</b>, so sessions work through corporate "
     "firewalls, hotel Wi-Fi and mobile hotspots without extra ports. If UDP 443 is open, the client upgrades to QUIC for lower latency.</p>"
     "<table><thead><tr><th>Profile</th><th class=n>Downstream</th><th class=n>Upstream</th></tr></thead><tbody>"
     "<tr><td>Office, 1080p30</td><td class=n>6–12 Mbit/s</td><td class=n>0.3–0.6 Mbit/s</td></tr>"
     "<tr><td>Design, 1440p60</td><td class=n>20–35 Mbit/s</td><td class=n>0.5–1 Mbit/s</td></tr>"
     "<tr><td>Colour-critical, 4K60 10-bit</td><td class=n>40–80 Mbit/s</td><td class=n>0.5–1.5 Mbit/s</td></tr>"
     "<tr><td>With webcam and microphone</td><td class=n>+0.1 Mbit/s</td><td class=n>+1.5–4 Mbit/s</td></tr></tbody></table>"
     "<p>Typical sessions last a working day. A session idles at a few kbit/s and sends a heartbeat every 15 seconds, so the connection "
     "stays open while you are in a meeting. File sync bursts can briefly use all available bandwidth in either direction; limit it in "
     "Settings → Transfers.</p><p>Round-trip time matters more than bandwidth: below 40 ms feels local, 40–80 ms is fine for design work, "
     "above 100 ms choose a closer <a href=\"/regions.html\">region</a>.</p>"),
    ("clients", "Desktop and mobile clients", "Basics",
     "<p>The browser client needs no installation. Desktop clients add multi-monitor, USB redirection and pen pressure. "
     "See <a href=\"/download.html\">downloads</a> for versions and checksums.</p>"),
    ("multi-monitor", "Multiple monitors", "Using a session",
     "<p>Desktop clients support up to four displays at 4K. Each display is a separate video stream inside the same connection, so bandwidth adds up: plan about 25 Mbit/s per 1440p60 display.</p>"),
    ("file-transfer", "Moving files in and out", "Using a session",
     "<p>Drag files onto the session window, or mount a local folder in the client. Large transfers run in the background and resume after a dropped connection. Workspace storage syncs to the machine at 1–5 Gbit/s inside the data centre.</p>"),
    ("peripherals", "Pens, USB and audio", "Using a session",
     "<p>Wacom and XP-Pen tablets pass through with pressure and tilt. USB redirection supports licence dongles and 3D mice. Audio is 48 kHz stereo Opus, microphone included.</p>"),
    ("shortcuts", "Keyboard shortcuts", "Using a session",
     "<table><tbody><tr><td><code>Ctrl+Alt+Shift+F</code></td><td>Toggle full screen</td></tr><tr><td><code>Ctrl+Alt+Shift+S</code></td><td>Show stream statistics</td></tr>"
     "<tr><td><code>Ctrl+Alt+Shift+Q</code></td><td>Cycle quality preset</td></tr><tr><td><code>Ctrl+Alt+Shift+D</code></td><td>Disconnect (machine keeps running)</td></tr></tbody></table>"),
    ("stream-stats", "Reading stream statistics", "Using a session",
     "<p>The overlay shows bitrate, frame rate, encode and decode time, round-trip time and packet loss. If bitrate drops to the floor and RTT climbs, another device on your network is saturating the uplink.</p>"),
    ("sso", "Single sign-on", "Administration",
     "<p>SAML 2.0 and OIDC with Okta, Microsoft Entra ID and Google Workspace. SCIM provisioning creates and removes seats automatically.</p>"),
    ("policies", "Session policies", "Administration",
     "<p>Admins can disable clipboard, file transfer or USB per group, force watermarking, and set idle shutdown (default 60 minutes) to control cost.</p>"),
    ("api", "REST API", "Administration",
     "<p>Base path <code>/api/v1</code>. Authenticate with a workspace token in the <code>Authorization</code> header.</p>"
     "<table><tbody><tr><td><code>GET /api/v1/status.json</code></td><td>Public service status</td></tr><tr><td><code>GET /api/v1/regions.json</code></td><td>Regions and capacity</td></tr>"
     "<tr><td><code>GET /api/v1/machines</code></td><td>List machines (token)</td></tr><tr><td><code>POST /api/v1/machines/{id}/start</code></td><td>Start a machine (token)</td></tr>"
     "<tr><td><code>POST /api/v1/machines/{id}/stop</code></td><td>Stop a machine (token)</td></tr></tbody></table>"),
    ("troubleshooting", "Troubleshooting a slow session", "Help",
     "<ol><li>Open stream statistics. If RTT is above 100 ms, switch region.</li><li>If packet loss is above 1%, move off Wi-Fi or closer to the router.</li>"
     "<li>If the bitrate is capped, check Settings → Quality: a bandwidth limit may be set.</li><li>Pause cloud backups and large downloads on the same network.</li></ol>"),
]
INCIDENTS = [
    ("2026-11-28-ams-capacity", "Delayed starts for Studio machines in Amsterdam", "28 Nov 2026", "eu-ams", "Minor", "41 min",
     "New Studio machines waited up to 6 minutes to start while a GPU host pool was drained for a driver update. Running sessions were not affected."),
    ("2026-11-14-auth", "Sign-in errors for SSO workspaces", "14 Nov 2026", "global", "Major", "23 min",
     "An expired signing certificate for one identity provider integration rejected SAML responses. Password sign-in was unaffected. The certificate was rotated and monitoring added."),
    ("2026-10-30-fra-network", "Packet loss in Frankfurt", "30 Oct 2026", "eu-fra", "Minor", "18 min",
     "An upstream transit link flapped. Sessions saw packet loss and quality drops until traffic moved to the second provider."),
    ("2026-10-09-sync", "Slow workspace storage sync", "9 Oct 2026", "eu-war", "Minor", "1 h 12 min",
     "A storage node rebuild reduced sync throughput to about 300 Mbit/s. Files were not lost."),
    ("2026-09-21-client", "macOS client crash on wake", "21 Sep 2026", "client", "Minor", "fixed in 4.18.2",
     "The macOS client could crash when the laptop woke with a different external display. Fixed in 4.18.2."),
    ("2026-09-02-dal-power", "Machines stopped in Dallas", "2 Sep 2026", "us-dal", "Major", "52 min",
     "A power event in one data hall stopped running machines. System disks were intact; unsaved work in open applications was lost on 37 machines."),
]
RELEASES = [("4.21.0", "1 Dec 2026", ["AV1 10-bit streams on supported GPUs", "Per-display quality presets", "Faster reconnect after network change"]),
            ("4.20.1", "18 Nov 2026", ["Fix: pen tilt on XP-Pen Deco Pro", "Fix: clipboard images over 20 MB"]),
            ("4.20.0", "4 Nov 2026", ["Background file transfers resume after disconnect", "Stream statistics overlay redesign"]),
            ("4.19.0", "14 Oct 2026", ["QUIC transport when UDP 443 is available", "Admin: session watermarking"]),
            ("4.18.2", "22 Sep 2026", ["Fix: macOS crash on wake with external display"]),
            ("4.18.0", "9 Sep 2026", ["Four-monitor support", "USB redirection for licence dongles"]),
            ("4.17.0", "12 Aug 2026", ["Singapore region", "SCIM provisioning"]),
            ("4.16.0", "15 Jul 2026", ["H.265 4:4:4 for colour-critical work"]),
            ("4.15.0", "17 Jun 2026", ["Browser client: gamepad support", "Idle shutdown policies"]),
            ("4.14.0", "20 May 2026", ["Stockholm and Helsinki regions"])]
CLIENTS = [("Windows", f"{BRAND}-4.21.0-x64.msi", 94.2), ("Windows (ARM)", f"{BRAND}-4.21.0-arm64.msi", 91.7),
           ("macOS", f"{BRAND}-4.21.0-universal.dmg", 118.5), ("Linux (deb)", f"{SLUG}_4.21.0_amd64.deb", 72.3),
           ("Linux (rpm)", f"{SLUG}-4.21.0.x86_64.rpm", 72.9), ("Linux (AppImage)", f"{BRAND}-4.21.0-x86_64.AppImage", 88.1)]
CUSTOMERS = [("northline-studio", "Northline Studio", "Animation studio, 40 artists",
              "Moved 40 artists from on-premises workstations to Studio machines in Amsterdam. Render nodes scale up for deadlines and stop overnight.",
              [("Artists", "40"), ("Typical session", "9 h"), ("Bitrate per artist", "28 Mbit/s")]),
             ("harbour-architects", "Harbour Architects", "Architecture practice, 3 offices",
              "Three offices share one set of models. Nobody copies 20 GB files between sites any more: the files never leave the data centre.",
              [("Seats", "65"), ("Offices", "3"), ("Model size", "up to 24 GB")]),
             ("cutroom", "Cutroom", "Post-production house",
              "Editors and colourists grade 4K HDR from home on calibrated monitors, streamed at 4K60 10-bit.",
              [("Editors", "18"), ("Stream", "4K60 10-bit"), ("Bitrate", "45–70 Mbit/s")])]

CSS = """
:root{--bg:#ffffff;--soft:#f4f6fa;--ink:#0f1726;--dim:#5b6478;--line:#e3e7ef;--brand:#4b5cf0;--brand2:#18b48a;--mono:ui-monospace,"JetBrains Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--brand);text-decoration:none}a:hover{text-decoration:underline}code{font-family:var(--mono);font-size:.9em;background:var(--soft);padding:2px 5px;border-radius:4px}
.hdr{border-bottom:1px solid var(--line);background:#fff}.hdr .in{max-width:1200px;margin:0 auto;padding:14px 24px;display:flex;align-items:center;gap:28px;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:9px;font-weight:700;color:var(--ink);font-size:19px}.logo:hover{text-decoration:none}
.hdr nav{display:flex;gap:20px;flex-wrap:wrap;font-size:15px}.hdr nav a{color:var(--dim)}.hdr nav a.on{color:var(--ink);font-weight:600}
.hdr .r{margin-left:auto;display:flex;gap:10px}.b{display:inline-block;padding:9px 16px;border-radius:8px;font-weight:600;font-size:15px;border:1px solid var(--brand);background:var(--brand);color:#fff}
.b.o{background:#fff;color:var(--brand)}.b:hover{text-decoration:none;filter:brightness(1.05)}
.wrap{max-width:1200px;margin:0 auto;padding:40px 24px 70px}
h1{font-size:clamp(32px,5vw,54px);line-height:1.08;letter-spacing:-.025em;margin:0 0 16px}h2{font-size:26px;letter-spacing:-.01em;margin:46px 0 14px}h3{margin:0 0 6px}
.lead{font-size:20px;color:var(--dim);max-width:720px}.eyebrow{font:600 13px var(--mono);color:var(--brand2);text-transform:uppercase;letter-spacing:.08em}
.split{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center}.split svg{width:100%;height:auto;border-radius:12px;box-shadow:0 20px 50px rgba(15,23,38,.15)}
.feat{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}.feat>*{background:var(--soft);border-radius:12px;padding:22px}
.feat p{color:var(--dim);margin:0}.kpi{font:700 30px var(--mono)}
table{width:100%;border-collapse:collapse;font-size:15px}th,td{padding:11px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{font-size:13px;color:var(--dim);font-weight:600}.n{text-align:right;font-family:var(--mono);font-size:14px}
.calc{background:var(--soft);border-radius:12px;padding:22px;display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;align-items:end}
label{font-size:14px;color:var(--dim)}select,input{display:block;width:100%;margin-top:4px;padding:9px 10px;border:1px solid var(--line);border-radius:8px;font:15px system-ui,sans-serif;background:#fff}
.total{grid-column:1/-1;font:700 26px var(--mono)}
.docs{display:grid;grid-template-columns:230px 1fr;gap:40px}.docs aside{font-size:14px;position:sticky;top:16px;align-self:start}
.docs aside b{display:block;margin:16px 0 6px;color:var(--dim);font-size:12px;text-transform:uppercase;letter-spacing:.06em}.docs aside a{display:block;padding:3px 0;color:var(--ink)}
.docs aside a.on{color:var(--brand);font-weight:600}.docs article{max-width:760px}
.ok{color:var(--brand2);font-weight:600}.warn{color:#d48a00;font-weight:600}.bad{color:#d33;font-weight:600}
.bars{display:flex;gap:2px;height:30px;margin:8px 0}.bars i{flex:1;border-radius:2px;background:var(--brand2)}.bars i.m{background:#f1b53b}.bars i.x{background:#e35d5d}
.comp{border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:12px 0}.comp .h{display:flex;justify-content:space-between}
.mono{font-family:var(--mono);font-size:14px}.pill{display:inline-block;font:600 12px var(--mono);padding:3px 8px;border-radius:20px;background:var(--soft);color:var(--dim)}
.box{max-width:420px;border:1px solid var(--line);border-radius:12px;padding:28px;margin:20px 0}.err{color:#d33;min-height:22px;font-size:14px}
.ftr{background:var(--soft);font-size:14px;color:var(--dim)}.ftr .in{max-width:1200px;margin:0 auto;padding:36px 24px;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:20px}
.ftr a{display:block;color:var(--dim);margin:4px 0}.ftr b{color:var(--ink)}
@media (max-width:820px){.split,.docs{grid-template-columns:1fr}.docs aside{position:static}.hdr .r{margin-left:0}}
"""

JS = r"""
(function(){
  function q(s,r){return (r||document).querySelector(s)}
  var c=q('[data-price]');
  if(c){var run=function(){var m=c.machine.selectedOptions[0],r=+m.dataset.rate,h=+c.hours.value||0,d=+c.days.value||0,s=+c.seats.value||1,st=+c.storage.value||0;
      var t=r*h*d*s+st*0.04*s;q('.total',c).textContent='≈ €'+t.toFixed(2)+' / month';};c.addEventListener('input',run);run();}
  var st=q('[data-status]');
  if(st){fetch('/api/v1/status.json',{cache:'no-store'}).then(function(r){return r.json()}).then(function(d){
      q('[data-overall]').textContent=d.overall;q('[data-updated]').textContent='Updated '+new Date().toLocaleTimeString();
      d.components.forEach(function(x){var el=q('[data-comp="'+x.id+'"] .state');if(el){el.textContent=x.state;el.className='state '+(x.state==='Operational'?'ok':'warn');}});
    }).catch(function(){q('[data-overall]').textContent='Status data unavailable';});}
  var rg=q('[data-regions]');
  if(rg){rg.addEventListener('click',function(e){if(!e.target.matches('button'))return;var o=q('[data-rtt]');o.textContent='Measuring…';var best=1e9,n=0;
      var go=function(){var t0=performance.now();fetch('/api/v1/regions.json?'+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(){
        best=Math.min(best,performance.now()-t0);if(++n<5)go();else o.textContent='Round trip to this edge: '+best.toFixed(0)+' ms (best of 5). Sessions feel local below 40 ms.';});};go();});}
  var lf=q('[data-login]');
  if(lf){lf.addEventListener('submit',function(e){e.preventDefault();var b=lf.querySelector('button');b.disabled=true;b.textContent='Signing in…';
      setTimeout(function(){q('.err',lf).textContent='Unknown workspace or wrong password. SSO users: use your company sign-in link.';b.disabled=false;b.textContent='Sign in';},1000);});}
})();
"""

LOGO = ('<svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><rect width="26" height="26" rx="7" fill="#4b5cf0"/>'
        '<path d="M6 8l7 11 7-11" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def esc(s: str) -> str:
    """HTML-escape a string."""
    return html.escape(s, quote=True)


def write(path: str, text: str) -> None:
    """Write a file under the site root."""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)


def page(path: str, title: str, body: str, desc: str, cur: str = "", wrap: bool = True) -> None:
    """Write a page with the shared header and footer."""
    nav = "".join(f'<a href="/{h}"{" class=\"on\"" if h == cur else ""}>{n}</a>' for h, n in NAV)
    full = f"{BRAND} — {TAGLINE}" if title == BRAND else f"{title} | {BRAND}"
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="{A}/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="{A}/{SLUG}.css">
<link rel="manifest" href="/site.webmanifest">
</head>
<body>
<header class="hdr"><div class="in"><a class="logo" href="/index.html">{LOGO}{BRAND}</a><nav aria-label="Main">{nav}</nav>
<div class="r"><a class="b o" href="/login.html">Sign in</a><a class="b" href="/pricing.html">Start free trial</a></div></div></header>
{"<div class=wrap>" if wrap else ""}{body}{"</div>" if wrap else ""}
<footer class="ftr"><div class="in"><div><b>{BRAND}</b><p>{TAGLINE}.</p></div>
<div><b>Product</b><a href="/product/workstations.html">Workstations</a><a href="/product/streaming.html">Streaming</a><a href="/product/storage.html">Storage</a><a href="/product/teams.html">Teams</a></div>
<div><b>Developers</b><a href="/docs.html">Documentation</a><a href="/docs/api.html">API</a><a href="/changelog.html">Changelog</a><a href="/download.html">Downloads</a></div>
<div><b>Company</b><a href="/customers.html">Customers</a><a href="/security.html">Security</a><a href="/regions.html">Regions</a><a href="/status.html">Status</a></div>
<div><b>Legal</b><a href="/terms.html">Terms</a><a href="/privacy.html">Privacy</a><a href="/dpa.html">Data processing</a></div></div></footer>
<script src="{A}/{SLUG}.js" defer></script>
</body>
</html>
"""
    write(path, doc)


def desktop_svg() -> str:
    """Return an SVG mock of a streamed design session with the stats overlay."""
    return ('<svg viewBox="0 0 800 500" role="img" aria-label="A design application streamed in a browser tab">'
            '<rect width="800" height="500" fill="#1d2130"/><rect width="800" height="34" fill="#2a2f42"/>'
            '<circle cx="18" cy="17" r="5" fill="#e35d5d"/><circle cx="34" cy="17" r="5" fill="#f1b53b"/><circle cx="50" cy="17" r="5" fill="#18b48a"/>'
            '<rect x="0" y="34" width="56" height="466" fill="#252a3b"/><rect x="680" y="34" width="120" height="466" fill="#252a3b"/>'
            '<rect x="90" y="70" width="560" height="380" fill="#f4f1ea"/><circle cx="300" cy="230" r="90" fill="#4b5cf0" opacity=".85"/>'
            '<rect x="380" y="180" width="200" height="140" rx="10" fill="#18b48a" opacity=".85"/><path d="M140 400 L260 300 L360 380 L470 290 L600 400Z" fill="#0f1726" opacity=".7"/>'
            '<rect x="470" y="46" width="200" height="86" rx="8" fill="#000" opacity=".72"/>'
            '<text x="482" y="66" font-family="Menlo,monospace" font-size="11" fill="#9fe3cf">1440p60 · AV1 10-bit</text>'
            '<text x="482" y="84" font-family="Menlo,monospace" font-size="11" fill="#fff">bitrate 27.4 Mbit/s</text>'
            '<text x="482" y="102" font-family="Menlo,monospace" font-size="11" fill="#fff">rtt 21 ms · loss 0.0%</text>'
            '<text x="482" y="120" font-family="Menlo,monospace" font-size="11" fill="#fff">session 6 h 12 min</text></svg>')


def uptime_bars(seed: str) -> tuple[str, float]:
    """Return 90 daily uptime bars and the uptime percentage for a component."""
    rnd = random.Random(seed)
    days, bad = [], 0.0
    for _ in range(90):
        x = rnd.random()
        if x > 0.985:
            days.append("<i class=x></i>")
            bad += 0.6
        elif x > 0.95:
            days.append("<i class=m></i>")
            bad += 0.08
        else:
            days.append("<i></i>")
    return "".join(days), 100 - bad / 90


def build() -> None:
    """Write every page, API file and asset of the site."""
    rows = "".join(f'<tr><td><b>{n}</b><br><span class=mono>{k}</span></td><td class=n>{c}</td><td class=n>{r} GB</td><td>{g}</td><td class=n>€{p:.2f}/h</td><td>{esc(u)}</td></tr>'
                   for k, n, c, r, g, p, u in MACHINES)
    mtable = f'<table><thead><tr><th>Machine</th><th class=n>vCPU</th><th class=n>RAM</th><th>GPU</th><th class=n>Price</th><th>Good for</th></tr></thead><tbody>{rows}</tbody></table>'
    home = f"""<section class="split"><div><p class="eyebrow">Cloud workstations</p><h1>Your studio's workstation, in a browser tab.</h1>
<p class="lead">GPU machines in nine regions, streamed at up to 4K60 over a single encrypted connection. Open Photoshop on a laptop, Resolve on a tablet, Blender on a hotel TV.</p>
<p><a class="b" href="/pricing.html">Start a 14-day trial</a> <a class="b o" href="/docs/network-requirements.html">Network requirements</a></p></div>{desktop_svg()}</section>
<h2>Built for work that does not fit on a laptop</h2><div class="feat"><div><div class="kpi">4K60</div><p>10-bit AV1 or H.265 4:4:4 streams for colour-critical work.</p></div>
<div><div class="kpi">&lt;20 ms</div><p>Encode plus decode time on Design machines and up.</p></div><div><div class="kpi">443/TCP</div><p>One TLS connection. No VPN, no open ports, works through any firewall.</p></div>
<div><div class="kpi">9</div><p>Regions in Europe, North America and Asia.</p></div></div>
<h2>Machines</h2>{mtable}
<h2>Teams use {BRAND} to</h2><div class="feat"><div><h3>Work from anywhere</h3><p>Artists take the studio home without copying a single project file.</p></div>
<div><h3>Scale for deadlines</h3><p>Add Render machines for a week, stop them on Friday.</p></div><div><h3>Keep files safe</h3><p>Assets stay in the data centre. Laptops only receive pixels.</p></div></div>
<h2>Customers</h2><div class="feat">{"".join(f'<a href="/customers/{s}.html"><h3>{esc(n)}</h3><p>{esc(t)}</p></a>' for s, n, t, *_ in CUSTOMERS)}</div>"""
    page("index.html", BRAND, home, f"{BRAND}: {TAGLINE}. GPU workstations streamed at up to 4K60 over TLS on port 443.")
    product = {
        "workstations": ("Workstations", f"<p class=lead>Four machine types, all with NVMe system disks that persist between sessions and NVIDIA drivers certified for creative applications.</p>{mtable}"
                         "<h2>Persistent by default</h2><p>Install once. Stopped machines keep their disk; you pay storage only. Snapshots before risky updates are one click.</p>"),
        "streaming": ("Streaming", "<p class=lead>The stream is the product. We encode on the GPU, adapt every frame to your connection and carry it over one TLS connection.</p>"
                      "<div class=feat><div><h3>Adaptive bitrate</h3><p>From 4 to 80 Mbit/s, changed every frame based on measured throughput and loss.</p></div>"
                      "<div><h3>One connection</h3><p>Video, audio, input, clipboard and files share a single TLS 1.3 connection on port 443, upgraded to QUIC when UDP is allowed.</p></div>"
                      "<div><h3>Long sessions</h3><p>Built for eight-hour days. Heartbeats keep the connection alive through idle periods and NAT timeouts.</p></div>"
                      "<div><h3>Colour accurate</h3><p>4:4:4 chroma and 10-bit HDR for grading and print work.</p></div></div>"
                      "<p><a href=\"/docs/network-requirements.html\">Bandwidth per profile</a></p>"),
        "storage": ("Storage", "<p class=lead>Workspace storage is shared by every machine in a team and synced at data-centre speed.</p>"
                    "<table><tbody><tr><td>Shared workspace storage</td><td class=n>€0.04 / GB / month</td></tr><tr><td>Machine system disk</td><td class=n>included up to 256 GB</td></tr>"
                    "<tr><td>Snapshots</td><td class=n>€0.02 / GB / month</td></tr><tr><td>Egress to your devices</td><td class=n>included</td></tr></tbody></table>"),
        "teams": ("Teams", "<p class=lead>Seats, groups and policies for studios from five to five hundred people.</p>"
                  "<div class=feat><div><h3>SSO and SCIM</h3><p>Okta, Entra ID, Google Workspace.</p></div><div><h3>Policies</h3><p>Clipboard, file transfer, USB and watermarking per group.</p></div>"
                  "<div><h3>Cost controls</h3><p>Idle shutdown, schedules and monthly caps.</p></div></div>"),
    }
    for s, (t, b) in product.items():
        page(f"product/{s}.html", t, f'<p class="eyebrow">Product</p><h1>{t}</h1>{b}', f"{BRAND} {t.lower()}.", f"product/{s}.html")
    opts = "".join(f'<option data-rate="{p}">{n} — €{p:.2f}/h</option>' for _, n, _, _, _, p, _ in MACHINES)
    page("pricing.html", "Pricing", f"""<h1>Pay for the hours you work</h1><p class="lead">Per-second billing, no minimum. Machines stop automatically when idle.</p>
<form class="calc" data-price><label>Machine<select name="machine">{opts}</select></label><label>Hours per day<input name="hours" type="number" value="8" min="0" max="24"></label>
<label>Days per month<input name="days" type="number" value="21" min="0" max="31"></label><label>Seats<input name="seats" type="number" value="5" min="1" max="500"></label>
<label>Storage per seat, GB<input name="storage" type="number" value="200" min="0" max="20000"></label><div class="total"></div></form>
<h2>Plans</h2><table><thead><tr><th></th><th>Starter</th><th>Team</th><th>Enterprise</th></tr></thead><tbody>
<tr><td>Seat fee</td><td>€0</td><td>€12 / seat / month</td><td>Contract</td></tr><tr><td>SSO and SCIM</td><td>—</td><td>✓</td><td>✓</td></tr>
<tr><td>Policies</td><td>Basic</td><td>✓</td><td>✓ plus audit export</td></tr><tr><td>Support</td><td>Email</td><td>Business hours</td><td>24/7 with named engineer</td></tr></tbody></table>""",
         "Per-second pricing for cloud workstations, with a cost calculator.", "pricing.html")
    page("regions.html", "Regions", f"""<h1>Regions</h1><p class="lead">Pick the region with the lowest round-trip time from where you work.</p>
<div data-regions><button class="b" type="button">Measure my latency</button> <span class="mono" data-rtt></span></div>
<table style="margin-top:20px"><thead><tr><th>Region</th><th>Code</th><th>Area</th><th>Machines</th></tr></thead><tbody>
{"".join(f'<tr><td>{c}</td><td class=mono>{k}</td><td>{a}</td><td>{"All types" if k not in ("ap-sgp", "eu-mad") else "Office, Design, Studio"}</td></tr>' for k, c, a in REGIONS)}</tbody></table>""",
         "Data centre regions for cloud workstations.")
    page("security.html", "Security", """<h1>Security</h1><div class="feat"><div><h3>Pixels, not files</h3><p>Project files stay in the data centre. Devices receive an encrypted video stream only.</p></div>
<div><h3>Encryption</h3><p>TLS 1.3 for every session, AES-256 at rest, per-workspace keys.</p></div><div><h3>No inbound ports</h3><p>Clients connect out on 443. Nothing listens on your network.</p></div>
<div><h3>Audit</h3><p>Session start, stop, file transfer and admin changes are logged and exportable.</p></div></div>
<h2>Reporting a vulnerability</h2><p>Write to our security team via the contact in <code>/.well-known/security.txt</code>. We answer within two business days.</p>""", "How we protect sessions and data.")
    write(".well-known/security.txt", "Contact: see the Security page\nPreferred-Languages: en\nPolicy: /security.html\n")
    comps = [("streaming", "Session streaming"), ("control", "Control plane and API"), ("auth", "Sign-in and SSO"), ("storage", "Workspace storage")] + \
        [(k, f"Machines — {c}") for k, c, _ in REGIONS]
    blocks = []
    for cid, name in comps:
        bars, up = uptime_bars(cid)
        blocks.append(f'<div class="comp" data-comp="{cid}"><div class="h"><b>{esc(name)}</b><span class="state ok">Operational</span></div>'
                      f'<div class="bars" aria-hidden="true">{bars}</div><span class="mono">{up:.2f}% uptime · 90 days</span></div>')
    inc = "".join(f'<li><a href="/incidents/{s}.html">{esc(t)}</a> <span class=pill>{sev}</span> <span class=mono>{d}</span></li>' for s, t, d, _, sev, _, _ in INCIDENTS)
    page("status.html", "Status", f"""<div data-status><h1 data-overall>All systems operational</h1><p class="mono" data-updated></p>{"".join(blocks)}
<h2>Past incidents</h2><ul>{inc}</ul></div>""", "Live service status and incident history.", "status.html")
    for s, t, d, region, sev, dur, text in INCIDENTS:
        page(f"incidents/{s}.html", t, f'<p><a href="/status.html">Status</a></p><h1>{esc(t)}</h1><p><span class=pill>{sev}</span> <span class=mono>{d} · {region} · {dur}</span></p>'
             f'<h2>Summary</h2><p>{esc(text)}</p><h2>Timeline</h2><ul class=mono><li>Detected by monitoring</li><li>Engineers engaged</li><li>Mitigation applied</li><li>Resolved and monitoring</li></ul>', text)
    write("api/v1/status.json", json.dumps({"overall": "All systems operational", "components": [{"id": c, "name": n, "state": "Operational"} for c, n in comps]}, indent=1) + "\n")
    write("api/v1/regions.json", json.dumps([{"code": k, "city": c, "area": a, "status": "available"} for k, c, a in REGIONS], indent=1) + "\n")
    groups: dict[str, list[tuple[str, str]]] = {}
    for s, t, g, _ in DOCS:
        groups.setdefault(g, []).append((s, t))
    for s, t, g, content in DOCS:
        side = "".join(f"<b>{gg}</b>" + "".join(f'<a href="/docs/{ss}.html"{" class=on" if ss == s else ""}>{esc(tt)}</a>' for ss, tt in items) for gg, items in groups.items())
        page(f"docs/{s}.html", t, f'<div class="docs"><aside>{side}</aside><article><p class="eyebrow">{g}</p><h1>{esc(t)}</h1>{content}</article></div>', f"{t} — {BRAND} documentation.", "docs.html")
    cards = "".join(f'<div><h3>{g}</h3>' + "".join(f'<a href="/docs/{s}.html" style="display:block;margin:4px 0">{esc(t)}</a>' for s, t in items) + "</div>" for g, items in groups.items())
    page("docs.html", "Documentation", f'<h1>Documentation</h1><p class="lead">Set up a workspace, tune streaming and manage a team.</p><div class="feat">{cards}</div>', f"{BRAND} documentation.", "docs.html")
    rel = "".join(f'<h2 id="v{v}">{v} <span class=mono style="font-size:14px;color:#5b6478">{d}</span></h2><ul>{"".join(f"<li>{esc(x)}</li>" for x in items)}</ul>' for v, d, items in RELEASES)
    page("changelog.html", "Changelog", f'<h1>Changelog</h1><p class="lead">Client and platform releases.</p>{rel}', "Release notes for clients and platform.")
    drows = "".join(f'<tr><td>{o}</td><td class=mono>{f}</td><td class=n>{mb} MB</td><td class=mono style="font-size:12px;word-break:break-all">{hashlib.sha256(f.encode()).hexdigest()}</td></tr>' for o, f, mb in CLIENTS)
    page("download.html", "Downloads", f"""<h1>Download the client</h1><p class="lead">Version {RELEASES[0][0]} · {RELEASES[0][1]}. The browser client needs no installation.</p>
<table><thead><tr><th>Platform</th><th>File</th><th class=n>Size</th><th>SHA-256</th></tr></thead><tbody>{drows}</tbody></table>
<p>iPad and Android tablet apps are in the App Store and Google Play. Installers are served to signed-in users from the workspace dashboard.</p>""", "Desktop clients with checksums.")
    page("customers.html", "Customers", '<h1>Customers</h1><div class="feat">' + "".join(f'<a href="/customers/{s}.html"><h3>{esc(n)}</h3><p>{esc(t)}</p></a>' for s, n, t, *_ in CUSTOMERS) + "</div>",
         f"Studios and practices that work on {BRAND}.", "customers.html")
    for s, n, t, story, facts in CUSTOMERS:
        f = "".join(f'<div><div class="kpi">{v}</div><p>{k}</p></div>' for k, v in facts)
        page(f"customers/{s}.html", n, f'<p><a href="/customers.html">Customers</a></p><h1>{esc(n)}</h1><p class="lead">{esc(t)}</p><div class="feat">{f}</div><h2>Story</h2><p>{esc(story)}</p>', story, "customers.html")
    page("login.html", "Sign in", """<h1>Sign in</h1><form class="box" data-login><label>Workspace<input name="ws" placeholder="your-studio" required></label>
<label style="margin-top:10px;display:block">Email<input type="email" autocomplete="username" required></label><label style="margin-top:10px;display:block">Password<input type="password" autocomplete="current-password" required></label>
<p class="err"></p><button class="b" type="submit">Sign in</button></form>""", "Sign in to your workspace.")
    page("terms.html", "Terms", "<h1>Terms of service</h1><ol><li>Machines are billed per second while running.</li><li>You are responsible for software licences installed on your machines.</li><li>No crypto-mining, scanning or abuse of the network.</li><li>We give 30 days' notice of price changes.</li></ol>", "Terms of service.")
    page("privacy.html", "Privacy", "<h1>Privacy</h1><p>We process account, billing and session metadata (start, stop, region, bitrate statistics) to run and bill the service. Screen content is never recorded or inspected.</p>", "Privacy notice.")
    page("dpa.html", "Data processing", f"<h1>Data processing addendum</h1><p>Customers act as controllers and {BRAND} as processor. Sub-processors are listed in the workspace dashboard. Data stays in the region you choose.</p>", "Data processing addendum.")
    page("404.html", "Not found", '<h1>404 — this tab has no stream</h1><p class="lead">The page you asked for does not exist. Try the <a href="/docs.html">documentation</a> or the <a href="/index.html">home page</a>.</p>', "Page not found.")
    write(f"assets/{SLUG}/{SLUG}.css", CSS.strip() + "\n")
    write(f"assets/{SLUG}/{SLUG}.js", JS.strip() + "\n")
    write(f"assets/{SLUG}/logo.svg", LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"') + "\n")
    write("site.webmanifest", json.dumps({"name": BRAND, "start_url": "/index.html", "display": "standalone", "theme_color": "#4b5cf0",
                                          "icons": [{"src": f"{A}/logo.svg", "sizes": "any", "type": "image/svg+xml"}]}, indent=1) + "\n")
    write("robots.txt", "User-agent: *\nDisallow: /api/\nDisallow: /login.html\n")


def main() -> None:
    """Rebuild sites/lumarack from scratch."""
    shutil.rmtree(ROOT, ignore_errors=True)
    os.makedirs(ROOT)
    build()


if __name__ == "__main__":
    main()
