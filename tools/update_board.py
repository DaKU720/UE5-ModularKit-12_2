"""Aktualizacja Modules_plan.drawio (poprawka po uwagach prowadzącego, 01.12.2026).

1. Wkleja screenshoty blockoutu 01-06 (Modules plan/NN_Nazwa.png) w ramki "Screenshot blockoutu".
2. Poprawione opisy modułów Dawida (TEXTS).
3. Dokłada nowe referencje z czerwonymi ramkami i legendą (NEW_REFS), m.in. dla 09 i 15.
4. Ramki screenshotów 07-24: podpis, kto wkleja blockout.

Idempotentny: komórki dodane przez skrypt mają id z prefiksem "u_" i są usuwane na starcie.
Użycie: uv run --no-project --with pillow python tools/update_board.py
"""
import base64
import io
import os
import re
import sys
from html import escape

from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(REPO, "Modules plan")
REFS = os.path.join(REPO, "References")
DRAWIO = os.path.join(PLAN, "Modules_plan.drawio")

# screenshoty blockoutu: ramka na boardzie -> plik w Modules plan/ (brakujące pliki są pomijane)
SHOTS = {
    # Dawid
    "c23": "01_Wall_Solid.png", "c39": "02_Wall_Half.png", "c58": "03_Wall_Window.png",
    "c80": "04_Wall_Door.png", "c99": "05_Wall_Shopfront.png", "c114": "06_Corner_Pillar.png",
    # Maja
    "c130": "08_Floor_Ledge.png", "c142": "09_Foundation_Plinth.png", "c154": "10_Roof_Parapet.png",
    "c174": "11_Roof_Corrugated.png", "c190": "12_Awning.png", "c208": "17_Rooftop_Equipment.png",
    # Maria
    "c223": "07_Floor_Slab.png", "c238": "13_Balcony.png", "c253": "14_Railing.png",
    "c262": "15_Stairs_Metal.png", "c281": "16_Addon_Box.png", "c300": "24_Props_Barrels.png",
    # Zuza
    "c319": "18_Utility_Pole.png", "c334": "19_Neon_Vertical.png", "c350": "20_Neon_Horizontal.png",
    "c369": "21_AC_Unit.png", "c385": "22_Cables_Pipes.png", "c397": "23_Vending_Machine.png",
}
MAX_W = 1320  # szerokość sekcji modułu minus marginesy

# ramka screenshotu -> osoba (moduły 07-24)
PLACEHOLDERS = {
    "c130": "Maja", "c142": "Maja", "c154": "Maja", "c174": "Maja", "c190": "Maja", "c208": "Maja",
    "c223": "Maria", "c238": "Maria", "c253": "Maria", "c262": "Maria", "c281": "Maria", "c300": "Maria",
    "c319": "Zuza", "c334": "Zuza", "c350": "Zuza", "c369": "Zuza", "c385": "Zuza", "c397": "Zuza",
}

# nowe referencje: (x, y, wysokość, plik, [(fx0, fy0, fx1, fy1, numer, opis)], (x, y) legendy)
# ramki jako ułamki szerokości/wysokości obrazu
NEW_REFS = [
    # 09 Foundation_Plinth (obok istniejącego zdjęcia c138)
    (1803, 1788, 360, "detail_foundation_01.jpg", [
        (0.39, 0.60, 0.78, 0.70, 2, "betonowy cokół z odpryskami pod ścianą"),
        (0.77, 0.61, 0.83, 0.71, 3, "wysunięty blok cokołu"),
    ], (1803, 2158)),
    (2293, 1788, 360, "exterior_kowloon-walled-city_front.jpg", [
        (0.00, 0.88, 0.77, 0.97, 4, "brudny pas przy chodniku"),
    ], (2293, 2158)),
    # 15 Stairs_Metal (zamiast szarego boxu "brak referencji")
    (3080, 4294, 360, "detail_stairs_01.jpg", [
        (0.35, 0.58, 0.80, 0.97, 1, "bieg: stalowe policzki i stopnie"),
        (0.13, 0.43, 0.42, 0.62, 2, "spocznik z barierką z prętów"),
    ], (3080, 4664)),
    (3390, 4294, 360, "detail_stairs_02.jpg", [
        (0.69, 0.42, 0.90, 0.58, 3, "podest z blachy perforowanej"),
        (0.12, 0.67, 0.31, 0.80, 4, "barierka z siatką"),
    ], (3390, 4664)),
    (3700, 4294, 360, "detail_stairs_03.jpg", [
        (0.08, 0.02, 0.42, 0.72, 5, "schody na fasadzie, cała kondygnacja"),
    ], (3700, 4664)),
]

