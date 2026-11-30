"""Blockout modułów 01-06 (Dawid) - Cyberpunk Sci-Fi Slum Habitation Block.

Uruchamiany w Blenderze (MCP albo Scripting > Run Script). Odtwarzalny:
usuwa poprzednie obiekty SM_* / kolekcje Modules i Preview i buduje od nowa.

Konwencje (Modules plan/README.md):
- jednostki: metry, Unit Scale 1.0, siatka 0.5 m (detale 0.1 m)
- pivot = dolny lewy narożnik od strony fasady (origin obiektu w (0,0,0) meshu)
- fasada leży w płaszczyźnie Y=0 i patrzy w -Y (widok Front w Blenderze),
  ściana idzie w +Y na grubość 0.2 m
- Wall_Shopfront: ściana 0.5 m grubości, witryna cofnięta w niej
  (lico fasady w Y=0 jak w reszcie ścian, tył w Y=0.5)
- parapet, daszek i lampa mogą wystawać przed fasadę (Y < 0)
- części z innym materiałem (szkło, metal, neon) to osobne sloty materiałów
"""
import bpy
import bmesh
from math import pi, cos, sin

T = 0.2   # grubość ściany
H = 3.0   # kondygnacja

MATS = {
    "M_Concrete": (0.55, 0.55, 0.55, 1.0),
    "M_Metal":    (0.18, 0.19, 0.21, 1.0),
    "M_Glass":    (0.25, 0.55, 0.75, 1.0),
    "M_Neon":     (1.00, 0.15, 0.55, 1.0),
    "M_Rust":     (0.55, 0.30, 0.15, 1.0),
    "M_Decal":    (0.85, 0.80, 0.65, 1.0),
}


def get_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    col = MATS[name]
    m.diffuse_color = col
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = col
        if name == "M_Neon":
            bsdf.inputs["Emission Color"].default_value = col
            bsdf.inputs["Emission Strength"].default_value = 5.0
        if name == "M_Glass":
            bsdf.inputs["Roughness"].default_value = 0.05
    return m


# ---------------------------------------------------------------- prymitywy bmesh

