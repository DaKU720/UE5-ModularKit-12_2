"""Screenshoty blockoutu (Viewport Render, Solid + kolory materiałów, siatka 0.5 m).

Dla każdego modułu z kolekcji Modules: widok 3/4 (persp) i front (ortho),
plus ujęcie składaka z kolekcji Preview. 1440x840 = proporcje ramki
"Screenshot blockoutu" (720x420) w Modules_plan.drawio.
Wyniki: Modules plan/blockout/*.png
"""
import os
import bpy
from math import atan, radians
from mathutils import Vector

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in globals() \
    else os.path.dirname(bpy.path.abspath("//").rstrip("/\\"))
OUT = os.path.join(REPO, "Modules plan", "blockout")
RES = (1440, 840)
LENS = 50.0

ORDER = ["SM_Wall_Solid", "SM_Wall_Half", "SM_Wall_Window",
         "SM_Wall_Door", "SM_Wall_Shopfront", "SM_Corner_Pillar"]


def world_corners(objs):
    pts = []
    for o in objs:
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts


def fit_camera(cam, objs, direction, ortho=False, margin=1.18):
    pts = world_corners(objs)
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    center = (lo + hi) / 2
    fwd = Vector(direction).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd).normalized()
    aspect = RES[0] / RES[1]
    cam.rotation_euler = (-fwd).to_track_quat('Z', 'Y').to_euler()
    if ortho:
        w = max(abs((p - center).dot(right)) for p in pts) * 2
        h = max(abs((p - center).dot(up)) for p in pts) * 2
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = max(w, h * aspect) * margin
        cam.location = center - fwd * 30
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = LENS
        tan_h = 18.0 / LENS / margin
        tan_v = tan_h / aspect
        d = 0.0
        for p in pts:
            r = p - center
            along = r.dot(fwd)
            d = max(d, abs(r.dot(right)) / tan_h - along, abs(r.dot(up)) / tan_v - along)
        cam.location = center - fwd * d
    cam.data.clip_end = 500


def view3d():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == 'VIEW_3D':
                region = next(r for r in area.regions if r.type == 'WINDOW')
                return win, area, region
    raise RuntimeError("brak VIEW_3D")


def shoot(cam, path):
    win, area, region = view3d()
    sp = area.spaces.active
    sc = bpy.context.scene
    sc.camera = cam
    with bpy.context.temp_override(window=win, area=area, region=region):
        sp.region_3d.view_perspective = 'CAMERA'
        bpy.ops.render.opengl(write_still=False, view_context=True)
    bpy.data.images["Render Result"].save_render(path)
    return path


def render_all():
    os.makedirs(OUT, exist_ok=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    win, area, region = view3d()
    sp = area.spaces.active
    keep = dict(persp=sp.region_3d.view_perspective, cam=sc.camera)
    ov, sh = sp.overlay, sp.shading
    ov.show_overlays = True
    ov.show_floor = True
    ov.show_axis_x = ov.show_axis_y = True
    ov.grid_scale = 0.5
    ov.show_cursor = False
    ov.show_text = False
    ov.show_extras = False
    ov.show_object_origins = True        # pivot widoczny jako kropka
    ov.show_relationship_lines = False
    sh.type = 'SOLID'
    sh.color_type = 'MATERIAL'
    sh.light = 'STUDIO'
    sh.show_cavity = True
    sh.cavity_type = 'WORLD'
    sh.show_shadows = False
    sh.show_xray = False

    cam_data = bpy.data.cameras.get("CAM_Blockout") or bpy.data.cameras.new("CAM_Blockout")
    cam = bpy.data.objects.get("CAM_Blockout") or bpy.data.objects.new("CAM_Blockout", cam_data)
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)

    mods = [bpy.data.objects[n] for n in ORDER]
    preview = list(bpy.data.collections["Preview"].objects)
    all_objs = mods + preview
    files = []

    def solo(objs):
        for o in all_objs:
            o.hide_set(o not in objs)
            o.select_set(False)

    for i, ob in enumerate(mods, 1):
        solo([ob])
        tag = f"{i:02d}_{ob.name[3:]}"
        fit_camera(cam, [ob], (0.75, 1.0, -0.55))
        files.append(shoot(cam, os.path.join(OUT, f"{tag}.png")))
        fit_camera(cam, [ob], (0.0, 1.0, 0.0), ortho=True)
        files.append(shoot(cam, os.path.join(OUT, f"{tag}_front.png")))

    solo(preview)
    fit_camera(cam, preview, (0.6, 1.0, -0.45), margin=1.1)
    files.append(shoot(cam, os.path.join(OUT, "00_Preview_assembly.png")))
    solo(mods)
    fit_camera(cam, mods, (0.35, 1.0, -0.4), margin=1.08)
    files.append(shoot(cam, os.path.join(OUT, "00_Modules_row.png")))

    for o in all_objs:
        o.hide_set(False)
    sc.camera = keep["cam"]
    sp.region_3d.view_perspective = 'PERSP' if keep["persp"] == 'CAMERA' else keep["persp"]
    ov.show_cursor = ov.show_text = ov.show_extras = True
    return files


if __name__ == "__main__":
    print(render_all())