# opisy modułów Dawida po poprawkach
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

# zmiany wartości istniejących komórek
VALUES = {
    "c135": "<b>Referencje:</b> exterior_neon-tower-corner.png, detail_foundation_01.jpg, "
            "exterior_kowloon-walled-city_front.jpg",
    "c137": "Cokół pod ścianami parteru: niski, szerszy od ściany blok, który osadza budynek w ziemi i "
            "maskuje nierówny teren. Beton z odpryskami (detail_foundation_01), brud i zacieki przy samym "
            "dole, od strony ulicy zabrudzony pas przy chodniku (exterior_kowloon-walled-city_front).",
    "c258": "<b>Referencje:</b> detail_stairs_01.jpg, detail_stairs_02.jpg, detail_stairs_03.jpg",
    "c260": "Zewnętrzne schody metalowe na jedną kondygnację (3 m w górę na 3 m długości): stalowe "
            "policzki, stopnie z kratki albo blachy perforowanej, spocznik, barierka z prętów lub "
            "siatki i wsporniki mocujące do ściany (jak detail_stairs_01 i detail_stairs_02).",
}

# usunięte komórki (np. szary box "brak referencji")
REMOVE = ["c261"]

# przesunięcia komórek w pionie (id -> dy)
MOVE = {"c142": 20, "c262": 46}

# zmiany wysokości komórek (id -> nowa wysokość)
HEIGHT = {"c254": 1140}


def data_uri(img, max_w=900):
    im = img.convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
    return "data:image/jpeg," + base64.b64encode(buf.getvalue()).decode()


def cell(cid, value, style, x, y, w, h):
    return (f'<mxCell id="{cid}" value="{escape(value, quote=True)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry" /></mxCell>')


IMG_STYLE = "shape=image;verticalLabelPosition=bottom;verticalAlign=top;imageAspect=0;aspect=fixed;image={};"
FRAME = "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#E00000;strokeWidth=3;"
BADGE = ("ellipse;whiteSpace=wrap;html=1;fillColor=#E00000;strokeColor=none;fontColor=#FFFFFF;"
         "fontStyle=1;fontSize=14;fontFamily=Arial;")
LEGEND = ("text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;strokeColor=none;fillColor=none;"
          "fontFamily=Arial;fontSize=15;fontColor=#E00000;")


def set_attr(s, cid, attr, val):
    pat = re.compile(r'(<mxCell id="%s" [^>]*?%s=")[^"]*(")' % (cid, attr))
    s, n = pat.subn(lambda m: m.group(1) + val + m.group(2), s)
    if n != 1:
        sys.exit(f"{cid}.{attr}: {n} trafien")
    return s


def set_geom(s, cid, **kw):
    pat = re.compile(r'(<mxCell id="%s" .*?<mxGeometry )([^>]*)(/>)' % cid, re.S)
    m = pat.search(s)
    if not m:
        sys.exit(f"{cid}: brak geometrii")
    g = m.group(2)
    for k, v in kw.items():
        g = re.sub(r'\b%s="[^"]*"' % k, f'{k}="{v}"', g)
    return s[:m.start(2)] + g + s[m.end(2):]