def add_box(bm, x0, y0, z0, x1, y1, z1, mat=0):
    v = [bm.verts.new(p) for p in (
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
              (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f]).material_index = mat


def add_cyl_z(bm, cx, cy, r, z0, z1, seg=12, mat=0):
    lo = [bm.verts.new((cx + r * cos(2 * pi * i / seg), cy + r * sin(2 * pi * i / seg), z0)) for i in range(seg)]
    hi = [bm.verts.new((cx + r * cos(2 * pi * i / seg), cy + r * sin(2 * pi * i / seg), z1)) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((lo[i], lo[j], hi[j], hi[i])).material_index = mat
    bm.faces.new(list(reversed(lo))).material_index = mat
    bm.faces.new(hi).material_index = mat


def add_wall_with_holes(bm, w, h, t, holes, y0=0.0, mat=0):
    """Ściana w*h*t (fasada y0, grubość w +Y) z prostokątnymi otworami.

    holes: lista (x0, z0, x1, z1). Fasada to siatka quadów na cięciach
    wszystkich otworów, bez komórek otworów; extrude daje ościeża.
    Wynik: same quady, manifold.
    """
    xs = sorted({0.0, w, *[c for hl in holes for c in (hl[0], hl[2])]})
    zs = sorted({0.0, h, *[c for hl in holes for c in (hl[1], hl[3])]})
    grid = {(i, k): bm.verts.new((x, y0, z)) for i, x in enumerate(xs) for k, z in enumerate(zs)}

    def in_hole(xa, za, xb, zb):
        cx, cz = (xa + xb) / 2, (za + zb) / 2
        return any(hl[0] < cx < hl[2] and hl[1] < cz < hl[3] for hl in holes)

    faces = []
    for i in range(len(xs) - 1):
        for k in range(len(zs) - 1):
            if in_hole(xs[i], zs[k], xs[i + 1], zs[k + 1]):
                continue
            # kolejność -> normalna w -Y (fasada patrzy na widok Front)
            f = bm.faces.new((grid[i, k], grid[i + 1, k], grid[i + 1, k + 1], grid[i, k + 1]))
            f.material_index = mat
            faces.append(f)
    for v in [v for v in grid.values() if not v.link_faces]:
        bm.verts.remove(v)
    ext = bmesh.ops.extrude_face_region(bm, geom=faces)
    moved = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=moved, vec=(0, t, 0))
    for g in ext["geom"]:
        if isinstance(g, bmesh.types.BMFace):
            g.material_index = mat


def add_frame(bm, x0, z0, x1, z1, y0, y1, b, mat):
    """Rama z 4 belek o szerokości b w otworze (x0..x1, z0..z1)."""
    add_box(bm, x0, y0, z0, x0 + b, y1, z1, mat)
    add_box(bm, x1 - b, y0, z0, x1, y1, z1, mat)
    add_box(bm, x0 + b, y0, z0, x1 - b, y1, z0 + b, mat)
    add_box(bm, x0 + b, y0, z1 - b, x1 - b, y1, z1, mat)


def add_pane(bm, x0, z0, x1, z1, y, mat):
    """Szyba jako pojedynczy quad (blockout), normalna w -Y."""
    v = [bm.verts.new(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]
    bm.faces.new(v).material_index = mat


# ---------------------------------------------------------------- moduły
# indeksy slotów: 0 Concrete, 1 Metal, 2 Glass, 3 Neon, 4 Rust, 5 Decal
C, M, G, N, R, D = range(6)


def chamfer_front(bm, w, r=0.03):
    """Faza na pionowych krawędziach od strony fasady (x=0 i x=w, y=0)."""
    edges = [e for e in bm.edges
             if all(abs(v.co.y) < 1e-6 for v in e.verts)
             and abs(e.verts[0].co.x - e.verts[1].co.x) < 1e-6
             and (abs(e.verts[0].co.x) < 1e-6 or abs(e.verts[0].co.x - w) < 1e-6)]
    bmesh.ops.bevel(bm, geom=edges, offset=r, segments=1, affect='EDGES', profile=0.5)


def m01_wall_solid(bm):
    add_wall_with_holes(bm, 2.0, H, T, [], mat=C)
    chamfer_front(bm, 2.0)


def m02_wall_half(bm):
    add_wall_with_holes(bm, 1.0, H, T, [], mat=C)
    chamfer_front(bm, 1.0)


def m03_wall_window(bm):
    hole = (0.5, 0.9, 1.5, 2.4)          # okno 1 x 1.5, parapet na 0.9 m
    add_wall_with_holes(bm, 2.0, H, T, [hole], mat=C)
    chamfer_front(bm, 2.0)
    # rama-skrzynka wystająca z fasady (ref: detail_window_03)
    add_frame(bm, 0.4, 0.8, 1.6, 2.5, -0.15, 0.0, 0.1, M)          # obudowa na licu fasady
    add_frame(bm, *hole[:2], *hole[2:], -0.15, 0.1, 0.05, M)       # wkład ramy w otworze
    add_box(bm, 0.97, -0.1, 0.95, 1.03, -0.04, 2.35, M)            # podział na 2 skrzydła
    add_pane(bm, 0.55, 0.95, 1.45, 2.35, -0.07, G)                 # szyba = osobny materiał
    add_box(bm, 0.45, -0.2, 0.76, 1.55, 0.0, 0.8, M)               # mały parapet z blachy


def m04_wall_door(bm):
    hole = (0.5, 0.0, 1.5, 2.2)          # drzwi 1 x 2.2
    add_wall_with_holes(bm, 2.0, H, T, [hole], mat=C)
    chamfer_front(bm, 2.0)
    add_box(bm, 0.5, 0.05, 2.15, 1.5, 0.15, 2.2, M)                 # futryna: nadproże
    add_box(bm, 0.5, 0.05, 0.0, 0.55, 0.15, 2.15, M)                # futryna L
    add_box(bm, 1.45, 0.05, 0.0, 1.5, 0.15, 2.15, M)                # futryna P
    add_box(bm, 0.55, 0.08, 0.0, 1.45, 0.12, 2.15, R)               # skrzydło z blachy
    add_box(bm, 0.4, -0.3, 2.3, 1.6, 0.0, 2.4, M)                   # daszek nad wejściem
    add_box(bm, 0.9, -0.12, 2.42, 1.1, 0.0, 2.52, N)                # lampa nad drzwiami
    add_box(bm, 1.6, -0.01, 0.9, 1.95, 0.0, 1.9, D)                 # pole na plakaty/naklejki (decale)


def m05_wall_shopfront(bm):
    D_ = 0.5                             # głębokość: witryna cofnięta w ścianie
    hole = (0.2, 0.4, 1.8, 2.5)
    add_wall_with_holes(bm, 2.0, H, D_, [hole], mat=C)
    chamfer_front(bm, 2.0)
    # szyld neonowy na licu fasady nad wnęką (ref: detail_door_01, detail_door_04)
    add_box(bm, 0.1, -0.15, 2.55, 1.9, 0.0, 2.95, M)                # skrzynka szyldu
    add_box(bm, 0.15, -0.16, 2.6, 1.85, -0.15, 2.9, N)              # lico neonu (emissive)
    add_box(bm, 0.2, 0.0, 2.2, 1.8, 0.3, 2.5, M)                    # kaseta rolety we wnęce
    add_frame(bm, 0.2, 0.4, 1.8, 2.2, 0.35, 0.45, 0.06, M)          # rama witryny
    add_box(bm, 0.97, 0.37, 0.46, 1.03, 0.43, 2.14, M)              # słupek
    add_pane(bm, 0.26, 0.46, 1.74, 2.14, 0.40, G)                   # szyba
    add_box(bm, 0.2, 0.0, 0.4, 0.26, 0.06, 2.2, R)                  # prowadnica rolety L
    add_box(bm, 1.74, 0.0, 0.4, 1.8, 0.06, 2.2, R)                  # prowadnica rolety P


def m06_corner_pillar(bm):
    add_box(bm, 0.025, 0.025, 0.0, 0.475, 0.475, 2.9, C)            # trzon (faza = cofnięcie)
    add_box(bm, 0.0, 0.0, 0.0, 0.5, 0.5, 0.3, C)                    # cokół
    add_box(bm, 0.0, 0.0, 2.9, 0.5, 0.5, 3.0, C)                    # opaska stropu
    add_cyl_z(bm, 0.25, 0.04, 0.035, 0.3, 2.9, seg=12, mat=R)       # rura spustowa
    for z in (0.9, 1.9):                                            # obejmy
        add_box(bm, 0.2, 0.005, z, 0.3, 0.025, z + 0.05, M)


MODULES = [
    ("SM_Wall_Solid", m01_wall_solid),
    ("SM_Wall_Half", m02_wall_half),
    ("SM_Wall_Window", m03_wall_window),
    ("SM_Wall_Door", m04_wall_door),
    ("SM_Wall_Shopfront", m05_wall_shopfront),
    ("SM_Corner_Pillar", m06_corner_pillar),
]


# ---------------------------------------------------------------- scena

def reset_collection(name):
    col = bpy.data.collections.get(name)
    if col:
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def build():
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = 'METERS'

    for o in [o for o in bpy.data.objects if o.name in ("Cube",)]:
        bpy.data.objects.remove(o, do_unlink=True)

    mats = [get_mat(n) for n in MATS]
    col = reset_collection("Modules")
    objs = {}
    x = 0.0
    for name, fn in MODULES:
        old = bpy.data.meshes.get(name)
        if old:
            bpy.data.meshes.remove(old)
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        fn(bm)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        ob.location = (x, 0.0, 0.0)
        objs[name] = ob
        x += me_width(me) + 1.0
    build_preview(objs)
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type == 'VIEW_3D':
            sp = area.spaces.active
            sp.overlay.grid_scale = 0.5
            sp.shading.type = 'SOLID'
            sp.shading.color_type = 'MATERIAL'
    return {n: tuple(round(d, 4) for d in o.dimensions) for n, o in objs.items()}


def me_width(me):
    xs = [v.co.x for v in me.vertices]
    return max(xs) - min(xs)


def build_preview(objs):
    """Składak 2 kondygnacje x 7 m + narożniki - test łączenia na siatce."""
    col = reset_collection("Preview")
    oy = 6.0  # przesunięcie za rzędem modułów

    def place(name, x, z, rot=0.0, y=0.0):
        src = objs[name]
        o = bpy.data.objects.new(f"PV_{name[3:]}", src.data)   # linked duplicate
        o.location = (x, oy + y, z)
        o.rotation_euler = (0, 0, rot)
        col.objects.link(o)

    rows = [
        (0.0, ["SM_Wall_Door", "SM_Wall_Shopfront", "SM_Wall_Solid", "SM_Wall_Half"]),
        (H,   ["SM_Wall_Window", "SM_Wall_Window", "SM_Wall_Half", "SM_Wall_Solid"]),
    ]
    for z, names in rows:
        x = 0.0
        for n in names:
            place(n, x, z)
            x += me_width(objs[n].data)
        place("SM_Corner_Pillar", -0.5, z)       # lewy narożnik
        place("SM_Corner_Pillar", x, z)          # prawy narożnik
        # ściana boczna za lewym narożnikiem, obrócona o 90 st. (fasada w -X)
        place("SM_Wall_Window" if z else "SM_Wall_Solid", -0.5, z, rot=-pi / 2, y=2.5)


if __name__ == "__main__":
    print(build())
