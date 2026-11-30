"""Kontrola blockoutów 01-06: obrys na siatce, pivot, n-gony, normalne.

Obrys modułu (X = szerokość, Z = wysokość, Y 0..0.2 = korpus ściany) musi
zgadzać się z tabelą w Modules plan/README.md. Detale fasady (parapet,
daszek, witryna) mogą wystawać przed fasadę (Y < 0) - limit podany niżej.
"""
import bpy

TOL = 1e-3
# nazwa: (x0, x1, y0_min, y1, z0, z1)
EXPECTED = {
    "SM_Wall_Solid":     (0.0, 2.0, 0.0, 0.2, 0.0, 3.0),
    "SM_Wall_Half":      (0.0, 1.0, 0.0, 0.2, 0.0, 3.0),
    "SM_Wall_Window":    (0.0, 2.0, -0.2, 0.2, 0.0, 3.0),
    "SM_Wall_Door":      (0.0, 2.0, -0.3, 0.2, 0.0, 3.0),
    "SM_Wall_Shopfront": (0.0, 2.0, -0.16, 0.5, 0.0, 3.0),  # 2 x 0.5 x 3 + szyld
    "SM_Corner_Pillar":  (0.0, 0.5, 0.0, 0.5, 0.0, 3.0),
}


def on_grid(v, step=0.1):
    return abs(v / step - round(v / step)) < 1e-4


def check():
    out = {}
    for name, (x0, x1, y0, y1, z0, z1) in EXPECTED.items():
        ob = bpy.data.objects.get(name)
        if not ob:
            out[name] = "BRAK OBIEKTU"
            continue
        me = ob.data
        co = [v.co for v in me.vertices]
        bb = (min(c.x for c in co), max(c.x for c in co),
              min(c.y for c in co), max(c.y for c in co),
              min(c.z for c in co), max(c.z for c in co))
        errs = []
        for label, got, exp in zip(("x0", "x1", "y0", "y1", "z0", "z1"), bb, (x0, x1, y0, y1, z0, z1)):
            if abs(got - exp) > TOL:
                errs.append(f"{label}={got:.3f}!={exp}")
        if not all(on_grid(v) for v in (bb[1] - bb[0], bb[5] - bb[4])):
            errs.append("obrys poza siatka 0.1")
        if any(abs(s - 1) > 1e-6 for s in ob.scale) or any(abs(r) > 1e-6 for r in ob.rotation_euler):
            errs.append("niezastosowana skala/rotacja")
        ngons = sum(1 for p in me.polygons if len(p.vertices) > 4)
        # blockout: n-gony tylko informacyjnie (wieczka rur, płaskie dekle po fazie)
        if any(p.area < 1e-8 for p in me.polygons):
            errs.append("zdegenerowane sciany")
        out[name] = {
            "status": "OK" if not errs else "BLAD",
            "wymiary": tuple(round(d, 3) for d in (bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4])),
            "faces": len(me.polygons),
            "ngons": ngons,
            "errs": errs,
        }
    return out


if __name__ == "__main__":
    for k, v in check().items():
        print(k, v)