def get_geom(s, cid):
    m = re.search(r'<mxCell id="%s" .*?<mxGeometry ([^>]*)/>' % cid, s, re.S)
    return {k: float(v) for k, v in re.findall(r'\b([xywh]\w*)="([-\d.]+)"', m.group(1))}


def main():
    s = open(DRAWIO, encoding="utf-8").read()
    s = re.sub(r'<mxCell id="u_[^"]+"[^>]*>.*?</mxCell>', "", s, flags=re.S)
    s = re.sub(r'<mxCell id="arr_[^"]+"[^>]*>.*?</mxCell>', "", s, flags=re.S)

    # zmiany układu tylko raz (po pierwszym uruchomieniu c261 już nie istnieje)
    if all(f'<mxCell id="{cid}" ' in s for cid in REMOVE):
        for cid in REMOVE:
            s = re.sub(r'<mxCell id="%s" [^>]*>.*?</mxCell>' % cid, "", s, flags=re.S)
        for cid, dy in MOVE.items():
            g = get_geom(s, cid)
            s = set_geom(s, cid, y=f"{g['y'] + dy:.1f}")
        for cid, h in HEIGHT.items():
            s = set_geom(s, cid, height=f"{h:.1f}")

    for cid, text in {**TEXTS, **VALUES}.items():
        s = set_attr(s, cid, "value", escape(text, quote=True))

    # 1. screenshoty (proporcje obrazu, wysokość ramki 420 bez zmian, szerokość max MAX_W)
    shots = {cid: fn for cid, fn in SHOTS.items() if os.path.exists(os.path.join(PLAN, fn))}
    for cid, fn in shots.items():
        g = get_geom(s, cid)
        im = Image.open(os.path.join(PLAN, fn))
        h = 420.0
        w = h * im.width / im.height
        if w > MAX_W:
            w, h = MAX_W, MAX_W * im.height / im.width
        style = (IMG_STYLE.format(data_uri(im, 1200)) +
                 "strokeColor=#888888;strokeWidth=2;imageBorder=#888888;")
        s = set_attr(s, cid, "value", "")
        s = set_attr(s, cid, "style", style)
        s = set_geom(s, cid, width=f"{w:.1f}", height=f"{h:.1f}")

    # 4. ramki bez screenshotu
    for cid, who in PLACEHOLDERS.items():
        if cid in REMOVE or cid in shots:
            continue
        s = set_attr(s, cid, "value", escape(f"Screenshot blockoutu: wkleja {who} (blockout w trakcie)", quote=True))

    # 3. nowe referencje
    new = []
    for k, (x, y, h, fn, frames, legend_xy) in enumerate(NEW_REFS):
        im = Image.open(os.path.join(REFS, fn))
        w = h * im.width / im.height
        new.append(cell(f"u_img{k}", "", IMG_STYLE.format(data_uri(im)), x, y, w, h))
        lx, ly = legend_xy
        for j, (fx0, fy0, fx1, fy1, num, txt) in enumerate(frames):
            fx, fy = x + fx0 * w, y + fy0 * h
            new.append(cell(f"u_fr{k}_{j}", "", FRAME, fx, fy, (fx1 - fx0) * w, (fy1 - fy0) * h))
            new.append(cell(f"u_bd{k}_{j}", str(num), BADGE, fx - 2, fy - 2, 24, 24))
            new.append(cell(f"u_lg{k}_{j}", f"{num}. {txt}", LEGEND, lx, ly + 22 * j, max(w, 240), 22))
    s = s.replace("</root>", "".join(new) + "</root>", 1)

    open(DRAWIO, "w", encoding="utf-8", newline="").write(s)
    print("screeny:", len(shots), "/", len(SHOTS), "| nowe refy:", len(NEW_REFS),
          "| bez screena:", sorted(set(SHOTS) - set(shots)))


if __name__ == "__main__":
    main()
