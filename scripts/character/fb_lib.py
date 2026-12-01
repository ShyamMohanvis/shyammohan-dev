"""FaceBuilder helpers run inside the user's Blender session through fb_bridge.py (exec into the bridge namespace).

All reconstruction goes through KeenTools' own core API (the same calls the add-on's Auto Align button and pin tools make),
with one deliberate difference: the add-on always re-arms *varying* (per-view) focal estimation, but these photos share one
phone camera, so `use_shared_focal` arms the core's *static* estimation (one focal length for every view).
Pin and projection conventions (verified against the core, 0.38 px median): pixel units, origin bottom-left, x right, y up;
projection_mat is already in pixels, so px = (P @ M @ v)[:2] / (P @ M @ v)[3].
"""
import json
import numpy as np
import bpy
from bl_ext.user_default.keentools.addon_config import fb_settings
from bl_ext.user_default.keentools.utils.images import load_rgba
from bl_ext.user_default.keentools.utils.coords import update_head_mesh_non_neutral
from bl_ext.user_default.keentools.utils.detect_faces import get_detected_faces, set_detected_faces, sort_detected_faces

HEADNUM = 0
OUT_DIR = r"D:\shyammohan-dev\assets\character\facebuilder\output"


def _ctx(reload=False):
    """Settings, loader, head and the live core builder. load_model() rebuilds the builder from the stored serial (and re-arms
    the add-on's varying-focal mode), so it only runs on request: anything not yet serialised would be lost."""
    s = fb_settings()
    loader = s.loader()
    head = s.get_head(HEADNUM)
    if reload or loader.is_not_loaded():
        loader.load_model(HEADNUM)
    return s, loader, head, loader.get_builder()


def reload_from_serial():
    return _ctx(reload=True)[3].focal_length_estimation_mode()


def sync():
    """Push the core's state into the Blender scene (mesh, camera objects, focals) and the saved serial."""
    s, loader, head, fb = _ctx()
    update_head_mesh_non_neutral(fb, head)
    for cn in range(len(head.cameras)):
        loader.update_camera_pins_count(HEADNUM, cn)
    loader.update_all_camera_positions(HEADNUM)
    loader.update_all_camera_focals(HEADNUM)
    loader.save_fb_serial_and_image_pathes(HEADNUM)


def use_shared_focal(f_mm=25.0):
    """One focal length for all views, estimated from the pins; starts from the camera's own EXIF value (px = coef * mm)."""
    s, loader, head, fb = _ctx()
    coef = head.get_camera(0).get_focal_length_in_pixels_coef()
    fb.set_static_focal_length_estimation(coef * f_mm)
    return fb.focal_length_estimation_mode(), fb.static_focal_length() / coef


def fix_focal(f_mm):
    """Pin one shared focal length (mm, FaceBuilder's 35mm convention) on every view: the add-on's own 'fixed' per-view focal."""
    s, loader, head, fb = _ctx()
    fb.set_varying_focal_length_estimation()
    for cam in head.cameras:
        kid = cam.get_keyframe()
        fb.set_focal_length_at(kid, cam.get_focal_length_in_pixels_coef() * f_mm)
        fb.set_focal_length_fixed_at(kid, True)
        cam.auto_focal_estimation = False
    return focal_report()


def resolve(sweeps=3):
    """Re-solve every view with pins; the head shape is shared, so sweep a few times until the views agree."""
    s, loader, head, fb = _ctx()
    for _ in range(sweeps):
        for cam in head.cameras:
            kid = cam.get_keyframe()
            if fb.pins_count(kid) >= 4:
                fb.solve_for_current_pins(kid)
    sync()


def residuals():
    """Pin-to-model distance in pixels for every view: [median, rms, max, n]."""
    s, loader, head, fb = _ctx()
    out = []
    for cam in head.cameras:
        kid = cam.get_keyframe()
        n = fb.pins_count(kid)
        if n == 0:
            out.append(None)
            continue
        V = np.asarray(fb.applied_args_model_vertices_at(kid), dtype=np.float64)
        M = np.asarray(fb.model_mat(kid), dtype=np.float64)
        P = np.asarray(fb.projection_mat(kid), dtype=np.float64)
        clip = (P @ (M @ np.c_[V, np.ones(len(V))].T)).T
        px = clip[:, :2] / clip[:, 3:4]
        err = []
        for i in range(n):
            p = fb.pin(kid, i)
            sp = p.surface_point
            q = sum(px[g] * b for g, b in zip(sp.geo_point_idxs, sp.barycentric_coordinates))
            err.append(float(np.linalg.norm(np.asarray(p.img_pos) - q)))
        err = np.array(err)
        out.append([round(float(np.median(err)), 2), round(float(np.sqrt((err ** 2).mean())), 2), round(float(err.max()), 2), n])
    return out


