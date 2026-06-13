"""
Blender headless render — lead-time-date-wheel.
Run: /home/will/opt/blender-4.4.3-linux-x64/blender --background --python src/blender-render.py
"""
import bpy
import os
import math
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

# ── materials ─────────────────────────────────────────────────────────────────
def plastic(name, r, g, b, roughness=0.38):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

m_base   = plastic("base",   0.90, 0.88, 0.86)          # warm off-white PLA
m_marks  = plastic("marks",  0.28, 0.14, 0.06)          # chocolate brown
m_ground = plastic("ground", 0.96, 0.96, 0.94, 0.92)   # studio surface

# ── import STLs + assign materials ──────────────────────────────────────────
parts = [
    ("base-body.stl",   m_base),
    ("base-marks.stl",  m_marks),
    ("rotor-body.stl",  m_base),
    ("rotor-marks.stl", m_marks),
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

# ── studio ground plane ──────────────────────────────────────────────────────
# Sits just below the object (z=-0.5) and catches real shadows.
bpy.ops.mesh.primitive_plane_add(size=1500, location=(0, 0, -0.5))
ground = bpy.context.object
ground.name = "Ground"
ground.data.materials.append(m_ground)

# ── world: Nishita physically-based sky for ambient wrap ────────────────────
# Low strength so it fills shadows without washing out the key light.
scene.world.use_nodes = True
nt = scene.world.node_tree
nt.nodes.clear()
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type       = "NISHITA"
sky.sun_elevation  = math.radians(42)
sky.sun_rotation   = math.radians(200)   # sun slightly left-rear of camera
bg  = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.25
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

# ── area lights ───────────────────────────────────────────────────────────────
def area_light(loc, energy, size, target=(0, 0, 8)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    lt = bpy.context.object
    lt.data.energy = energy
    lt.data.size   = size
    direction = Vector(target) - lt.location
    lt.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lt

area_light(( 100, -200, 220), energy=40000, size=200)   # key
area_light((-220,   60, 130), energy=12000, size=280)   # fill
area_light((   0,  220, 100), energy=15000, size=140)   # rim

# ── camera helper ─────────────────────────────────────────────────────────────
def set_camera(location, target=(0, 0, 5), lens=70, dof_fstop=None):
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
    if dof_fstop:
        cam_obj.data.dof.use_dof = True
        cam_obj.data.dof.focus_distance = (cam_obj.location - Vector(target)).length
        cam_obj.data.dof.aperture_fstop = dof_fstop

# ── hero shot: elevated 3/4 with subtle DOF ──────────────────────────────────
set_camera((100, -480, 400), target=(0, 0, 5), lens=70, dof_fstop=11.0)
scene.render.filepath = os.path.join(BASE_DIR, "images", "blender-hero.png")
bpy.ops.render.render(write_still=True)
print("Rendered:", scene.render.filepath)

# ── top-down: face-on, no DOF ────────────────────────────────────────────────
set_camera((0, 0, 600), target=(0, 0, 0), lens=50)
scene.render.filepath = os.path.join(BASE_DIR, "images", "blender-top.png")
bpy.ops.render.render(write_still=True)
print("Rendered:", scene.render.filepath)
