"""UE5 (Python): level L_Dawid + import FBX modułów 01-06 do /Game/Models + test składania.

Uruchomienie (edytor zamknięty):
  UnrealEditor.exe ModularKit/ModularKit.uproject -ExecutePythonScript="<repo>/tools/ue_import_dawid.py"
Wymaga wtyczki PythonScriptPlugin (jest w ModularKit.uproject).
"""
import os
import unreal

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FBX_DIR = os.path.join(REPO, "FBX")
MODULES = ["SM_Wall_Solid", "SM_Wall_Half", "SM_Wall_Window",
           "SM_Wall_Door", "SM_Wall_Shopfront", "SM_Corner_Pillar"]
LEVEL = "/Game/Maps/L_Dawid"
TEMPLATE = "/Engine/Maps/Templates/Template_Default"   # Basic: niebo + światło

# Test składania = kolekcja Preview z Blockout_Dawid.blend (metry, Blender).
# (moduł, x, y, z, obrót Z w stopniach)
PREVIEW = [
    ("SM_Wall_Door", 0.0, 6.0, 0.0, 0), ("SM_Wall_Shopfront", 2.0, 6.0, 0.0, 0),
    ("SM_Wall_Solid", 4.0, 6.0, 0.0, 0), ("SM_Wall_Half", 6.0, 6.0, 0.0, 0),
    ("SM_Wall_Window", 0.0, 6.0, 3.0, 0), ("SM_Wall_Window", 2.0, 6.0, 3.0, 0),
    ("SM_Wall_Half", 4.0, 6.0, 3.0, 0), ("SM_Wall_Solid", 5.0, 6.0, 3.0, 0),
    ("SM_Wall_Solid", -0.5, 8.5, 0.0, -90), ("SM_Wall_Window", -0.5, 8.5, 3.0, -90),
    ("SM_Corner_Pillar", -0.5, 6.0, 0.0, 0), ("SM_Corner_Pillar", 7.0, 6.0, 0.0, 0),
    ("SM_Corner_Pillar", -0.5, 6.0, 3.0, 0), ("SM_Corner_Pillar", 7.0, 6.0, 3.0, 0),
]


def log(msg):
    unreal.log_warning("[ue_import_dawid] " + msg)


def import_fbx():
    tasks = []
    for name in MODULES:
        t = unreal.AssetImportTask()
        t.filename = os.path.join(FBX_DIR, name + ".fbx")
        t.destination_path = "/Game/Models"
        t.destination_name = name
        t.automated = True
        t.replace_existing = True
        t.save = True
        tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for t in tasks:
        log("import %s -> %s" % (os.path.basename(t.filename), list(t.imported_object_paths)))


def find_mesh(name):
    path = "/Game/Models/%s.%s" % (name, name)
    mesh = unreal.EditorAssetLibrary.load_asset(path)
    if not isinstance(mesh, unreal.StaticMesh):
        # Interchange może utworzyć podfolder – szukamy po nazwie.
        reg = unreal.AssetRegistryHelpers.get_asset_registry()
        for a in reg.get_assets_by_path("/Game/Models", recursive=True):
            if str(a.asset_name) == name and str(a.asset_class_path.asset_name) == "StaticMesh":
                return a.get_asset()
    return mesh


def build_level():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
        les.load_level(LEVEL)
    else:
        les.new_level_from_template(LEVEL, TEMPLATE)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("PV_"):
            eas.destroy_actor(a)
    oy = 6.0  # przesunięcie, żeby fragment stał przy środku sceny
    for i, (name, x, y, z, rz) in enumerate(PREVIEW):
        mesh = find_mesh(name)
        if not mesh:
            log("BRAK " + name)
            continue
        # Blender (m, prawoskrętny) -> UE (cm): X=x, Y=-y, Z=z, yaw=-rz
        loc = unreal.Vector(x * 100, -(y - oy) * 100, z * 100)
        actor = eas.spawn_actor_from_object(mesh, loc, unreal.Rotator(0, 0, -rz))
        actor.set_actor_label("PV_%s_%02d" % (name[3:], i))
        actor.set_folder_path("Test_Skladania")
    les.save_current_level()
    log("level zapisany: " + LEVEL)


import_fbx()
build_level()
unreal.EditorAssetLibrary.save_directory("/Game/Models")
log("GOTOWE")
unreal.SystemLibrary.quit_editor()
