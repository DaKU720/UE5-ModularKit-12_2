"""Eksport boardu: osobny PDF dla każdego modułu (+ zbiorczy Modules_plan.pdf).

Czyta Modules_plan.drawio i sam rysuje każdą sekcję modułu (Pillow), więc nie
trzeba instalować draw.io. Odpal po każdej zmianie boardu:
    uv run --no-project --with pillow python tools/export_module_pdfs.py
Wynik: Modules plan/moduly/NN_Nazwa.pdf oraz Modules plan/Modules_plan.pdf
"""
import base64
import html
import io
import os
import re
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(REPO, "Modules plan")
OUT = os.path.join(PLAN, "moduly")
S = 2  # skala renderu (2 px na jednostkę drawio)
FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"


def style_of(c):
    st = {}
    for part in (c.get("style") or "").split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            st[k] = v
        elif part:
            st[part] = "1"
    return st


def geom(c):
    g = c.find("mxGeometry")
    return tuple(float(g.get(k, 0)) for k in ("x", "y", "width", "height"))


def font(size, bold):
    return ImageFont.truetype(FONT_B if bold else FONT, int(size * S))


def runs(value):
    """HTML z drawio -> lista (tekst, pogrubiony)."""
    v = html.unescape(value).replace("<br>", "\n")
    out = []
    for bold, txt in re.findall(r"<b>(.*?)</b>|([^<]+)", v):
        if bold:
            out.append((bold, True))
        elif txt:
            out.append((txt, False))
    return out or [(re.sub("<[^>]+>", "", v), False)]


def draw_text(d, x, y, w, value, st):
    size = float(st.get("fontSize", 12))
    color = st.get("fontColor", "#222222")
    base_bold = st.get("fontStyle") == "1"
    words = []
    for txt, b in runs(value):
        for i, part in enumerate(txt.split("\n")):
            if i:
                words.append(("\n", False))
            words += [(wd, b or base_bold) for wd in part.split(" ") if wd]
    lines, line, lw = [], [], 0
    for wd, b in words:
        if wd == "\n":
            lines.append(line); line, lw = [], 0; continue
        f = font(size, b)
        ww = d.textlength(wd + " ", font=f)
        if line and lw + ww > w * S:
            lines.append(line); line, lw = [], 0
        line.append((wd, b)); lw += ww
    lines.append(line)
    lh = size * 1.25 * S
    total_h = lh * len(lines)
    cy = y * S
    for ln in lines:
        lw = sum(d.textlength(wd + " ", font=font(size, b)) for wd, b in ln)
        cx = x * S
        if st.get("align") == "center":
            cx = x * S + (w * S - lw) / 2
        for wd, b in ln:
            f = font(size, b)
            d.text((cx, cy), wd, font=f, fill=color)
            cx += d.textlength(wd + " ", font=f)
        cy += lh
    return total_h


def decode_image(st):
    src = st.get("image", "")
    m = re.match(r"data:image/\w+,(.*)", src)
    if not m:
        return None
    return Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert("RGB")


def arrow(d, p0, p1, color, width):
    d.line([p0, p1], fill=color, width=int(width * S))
    import math
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    L = 14 * S
    a, b = ang + math.radians(155), ang - math.radians(155)
    d.polygon([p1, (p1[0] + L * math.cos(a), p1[1] + L * math.sin(a)),
               (p1[0] + L * math.cos(b), p1[1] + L * math.sin(b))], fill=color)


