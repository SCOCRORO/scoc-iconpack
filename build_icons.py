#!/usr/bin/env python3
"""Generate the unified SCOC icon pack (SVG, transparent PNGs, multi-size ICO, and preview)."""

import base64
import json
import os
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("/home/rnz/Projects/scoc-iconpack")
SVG_DIR = OUT_DIR / "svg"
PNG_DIR = OUT_DIR / "png"
ICO_DIR = OUT_DIR / "ico"

for d in (OUT_DIR, SVG_DIR, PNG_DIR, ICO_DIR):
    d.mkdir(parents=True, exist_ok=True)

# Shared squircle base + M stripes helper
BASE_DEFS = """  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#13161E"/>
      <stop offset="1" stop-color="#07080B"/>
    </linearGradient>
    <linearGradient id="mGrad" x1="10" y1="0" x2="54" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#0066B1"/>
      <stop offset="0.52" stop-color="#00A0E9"/>
      <stop offset="1" stop-color="#E4002B"/>
    </linearGradient>
    <linearGradient id="violetRed" x1="14" y1="14" x2="50" y2="50" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#A855F7"/>
      <stop offset="1" stop-color="#E4002B"/>
    </linearGradient>
  </defs>"""

def wrap_svg(title: str, accent_bar: str, body: str, show_stripes: bool = True) -> str:
    stripes = """  <!-- Signature SCOC M-stripes -->
  <g transform="translate(43, 49.5) skewX(-14)">
    <rect x="0" y="0" width="3.3" height="7" rx="0.8" fill="#0066B1"/>
    <rect x="4.8" y="0" width="3.3" height="7" rx="0.8" fill="#00A0E9"/>
    <rect x="9.6" y="0" width="3.3" height="7" rx="0.8" fill="#E4002B"/>
  </g>""" if show_stripes else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="512" height="512">
  <title>{title}</title>
{BASE_DEFS}
  <rect x="2" y="2" width="60" height="60" rx="14" fill="url(#bgGrad)" stroke="#252A36" stroke-width="1.5"/>
  {accent_bar}
{body}
{stripes}
</svg>
"""

ICONS = [
    {
        "id": "scoc",
        "name": "SCOC (scoc.ro)",
        "role": "Brand principal / Web",
        "accent": "#00A0E9",
        "svg": wrap_svg(
            "SCOC",
            '<path d="M16 4 H48" stroke="url(#mGrad)" stroke-width="2.2" stroke-linecap="round" opacity="0.9"/>',
            """  <path d="M15.4 47.6 A22 22 0 1 1 48.6 47.6" fill="none" stroke="url(#mGrad)" stroke-width="7.2" stroke-linecap="round"/>
  <line x1="32" y1="34" x2="45" y2="21" stroke="#F4F5F7" stroke-width="4.5" stroke-linecap="round"/>
  <circle cx="32" cy="34" r="4.6" fill="#F4F5F7"/>""",
            show_stripes=False,
        ),
    },
    {
        "id": "scocdesk",
        "name": "SCOCdesk",
        "role": "Remote Desktop & Support",
        "accent": "#E4002B",
        "svg": wrap_svg(
            "SCOCdesk",
            '<rect x="14" y="2" width="36" height="2.6" rx="1.3" fill="#E4002B"/>',
            """  <!-- Monitor frame -->
  <rect x="12" y="11" width="40" height="27" rx="4.2" fill="#10131B" stroke="#F4F5F7" stroke-width="3.2"/>
  <path d="M26 38 L24.5 45 H37.5 L36 38" fill="none" stroke="#F4F5F7" stroke-width="2.6" stroke-linejoin="round"/>
  <line x1="21" y1="45" x2="40" y2="45" stroke="#F4F5F7" stroke-width="2.8" stroke-linecap="round"/>
  <!-- Remote link waves + bold red pointer -->
  <path d="M18.5 19.5 A7.5 7.5 0 0 1 26 27" fill="none" stroke="#00A0E9" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M18.5 23.8 A3.2 3.2 0 0 1 21.7 27" fill="none" stroke="#0066B1" stroke-width="2.5" stroke-linecap="round"/>
  <polygon points="30,17 44.5,24.5 37.3,27 34.5,33.8" fill="#E4002B" stroke="#F4F5F7" stroke-width="1.3" stroke-linejoin="round"/>""",
        ),
    },
    {
        "id": "remote-enet",
        "name": "RemoteEnet",
        "role": "ENET OBD2 Tunnel / Bridge",
        "accent": "#00A0E9",
        "svg": wrap_svg(
            "RemoteEnet",
            '<rect x="14" y="2" width="36" height="2.6" rx="1.3" fill="#00A0E9"/>',
            """  <!-- RJ45 / OBD2 Ethernet plug + cyan link -->
  <rect x="13" y="14" width="22" height="22" rx="4" fill="#10131B" stroke="#F4F5F7" stroke-width="3.2"/>
  <path d="M18 14 V10 H30 V14" fill="none" stroke="#00A0E9" stroke-width="2.8" stroke-linejoin="round"/>
  <line x1="19" y1="20" x2="19" y2="26" stroke="#00A0E9" stroke-width="2.6" stroke-linecap="round"/>
  <line x1="24" y1="20" x2="24" y2="26" stroke="#00A0E9" stroke-width="2.6" stroke-linecap="round"/>
  <line x1="29" y1="20" x2="29" y2="26" stroke="#00A0E9" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M24 36 V44 C24 47 26.5 49 29.5 49 H37" fill="none" stroke="#F4F5F7" stroke-width="3.2" stroke-linecap="round"/>
  <!-- Bridge signal bolt -->
  <polygon points="46,15 39,26 44.5,26 42,36 52,23.5 46.2,23.5" fill="#00A0E9" stroke="#F4F5F7" stroke-width="1.2" stroke-linejoin="round"/>""",
        ),
    },
    {
        "id": "scocsys",
        "name": "SCOCSYS",
        "role": "E-Sys Backup & System Manager",
        "accent": "#2563EB",
        "svg": wrap_svg(
            "SCOCSYS",
            '<rect x="14" y="2" width="36" height="2.6" rx="1.3" fill="#0066B1"/>',
            """  <!-- Shield vault -->
  <path d="M32 10 L48 16 V29 C48 39 41 45.5 32 49 C23 45.5 16 39 16 29 V16 Z" fill="#0E1523" stroke="#F4F5F7" stroke-width="3.2" stroke-linejoin="round"/>
  <!-- Sync / backup arcs in M-blue -->
  <path d="M24.5 26.5 A8 8 0 0 1 38.5 23.2" fill="none" stroke="#00A0E9" stroke-width="3.1" stroke-linecap="round"/>
  <polygon points="40.5,20 41,25.8 35.5,24.3" fill="#00A0E9"/>
  <path d="M39.5 31.5 A8 8 0 0 1 25.5 34.8" fill="none" stroke="#3B82F6" stroke-width="3.1" stroke-linecap="round"/>
  <polygon points="23.5,38 23,32.2 28.5,33.7" fill="#3B82F6"/>""",
        ),
    },
    {
        "id": "scoc-store",
        "name": "SCOC Store",
        "role": "iDrive App Store",
        "accent": "#F4F5F7",
        "svg": wrap_svg(
            "SCOC Store",
            '<rect x="14" y="2" width="36" height="2.6" rx="1.3" fill="url(#mGrad)"/>',
            """  <!-- 2x2 iDrive App Store grid with featured M-gradient tile -->
  <rect x="14" y="11" width="15" height="15" rx="3.8" fill="#F4F5F7"/>
  <rect x="34" y="10" width="16" height="16" rx="4" fill="url(#mGrad)" stroke="#F4F5F7" stroke-width="1.4"/>
  <rect x="14" y="30" width="15" height="15" rx="3.8" fill="#1A202C" stroke="#F4F5F7" stroke-width="2.7"/>
  <rect x="34" y="30" width="15" height="15" rx="3.8" fill="#F4F5F7" opacity="0.9"/>""",
        ),
    },
    {
        "id": "nbtevo-tool",
        "name": "NBTEvo Tool",
        "role": "Head-Unit / FSC / CarPlay",
        "accent": "#F59E0B",
        "svg": wrap_svg(
            "NBTEvo Tool",
            '<rect x="14" y="2" width="36" height="2.6" rx="1.3" fill="#F59E0B"/>',
            """  <!-- ECU Microchip pins -->
  <g stroke="#9CA3AF" stroke-width="2.5" stroke-linecap="round">
    <line x1="23" y1="9" x2="23" y2="14"/>
    <line x1="32" y1="9" x2="32" y2="14"/>
    <line x1="41" y1="9" x2="41" y2="14"/>
    <line x1="23" y1="44" x2="23" y2="49"/>
    <line x1="32" y1="44" x2="32" y2="49"/>
    <line x1="10" y1="22" x2="15" y2="22"/>
    <line x1="10" y1="30" x2="15" y2="30"/>
    <line x1="10" y1="38" x2="15" y2="38"/>
    <line x1="49" y1="22" x2="54" y2="22"/>
    <line x1="49" y1="30" x2="54" y2="30"/>
  </g>
  <rect x="15" y="14" width="34" height="30" rx="5.2" fill="#11131A" stroke="#F4F5F7" stroke-width="3.2"/>
  <!-- Amber key/flash core -->
  <circle cx="27.5" cy="29" r="5.6" fill="none" stroke="#F59E0B" stroke-width="3.1"/>
  <path d="M33.2 29 H42 M38.8 29 V33.5" fill="none" stroke="#F59E0B" stroke-width="3.1" stroke-linecap="round"/>""",
        ),
    },
    {
        "id": "idrive-emulator",
        "name": "iDrive Emulator",
        "role": "BMW iDrive Bench & Display",
        "accent": "#10B981",
        "svg": wrap_svg(
            "iDrive Emulator",
            '<rect x="14" y="2" width="36" height="2.6" rx="1.3" fill="#10B981"/>',
            """  <!-- Curved iDrive display arc -->
  <path d="M13 21 Q32 10 51 21" fill="none" stroke="#10B981" stroke-width="3.6" stroke-linecap="round"/>
  <!-- Rotary controller dial -->
  <circle cx="32" cy="36" r="13.5" fill="#11151D" stroke="#F4F5F7" stroke-width="3.2"/>
  <circle cx="32" cy="36" r="6.5" fill="none" stroke="#10B981" stroke-width="2.8"/>
  <circle cx="32" cy="36" r="2.3" fill="#F4F5F7"/>""",
        ),
    },
    {
        "id": "scoc-effects",
        "name": "SCOC Effects",
        "role": "Desktop Effects & Visuals",
        "accent": "#A855F7",
        "svg": wrap_svg(
            "SCOC Effects",
            '<rect x="14" y="2" width="36" height="2.6" rx="1.3" fill="url(#violetRed)"/>',
            """  <!-- Layered frame + crisp 4-point sparkle -->
  <rect x="13" y="14" width="28" height="28" rx="5.8" fill="none" stroke="#F4F5F7" stroke-width="3" opacity="0.45"/>
  <path d="M35 11 L38.6 23.4 L51 27 L38.6 30.6 L35 43 L31.4 30.6 L19 27 L31.4 23.4 Z" fill="url(#violetRed)" stroke="#F4F5F7" stroke-width="1.6" stroke-linejoin="round"/>
  <circle cx="20" cy="17" r="2.3" fill="#00A0E9"/>""",
        ),
    },
    {
        "id": "scoccode",
        "name": "ScocCode",
        "role": "BMW Diagnostics & Coding (Android)",
        "accent": "#A3E635",
        "svg": wrap_svg(
            "ScocCode",
            '<rect x="14" y="2" width="36" height="2.6" rx="1.3" fill="#A3E635"/>',
            """  <!-- OBD-II socket: the D-shaped 16-pin port under the dash -->
  <path d="M14.5 12.5 H49.5 Q52.6 12.5 51.9 15.6 L48.2 32.2 Q47.6 34.5 45.2 34.5 H18.8 Q16.4 34.5 15.8 32.2 L12.1 15.6 Q11.4 12.5 14.5 12.5 Z" fill="#10131B" stroke="#F4F5F7" stroke-width="3.2" stroke-linejoin="round"/>
  <g fill="#A3E635">
    <circle cx="20.5" cy="19.5" r="2.1"/><circle cx="27.5" cy="19.5" r="2.1"/><circle cx="36.5" cy="19.5" r="2.1"/><circle cx="43.5" cy="19.5" r="2.1"/>
    <circle cx="22" cy="27.5" r="2.1"/><circle cx="28.7" cy="27.5" r="2.1"/><circle cx="35.3" cy="27.5" r="2.1"/><circle cx="42" cy="27.5" r="2.1"/>
  </g>
  <!-- Diagnostic trace read from the port -->
  <path d="M11 48 H20 L23.5 42 L28 54 L31.5 46 L33.5 48 H38" fill="none" stroke="#A3E635" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>""",
        ),
    },
]

for icon in ICONS:
    (SVG_DIR / f"{icon['id']}.svg").write_text(icon["svg"], encoding="utf-8")

# Render all SVGs to transparent 512x512 RGBA PNGs via headless Chrome Canvas
html_items = []
for icon in ICONS:
    b64_svg = base64.b64encode(icon["svg"].encode("utf-8")).decode("ascii")
    html_items.append({"id": icon["id"], "b64": b64_svg})

render_html = f"""<!doctype html>
<html><body><pre id="out"></pre><script>
const items = {json.dumps(html_items)};
(async () => {{
  const res = {{}};
  for (const item of items) {{
    const img = new Image();
    img.width = 512; img.height = 512;
    await new Promise((resolve, reject) => {{
      img.onload = resolve;
      img.onerror = reject;
      img.src = "data:image/svg+xml;base64," + item.b64;
    }});
    const c = document.createElement("canvas");
    c.width = 512; c.height = 512;
    const ctx = c.getContext("2d");
    ctx.drawImage(img, 0, 0, 512, 512);
    res[item.id] = c.toDataURL("image/png").split(",")[1];
  }}
  document.getElementById("out").textContent = JSON.stringify(res);
  document.title = "DONE";
}})();
</script></body></html>
"""

with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as tf:
    tf.write(render_html)
    tmp_html = tf.name

try:
    proc = subprocess.run(
        [
            "google-chrome",
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--virtual-time-budget=3000",
            "--dump-dom",
            f"file://{tmp_html}",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
finally:
    os.unlink(tmp_html)

dom = proc.stdout
start_marker = '<pre id="out">'
end_marker = "</pre>"
s_idx = dom.index(start_marker) + len(start_marker)
e_idx = dom.index(end_marker, s_idx)
png_map = json.loads(dom[s_idx:e_idx])

ICO_SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
PNG_SIZES = [512, 256, 128, 64, 32, 16]

for icon in ICONS:
    iid = icon["id"]
    raw_png = base64.b64decode(png_map[iid])
    app_png_dir = PNG_DIR / iid
    app_png_dir.mkdir(parents=True, exist_ok=True)
    master_path = app_png_dir / f"{iid}-512.png"
    master_path.write_bytes(raw_png)

    im = Image.open(master_path).convert("RGBA")
    for sz in PNG_SIZES:
        if sz != 512:
            im.resize((sz, sz), Image.Resampling.LANCZOS).save(app_png_dir / f"{iid}-{sz}.png")
    im.save(ICO_DIR / f"{iid}.ico", format="ICO", sizes=ICO_SIZES)

# Build visual comparison sheet (dark & light strips, 128px + 32px)
cols = 4
rows = (len(ICONS) + cols - 1) // cols
cell_w, cell_h = 260, 210
sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h + 120), (11, 13, 18, 255))
draw = ImageDraw.Draw(sheet)

for idx, icon in enumerate(ICONS):
    iid = icon["id"]
    r = idx // cols
    c = idx % cols
    x0 = c * cell_w
    y0 = r * cell_h
    draw.rectangle([x0 + 10, y0 + 10, x0 + cell_w - 10, y0 + cell_h - 10], fill=(18, 21, 28, 255), outline=(42, 47, 60, 255))
    big = Image.open(PNG_DIR / iid / f"{iid}-128.png").convert("RGBA")
    small = Image.open(PNG_DIR / iid / f"{iid}-32.png").convert("RGBA")
    sheet.alpha_composite(big, (x0 + 26, y0 + 24))
    # 32px on light tile to verify contrast on Windows light Explorer/Desktop
    draw.rectangle([x0 + 174, y0 + 28, x0 + 226, y0 + 80], fill=(242, 244, 248, 255), outline=(210, 214, 222, 255))
    sheet.alpha_composite(small, (x0 + 184, y0 + 38))
    draw.text((x0 + 26, y0 + 162), f"{icon['name']}  ({iid}.ico)", fill=(244, 245, 247, 255))
    draw.text((x0 + 26, y0 + 180), icon["role"], fill=(154, 158, 166, 255))

# Bottom taskbar mockup strip (32px side-by-side so distinguishability is tested at real size)
bar_y = rows * cell_h + 16
draw.rectangle([10, bar_y, cols * cell_w - 10, bar_y + 88], fill=(22, 25, 34, 255), outline=(45, 50, 64, 255))
draw.text((26, bar_y + 10), "Windows Taskbar / Desktop 32px comparison:", fill=(180, 185, 195, 255))
for idx, icon in enumerate(ICONS):
    iid = icon["id"]
    small = Image.open(PNG_DIR / iid / f"{iid}-32.png").convert("RGBA")
    tx = 26 + idx * 112
    sheet.alpha_composite(small, (tx, bar_y + 38))
    draw.text((tx + 40, bar_y + 46), iid, fill=(225, 228, 235, 255))

sheet.convert("RGB").save(OUT_DIR / "scoc-iconpack-sheet.png")

# Generate interactive HTML preview
cards_html = []
for icon in ICONS:
    iid = icon["id"]
    cards_html.append(f"""
    <div class="card">
      <div class="card-top">
        <img src="svg/{iid}.svg" width="84" height="84" alt="{icon['name']}" />
        <div class="sizes">
          <div class="tile-dark"><img src="png/{iid}/{iid}-32.png" width="32" height="32" alt="" /><span>32px</span></div>
          <div class="tile-light"><img src="png/{iid}/{iid}-32.png" width="32" height="32" alt="" /><span>Light</span></div>
        </div>
      </div>
      <h3>{icon['name']}</h3>
      <p>{icon['role']}</p>
      <div class="files">
        <code>ico/{iid}.ico</code>
        <code>svg/{iid}.svg</code>
        <code>png/{iid}/{iid}-512.png</code>
      </div>
    </div>""")

preview = f"""<!doctype html>
<html lang="ro">
<head>
  <meta charset="utf-8" />
  <title>SCOC Icon Pack — scoc.ro</title>
  <style>
    body {{ margin:0; background:#070708; color:#F4F5F7; font-family:Inter,system-ui,sans-serif; padding:32px; }}
    .wrap {{ max-width:1100px; margin:0 auto; }}
    h1 {{ margin:0 0 6px; font-size:1.8rem; }}
    .sub {{ color:#9A9EA6; margin:0 0 24px; }}
    .taskbar {{ display:flex; flex-wrap:wrap; gap:18px; align-items:center; background:#12141a; border:1px solid rgba(255,255,255,.1); padding:14px 20px; border-radius:12px; margin-bottom:24px; }}
    .tb-item {{ display:flex; align-items:center; gap:8px; font-size:0.85rem; color:#d1d5db; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(240px,1fr)); gap:16px; }}
    .card {{ background:#111318; border:1px solid rgba(255,255,255,.1); border-radius:12px; padding:18px; }}
    .card-top {{ display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px; }}
    .sizes {{ display:flex; flex-direction:column; gap:6px; }}
    .tile-dark, .tile-light {{ display:flex; align-items:center; gap:6px; padding:4px 8px; border-radius:6px; font-size:11px; }}
    .tile-dark {{ background:#090b0f; color:#9A9EA6; border:1px solid rgba(255,255,255,.08); }}
    .tile-light {{ background:#f3f4f6; color:#374151; }}
    h3 {{ margin:0 0 4px; font-size:1rem; }}
    p {{ margin:0 0 12px; color:#9A9EA6; font-size:0.86rem; }}
    .files {{ display:flex; flex-direction:column; gap:4px; }}
    code {{ font-size:0.75rem; color:#cbd5e1; background:#07080b; padding:3px 6px; border-radius:4px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>SCOC Icon Pack (scoc.ro)</h1>
    <p class="sub">Aceeași identitate SCOC (squircle carbon + benzi M), simbol și culoare de accent distinctă per aplicație.</p>
    <div class="taskbar">
      {''.join(f'<div class="tb-item"><img src="png/{i["id"]}/{i["id"]}-32.png" width="24" height="24" /><span>{i["name"]}</span></div>' for i in ICONS)}
    </div>
    <div class="grid">
      {''.join(cards_html)}
    </div>
  </div>
</body>
</html>
"""
(OUT_DIR / "preview.html").write_text(preview, encoding="utf-8")

readme = """# SCOC Icon Pack (`scoc.ro`)

Iconițe unitare pentru ecosistemul **SCOC** (`#08090B` carbon squircle + benzi M BMW `#0066B1 / #00A0E9 / #E4002B`), cu siluetă și accent de culoare distinct per aplicație:

| Aplicație | Accent | Fișier Windows (`.ico`) | Vector (`.svg`) |
|---|---|---|---|
| **SCOC (`scoc.ro`)** | M-Gradient | `ico/scoc.ico` | `svg/scoc.svg` |
| **SCOCdesk** | Crimson `#E4002B` (Monitor + cursor) | `ico/scocdesk.ico` | `svg/scocdesk.svg` |
| **RemoteEnet** | Electric Cyan `#00A0E9` (Mufă ENET + link) | `ico/remote-enet.ico` | `svg/remote-enet.svg` |
| **SCOCSYS** | M-Blue `#0066B1` (Scut + sync backup) | `ico/scocsys.ico` | `svg/scocsys.svg` |
| **SCOC Store** | M-Gradient tile (Grid aplicații iDrive) | `ico/scoc-store.ico` | `svg/scoc-store.svg` |
| **NBTEvo Tool** | Amber `#F59E0B` (Chip ECU + cheie) | `ico/nbtevo-tool.ico` | `svg/nbtevo-tool.svg` |
| **iDrive Emulator** | Emerald `#10B981` (Controller + display) | `ico/idrive-emulator.ico` | `svg/idrive-emulator.svg` |
| **SCOC Effects** | Violet→Red `#A855F7→#E4002B` (Sparkle) | `ico/scoc-effects.ico` | `svg/scoc-effects.svg` |
| **ScocCode** | Lime `#A3E635` (Mufă OBD-II + semnal diagnoză) | `ico/scoccode.ico` | `svg/scoccode.svg` |

Fiecare `.ico` conține mărimile `16, 24, 32, 48, 64, 128, 256` px, iar `png/<app>/` conține variante RGBA transparente la `16..512` px.
Deschide `preview.html` în browser pentru galeria interactivă.
"""
(OUT_DIR / "README.md").write_text(readme, encoding="utf-8")
print(f"Generated {len(ICONS)} icons in {OUT_DIR}")
