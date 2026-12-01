"""Zdjęcia referencyjne w Blockout_Dawid.blend jako Image Empties nad modułami (w kolumnie).

Kolekcja "References" jest ukryta (oko w Outlinerze) - włączasz, gdy potrzebujesz.
Ścieżki do obrazów są względne (//../References/...), więc działa po klonie repo
bez pakowania zdjęć w .blend. Przypisanie refów = pole "Referencje" na boardzie.
"""
import os
import bpy
from math import radians

# repo = folder nad blockout/ (skrypt odpalany w otwartym Blockout_Dawid.blend)
REPO = os.path.dirname(bpy.path.abspath("//").rstrip("/\\"))
REFS = {
    "SM_Wall_Solid": ["material_concrete_01.png", "material_dirty-plaster_01.png"],
    "SM_Wall_Half": ["material_concrete_01.png", "exterior_kato-japanese-building.jpg"],
    "SM_Wall_Window": ["detail_window_01.png", "detail_window_03.png"],
    "SM_Wall_Door": ["detail_door_02.png", "detail_door_03.png"],
    "SM_Wall_Shopfront": ["detail_door_01.png", "detail_door_04.png"],
    "SM_Corner_Pillar": ["exterior_neon-tower-corner.png"],
}
SIZE = 1.6   # dłuższy bok obrazka w metrach
GAP = 0.1


def build():
    col = bpy.data.collections.get("References")
    if col:
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        col = bpy.data.collections.new("References")
        bpy.context.scene.collection.children.link(col)

    made = []
    for mod, files in REFS.items():
        ob = bpy.data.objects[mod]
        cx = ob.location.x + ob.dimensions.x / 2
        z = 3.3                                           # nad modułem, kolejne refy wyżej
        for fn in files:
            path = os.path.join(REPO, "References", fn)
            img = bpy.data.images.get(fn) or bpy.data.images.load(path, check_existing=True)
            img.filepath = bpy.path.relpath(path)
            e = bpy.data.objects.new(f"REF_{mod[3:]}_{os.path.splitext(fn)[0]}", None)
            e.empty_display_type = 'IMAGE'
            e.data = img
            e.empty_display_size = SIZE
            e.empty_image_offset = (-0.5, 0.0)            # dół obrazka na wysokości z
            e.rotation_euler = (radians(90), 0, 0)       # pionowo, przodem do -Y jak fasada
            e.location = (cx, ob.location.y + 0.6, z)     # nad modułem, lekko za nim
            e.empty_image_side = 'FRONT'
            e.hide_select = True
            col.objects.link(e)
            made.append(e.name)
            w, h = img.size
            z += SIZE * min(1.0, h / max(w, 1) if w >= h else 1.0) + GAP

    lc = bpy.context.view_layer.layer_collection.children["References"]
    lc.hide_viewport = True          # ukryte, włączasz okiem w Outlinerze
    col.hide_render = True
    return made


if __name__ == "__main__":
    print(build())