def render_section(cells, by_id, sec):
    sx, sy, sw, sh = geom(sec)
    img = Image.new("RGB", (int(sw * S), int(sh * S)), "white")
    d = ImageDraw.Draw(img)

    def inside(c):
        x, y, w, h = geom(c)
        return sx <= x and sy <= y and x + w <= sx + sw + 1 and y + h <= sy + sh + 1

    def box(c):
        x, y, w, h = geom(c)
        return ((x - sx) * S, (y - sy) * S, (x - sx + w) * S, (y - sy + h) * S)

    d.rectangle((0, 0, sw * S - 1, sh * S - 1), outline="#BBBBBB", width=2 * S)
    for c in cells:
        if c.get("edge") == "1" or c is sec or c.find("mxGeometry") is None or not inside(c):
            continue
        st = style_of(c)
        x0, y0, x1, y1 = box(c)
        if st.get("shape") == "image":
            im = decode_image(st)
            if im:
                img.paste(im.resize((int(x1 - x0), int(y1 - y0)), Image.LANCZOS), (int(x0), int(y0)))
            if st.get("imageBorder"):
                d.rectangle((x0, y0, x1, y1), outline=st["imageBorder"], width=2 * S)
        elif "ellipse" in st:
            d.ellipse((x0, y0, x1, y1), fill=st.get("fillColor", "#E00000"))
            f = font(float(st.get("fontSize", 14)), True)
            t = c.get("value") or ""
            d.text(((x0 + x1) / 2, (y0 + y1) / 2), t, font=f, fill=st.get("fontColor", "#FFF"), anchor="mm")
        elif "text" in st:
            gx, gy, gw, gh = geom(c)
            draw_text(d, gx - sx, gy - sy, gw, c.get("value") or "", st)
        else:
            fill = st.get("fillColor")
            fill = None if fill in (None, "none") else fill
            stroke = st.get("strokeColor", "#000000")
            stroke = None if stroke == "none" else stroke
            d.rectangle((x0, y0, x1, y1), fill=fill, outline=stroke,
                        width=int(float(st.get("strokeWidth", 1)) * S))
            if c.get("value"):
                gx, gy, gw, gh = geom(c)
                tst = dict(st, align="center")
                draw_text(d, gx - sx, gy - sy + gh / 2 - 12, gw, c.get("value"), tst)
    for c in cells:  # strzałki na wierzchu
        if c.get("edge") != "1":
            continue
        src, dst = by_id.get(c.get("source")), by_id.get(c.get("target"))
        if src is None or dst is None or not inside(src):
            continue
        st = style_of(c)
        a, b = box(src), box(dst)
        p0 = (a[0] + (a[2] - a[0]) * float(st.get("exitX", 0.5)), a[1] + (a[3] - a[1]) * float(st.get("exitY", 1)))
        p1 = (b[0] + (b[2] - b[0]) * float(st.get("entryX", 0.5)), b[1] + (b[3] - b[1]) * float(st.get("entryY", 0.5)))
        arrow(d, p0, p1, st.get("strokeColor", "#E00000"), float(st.get("strokeWidth", 2)))
    return img


def main():
    root = ET.parse(os.path.join(PLAN, "Modules_plan.drawio")).getroot()
    cells = list(root.iter("mxCell"))
    by_id = {c.get("id"): c for c in cells}
    sections = [c for c in cells if c.find("mxGeometry") is not None and not c.get("value")
                and style_of(c).get("strokeColor") == "#BBBBBB" and geom(c)[2] == 1400.0]
    os.makedirs(OUT, exist_ok=True)
    pages = []
    for sec in sections:
        sx, sy, _, _ = geom(sec)
        title = next(c.get("value") for c in cells if c.find("mxGeometry") is not None
                     and geom(c)[:2] == (sx + 40, sy + 40))
        num, name = [t.strip() for t in html.unescape(title).split("·")]
        name = name.split(" (")[0]
        pages.append((num, name, render_section(cells, by_id, sec)))
    pages.sort(key=lambda p: p[0])
    for num, name, im in pages:
        im.save(os.path.join(OUT, f"{num}_{name}.pdf"), "PDF", resolution=150)
    first, *rest = [p[2] for p in pages]
    first.save(os.path.join(PLAN, "Modules_plan.pdf"), "PDF", resolution=150, save_all=True, append_images=rest)
    print(len(pages), "modulow:", ", ".join(f"{n}_{m}" for n, m, _ in pages))


if __name__ == "__main__":
    main()
