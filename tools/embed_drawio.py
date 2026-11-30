"""Wkleja screenshoty blockoutu w ramki 'Screenshot blockoutu' w Modules_plan.drawio.

Użycie: uv run --no-project --with pillow python tools/embed_drawio.py
Podmienia tylko komórki z MAP (kolumna Dawida); obraz jako data URI (JPEG 960x560).
"""
import base64, io, os, re, sys
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAWIO = os.path.join(REPO, "Modules plan", "Modules_plan.drawio")
SHOTS = os.path.join(REPO, "Modules plan", "blockout")
MAP = {"c23": "01_Wall_Solid.png", "c39": "02_Wall_Half.png", "c58": "03_Wall_Window.png",
       "c80": "04_Wall_Door.png", "c99": "05_Wall_Shopfront.png", "c114": "06_Corner_Pillar.png"}

s = open(DRAWIO, encoding="utf-8").read()
for cid, fn in MAP.items():
    im = Image.open(os.path.join(SHOTS, fn)).convert("RGB").resize((960, 560), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88)
    b64 = base64.b64encode(buf.getvalue()).decode()
    style = ("shape=image;verticalLabelPosition=bottom;verticalAlign=top;imageAspect=0;aspect=fixed;"
             "strokeColor=#888888;strokeWidth=2;imageBorder=#888888;image=data:image/jpeg," + b64 + ";")
    pat = re.compile(r'(<mxCell id="%s" )value="[^"]*" style="[^"]*"' % cid)
    s, n = pat.subn(lambda m: m.group(1) + 'value="" style="%s"' % style, s)
    if n != 1:
        sys.exit(f"{cid}: znaleziono {n} komorek")
    print(cid, fn, len(b64) // 1024, "KB")
open(DRAWIO, "w", encoding="utf-8", newline="").write(s)
