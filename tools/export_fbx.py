"""Eksport modułów z kolekcji Modules do FBX pod UE5 (jeden plik na moduł).

- obiekt na czas eksportu przesunięty do (0,0,0), więc pivot w UE = pivot modułu
- Unit Scale 1.0 (metry) -> w UE 1 m = 100 cm, moduły łapią się na snap 50 cm
- osie: domyślne Blendera (-Z forward, Y up), importer UE przelicza je sam
- tylko geometria: bez animacji, bez leaf bones, smoothing = Face
Wynik: FBX/SM_*.fbx
"""
import os
import bpy

# repo/FBX (skrypt odpalany w otwartym pliku blockout/Blockout_<Imię>.blend)
OUT = os.path.join(os.path.dirname(bpy.path.abspath("//").rstrip("/\\")), "FBX")


def export_all():
    os.makedirs(OUT, exist_ok=True)
    files = []
    mods = list(bpy.data.collections["Modules"].objects)
    for ob in mods:
        bpy.ops.object.select_all(action='DESELECT')
        old = ob.location.copy()
        ob.hide_set(False)
        ob.location = (0, 0, 0)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        path = os.path.join(OUT, f"{ob.name}.fbx")
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={'MESH'},
            global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE',
            mesh_smooth_type='FACE', use_mesh_modifiers=True,
            add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
        ob.location = old
        files.append(path)
    bpy.ops.object.select_all(action='DESELECT')
    return files


if __name__ == "__main__":
    print(export_all())
