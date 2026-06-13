"""
Blender headless render script — lead-time-date-wheel.
Run: /home/will/opt/blender-4.4.3-linux-x64/blender --background --python src/blender-render.py
"""
import bpy
import os
from mathutils import Vector

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORT_DIR = os.path.join(BASE_DIR, "export")

# ── clean scene ──────────────────────────────────────────────────────────────
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# ── render settings ──────────────────────────────────────────────────────────
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

# ── materials ────────────────────────────────────────────────────────────────
def plastic(name, r, g, b, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

m_base  = plastic("base",  0.003, 0.190, 0.165)  # dark teal
m_rotor = plastic("rotor", 0.003, 0.400, 0.360)  # medium teal
m_gold  = plastic("gold",  0.950, 0.760, 0.020)  # warm yellow

# ── import STLs + assign materials ──────────────────────────────────────────
parts = [
    ("base-body.stl",   m_base),
    ("base-marks.stl",  m_gold),
    ("rotor-body.stl",  m_rotor),
    ("rotor-marks.stl", m_gold),
]
for fname, mat in parts:
    before = set(bpy.data.objects.keys())
    bpy.ops.wm.stl_import(filepath=os.path.join(EXPORT_DIR, fname))
    new_keys = set(bpy.data.objects.keys()) - before
    obj = bpy.data.objects[new_keys.pop()]
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True

# ── world / background ───────────────────────────────────────────────────────
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value    = (0.92, 0.92, 0.90, 1.0)  # warm off-white
bg.inputs["Strength"].default_value = 0.7

# ── lights ───────────────────────────────────────────────────────────────────
def area_light(loc, energy, size, target=(0, 0, 8)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    lt = bpy.context.object
    lt.data.energy = energy
    lt.data.size   = size
    direction = Vector(target) - lt.location
    lt.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lt

area_light(( 100, -200, 220), energy=50000, size=180)   # key
area_light((-200,   50, 130), energy=16000, size=260)   # fill
area_light((   0,  210, 100), energy=18000, size=130)   # rim

# ── camera helper ─────────────────────────────────────────────────────────────
def set_camera(location, target=(0, 0, 5), lens=90):
    if not scene.camera:
        cam_data = bpy.data.cameras.new("Cam")
        cam_obj  = bpy.data.objects.new("Camera", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj
    cam_obj = scene.camera
    cam_obj.data.lens = lens
    cam_obj.location  = Vector(location)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

# ── hero shot — elevated 3/4 view showing the face ───────────────────────────
# Camera ~40° elevation, slight right offset; 90mm lens reduces distortion.
set_camera((80, -320, 270), target=(0, 0, 5), lens=90)
scene.render.filepath = os.path.join(BASE_DIR, "images", "blender-hero.png")
bpy.ops.render.render(write_still=True)
print("Rendered:", scene.render.filepath)

# ── top-down — face-on view ───────────────────────────────────────────────────
set_camera((0, 0, 380), target=(0, 0, 0), lens=90)
scene.render.filepath = os.path.join(BASE_DIR, "images", "blender-top.png")
bpy.ops.render.render(write_still=True)
print("Rendered:", scene.render.filepath)
