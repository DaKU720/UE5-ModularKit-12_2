"""Kolumna Dawida w Modules_plan.drawio: strzałki ref -> blockout i opisy po poprawkach.

Strzałki jak w przykładzie prowadzącego: z każdej czerwonej ramki na zdjęciu
do miejsca na screenshocie blockoutu, gdzie ten element jest wymodelowany.
Punkt docelowy = (x, y) jako ułamek szerokości/wysokości screenshotu.
Skrypt jest idempotentny (usuwa swoje strzałki przed dodaniem).

Użycie: uv run --no-project python tools/update_board_dawid.py
"""
import os
import re
import sys
from html import escape

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAWIO = os.path.join(REPO, "Modules plan", "Modules_plan.drawio")

# (czerwona ramka, screenshot, x, y)
ARROWS = [
    ("c16", "c23", 0.50, 0.40),   # 01 beton z zaciekami -> lico ściany
    ("c20", "c23", 0.55, 0.75),   # 01 brudny tynk -> dół ściany
    ("c32", "c39", 0.50, 0.40),   # 02 beton
    ("c36", "c39", 0.50, 0.65),   # 02 wąski pas ściany
    ("c48", "c58", 0.50, 0.45),   # 03 okno w ramie z podziałem -> szyba/słupek
    ("c51", "c58", 0.52, 0.71),   # 03 parapet
    ("c55", "c58", 0.57, 0.27),   # 03 wnęka i rama -> rama-skrzynka
    ("c67", "c80", 0.49, 0.60),   # 04 drzwi z blachy
    ("c70", "c80", 0.58, 0.47),   # 04 plakaty -> pole na decale
    ("c74", "c80", 0.44, 0.55),   # 04 futryna
    ("c77", "c80", 0.49, 0.27),   # 04 lampa
    ("c89", "c99", 0.50, 0.55),   # 05 witryna z ramą
    ("c92", "c99", 0.52, 0.20),   # 05 pas na szyld
    ("c96", "c99", 0.60, 0.50),   # 05 cofnięta wnęka
    ("c108", "c114", 0.47, 0.50), # 06 narożnik
    ("c111", "c114", 0.52, 0.55), # 06 rura
]

TEXTS = {
    "c46": "Ściana z otworem okiennym 1 x 1,5 m, parapet na wysokości 0,9 m. Okno w metalowej "
           "ramie-skrzynce wystającej 0,15 m przed fasadę (jak detail_window_03), podział na dwa "
           "skrzydła, mały parapet z blachy. Szkło jako osobny element (osobny materiał).",
    "c62": "<b>Materiały:</b> beton, blacha drzwi, naklejki (decale), lampa (emissive)",
    "c83": "<b>Wymiary:</b> 2 x 0,5 x 3 m (+ szyld wystaje 0,16 m przed fasadę)",
    "c84": "<b>Materiały:</b> metal, szkło, roleta, neon szyldu (emissive)",
    "c87": "Parter sklepu: szeroka witryna z metalową ramą cofnięta 0,4 m w ścianie, w górze wnęki "
           "kaseta rolety z prowadnicami, nad wnęką na licu fasady skrzynka szyldu z neonem (jak "
           "detail_door_01 i detail_door_04). Głębokość 0,5 m. Moduł stoi tylko na parterze (0 m).",
}

s = open(DRAWIO, encoding="utf-8").read()

for cid, text in TEXTS.items():
    pat = re.compile(r'(<mxCell id="%s" value=")[^"]*(")' % cid)
    s, n = pat.subn(lambda m: m.group(1) + escape(text, quote=True) + m.group(2), s)
    if n != 1:
        sys.exit(f"{cid}: {n} trafien")

s = re.sub(r'<mxCell id="arr_[^"]+"[^>]*>.*?</mxCell>', "", s)
edges = []
for src, dst, x, y in ARROWS:
    style = ("endArrow=classic;endFill=1;html=1;rounded=0;strokeColor=#E00000;strokeWidth=3;"
             "exitX=0.5;exitY=1;exitDx=0;exitDy=0;"
             f"entryX={x};entryY={y};entryDx=0;entryDy=0;")
    edges.append(f'<mxCell id="arr_{src}" style="{style}" edge="1" parent="1" source="{src}" '
                 f'target="{dst}"><mxGeometry relative="1" as="geometry" /></mxCell>')
s = s.replace("</root>", "".join(edges) + "</root>", 1)
open(DRAWIO, "w", encoding="utf-8", newline="").write(s)
print(len(edges), "strzalek,", len(TEXTS), "opisow")