def focal_report():
    s, loader, head, fb = _ctx()
    out = {"mode": fb.focal_length_estimation_mode()}
    for cn, cam in enumerate(head.cameras):
        kid = cam.get_keyframe()
        out["cam%d" % cn] = round(fb.focal_length_at(kid) / cam.get_focal_length_in_pixels_coef(), 3)
    return out


def autoalign(camnum, face_index=0):
    """The Auto Align step: detect the face, estimate its pose, drop the 26 preset pins and solve."""
    s, loader, head, fb = _ctx()
    cam = head.get_camera(camnum)
    kid = cam.get_keyframe()
    fb.set_use_emotions(False)
    img = load_rgba(cam)
    set_detected_faces(fb.detect_faces(img, fb.pixel_aspect_ratio(kid)))
    rects = sort_detected_faces()
    faces = get_detected_faces()
    info = {"cam": camnum, "faces": len(faces), "rects": [[round(float(v), 3) for v in r[:4]] for r in rects]}
    if not faces:
        return dict(info, ok=False)
    ok = bool(fb.detect_face_pose(kid, faces[face_index]))
    if ok:
        fb.remove_pins(kid)
        fb.add_preset_pins_and_solve(kid)
    sync()
    return dict(info, ok=ok, pins=fb.pins_count(kid), focal_mm=focal_report())


def move_pin(camnum, pin_index, x_px, y_from_top, solve=True):
    """Drag pin `pin_index` of a view to image position (x, y measured from the TOP, like an image viewer)."""
    s, loader, head, fb = _ctx()
    cam = head.get_camera(camnum)
    kid = cam.get_keyframe()
    h = cam.cam_image.size[1]
    fb.move_pin(kid, pin_index, (float(x_px), float(h - y_from_top)))
    if solve:
        fb.solve_for_current_pins(kid)
    sync()


def dump(path=None):
    """Write mesh, matrices and pins of every solved view to an .npz for overlay checks outside Blender."""
    s, loader, head, fb = _ctx()
    path = path or OUT_DIR + r"\state.npz"
    obj = head.headobj
    obj.data.calc_loop_triangles()
    tri = np.array([t.vertices[:] for t in obj.data.loop_triangles], dtype=np.int32)
    payload = {"tri": tri}
    meta = {"views": []}
    for cn, cam in enumerate(head.cameras):
        kid = cam.get_keyframe()
        w, h = cam.cam_image.size
        entry = {"cam": cn, "kid": kid, "image": bpy.path.abspath(cam.cam_image.filepath), "w": w, "h": h, "pins": fb.pins_count(kid)}
        if fb.pins_count(kid) >= 1:
            V = np.asarray(fb.applied_args_model_vertices_at(kid), dtype=np.float64)
            M = np.asarray(fb.model_mat(kid), dtype=np.float64)
            P = np.asarray(fb.projection_mat(kid), dtype=np.float64)
            hom = np.c_[V, np.ones(len(V))]
            cam_space = (M @ hom.T).T[:, :3]
            clip = (P @ (M @ hom.T)).T
            px = clip[:, :2] / clip[:, 3:4]
            pins, res = [], []
            for i in range(fb.pins_count(kid)):
                p = fb.pin(kid, i)
                sp = p.surface_point
                p3 = sum(px[g] * b for g, b in zip(sp.geo_point_idxs, sp.barycentric_coordinates))
                pins.append([float(p.img_pos[0]), float(p.img_pos[1])])
                res.append(float(np.linalg.norm(np.asarray(p.img_pos) - p3)))
            payload["px%d" % cn] = px
            payload["cam%d" % cn] = cam_space
            payload["pins%d" % cn] = np.array(pins)
            entry.update(focal_mm=float(fb.focal_length_at(kid) / cam.get_focal_length_in_pixels_coef()),
                         residual_median_px=float(np.median(res)), residual_max_px=float(np.max(res)))
        meta["views"].append(entry)
    np.savez_compressed(path, **payload)
    with open(path + ".json", "w", encoding="utf-8") as handle:
        json.dump(meta, handle, indent=1)
    return meta


def add_photos(names, directory=r"D:\shyammohan-dev\assets\character\facebuilder\photos" + "\\"):
    """Add reference photos as new views through the add-on's own loader (reads EXIF, centres the model)."""
    s, loader, head, fb = _ctx()
    win = bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == 'VIEW_3D')
    region = next(r for r in area.regions if r.type == 'WINDOW')
    with bpy.context.temp_override(window=win, area=area, region=region):
        res = bpy.ops.keentools_fb.open_multiple_filebrowser(
            'EXEC_DEFAULT', directory=directory, files=[{"name": n} for n in names], headnum=HEADNUM)
    return res, len(fb_settings().get_head(HEADNUM).cameras)


def save():
    sync()
    bpy.ops.wm.save_mainfile()
    return bpy.data.filepath
