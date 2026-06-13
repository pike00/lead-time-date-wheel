"""
Blender headless render — lead-time-date-wheel.
16 labeled inspection views: full assembly, rotor-only, base-only, detail close-ups, exploded.

Run: /home/will/opt/blender-4.4.3-linux-x64/blender --background --python src/blender-render.py
"""
import bpy
import os
import math
from mathutils import Vector

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORT_DIR = os.path.join(BASE_DIR, "export")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
HDRI_PATH  = os.path.expanduser("~/opt/blender-assets/studio_small_09_2k.exr")

# Geometry from leadwheel.scad:
#   Base OD = 150 mm, height = 9 mm
#   Rotor OD ≈ 120 mm, thickness = 5 mm, knob 3 mm proud of rotor top
#   Assembly total height ≈ 13.5 mm (base 9 + rotor proud 1.5 + knob 3)
D = 150.0   # base outer diameter (mm)
H = 13.5    # assembly total height (mm)
R = 120.0   # rotor outer diameter (mm) — for rotor-only framing

# ── clean scene ──────────────────────────────────────────────────────────────
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# ── render settings ──────────────────────────────────────────────────────────
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.caustics_refractive = False
scene.cycles.caustics_reflective = False
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

# ── materials: photorealistic PLA ─────────────────────────────────────────────
def plastic_pla(name, r, g, b, roughness=0.42, sss=0.008):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value  = roughness
    bsdf.inputs["Subsurface Weight"].default_value = sss
    bsdf.inputs["Subsurface Radius"].default_value = (r * 0.6, g * 0.6, b * 0.6)
    bsdf.inputs["Subsurface Scale"].default_value  = 2.5

    rgh_noise = nodes.new("ShaderNodeTexNoise")
    rgh_noise.inputs["Scale"].default_value     = 12.0
    rgh_noise.inputs["Detail"].default_value    = 6.0
    rgh_noise.inputs["Roughness"].default_value = 0.7
    rgh_map = nodes.new("ShaderNodeMapRange")
    rgh_map.inputs["To Min"].default_value = roughness - 0.08
    rgh_map.inputs["To Max"].default_value = roughness + 0.08
    links.new(rgh_noise.outputs["Fac"], rgh_map.inputs["Value"])
    links.new(rgh_map.outputs["Result"], bsdf.inputs["Roughness"])

    bump_noise = nodes.new("ShaderNodeTexNoise")
    bump_noise.inputs["Scale"].default_value      = 90.0
    bump_noise.inputs["Detail"].default_value     = 2.0
    bump_noise.inputs["Roughness"].default_value  = 0.6
    bump_noise.inputs["Distortion"].default_value = 0.2
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.4
    links.new(bump_noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

m_body  = plastic_pla("body",  0.90, 0.88, 0.86)
m_marks = plastic_pla("marks", 0.28, 0.14, 0.06, roughness=0.55)

m_ground = bpy.data.materials.new("Ground")
m_ground.use_nodes = True
m_ground.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.22, 0.23, 1.0)
m_ground.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value  = 0.95

# ── import STLs, track by group ──────────────────────────────────────────────
base_objs  = []
rotor_objs = []

for fname, mat, group_list in [
    ("base-body.stl",   m_body,  base_objs),
    ("base-marks.stl",  m_marks, base_objs),
    ("rotor-body.stl",  m_body,  rotor_objs),
    ("rotor-marks.stl", m_marks, rotor_objs),
]:
    before = set(bpy.data.objects.keys())
    bpy.ops.wm.stl_import(filepath=os.path.join(EXPORT_DIR, fname))
    obj = bpy.data.objects[(set(bpy.data.objects.keys()) - before).pop()]
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    group_list.append(obj)

# ── ground plane ─────────────────────────────────────────────────────────────
bpy.ops.mesh.primitive_plane_add(size=1500, location=(0, 0, -0.5))
ground = bpy.context.object
ground.name = "Ground"
ground.data.materials.append(m_ground)

# ── world: HDRI environment ───────────────────────────────────────────────────
scene.world.use_nodes = True
nt = scene.world.node_tree
nt.nodes.clear()
coord   = nt.nodes.new("ShaderNodeTexCoord")
mapping = nt.nodes.new("ShaderNodeMapping")
mapping.inputs["Rotation"].default_value = (0, 0, math.radians(45))
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(HDRI_PATH)
bg  = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 1.2
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
nt.links.new(mapping.outputs["Vector"],  env.inputs["Vector"])
nt.links.new(env.outputs["Color"],       bg.inputs["Color"])
nt.links.new(bg.outputs["Background"],   out.inputs["Surface"])

# ── area lights (key/fill/rim) ────────────────────────────────────────────────
def area_light(loc, energy, size, target=(0, 0, 8)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    lt = bpy.context.object
    lt.data.energy = energy
    lt.data.size   = size
    lt.rotation_euler = (Vector(target) - lt.location).to_track_quat("-Z", "Y").to_euler()
    return lt

area_light(( 100, -200, 220), energy=50000, size=200)   # key
area_light((-220,   60, 130), energy=20000, size=280)   # fill
area_light((   0,  220, 100), energy=18000, size=140)   # rim

# ── compositor: chromatic aberration + vignette ───────────────────────────────
scene.use_nodes = True
ct = scene.node_tree
ct.nodes.clear()
rl   = ct.nodes.new("CompositorNodeRLayers")
comp = ct.nodes.new("CompositorNodeComposite")
lens = ct.nodes.new("CompositorNodeLensdist")
lens.inputs["Distortion"].default_value = 0.0
lens.inputs["Dispersion"].default_value = 0.012
ell  = ct.nodes.new("CompositorNodeEllipseMask")
ell.mask_width  = 0.82
ell.mask_height = 0.82
blr  = ct.nodes.new("CompositorNodeBlur")
blr.filter_type = "GAUSS"
blr.size_x = blr.size_y = 140
inv  = ct.nodes.new("CompositorNodeInvert")
scl  = ct.nodes.new("CompositorNodeMath")
scl.operation = "MULTIPLY"
scl.inputs[1].default_value = 0.40
mix  = ct.nodes.new("CompositorNodeMixRGB")
mix.blend_type = "MIX"
mix.inputs[2].default_value = (0.0, 0.0, 0.0, 1.0)
ct.links.new(rl.outputs["Image"],   lens.inputs["Image"])
ct.links.new(lens.outputs["Image"], mix.inputs[1])
ct.links.new(ell.outputs["Mask"],   blr.inputs["Image"])
ct.links.new(blr.outputs["Image"],  inv.inputs["Color"])
ct.links.new(inv.outputs["Color"],  scl.inputs[0])
ct.links.new(scl.outputs["Value"],  mix.inputs["Fac"])
ct.links.new(mix.outputs["Image"],  comp.inputs["Image"])

# ── helpers ───────────────────────────────────────────────────────────────────
def set_camera(location, target=(0, 0, 5), lens_mm=70, dof_fstop=None):
    if not scene.camera:
        cam_data = bpy.data.cameras.new("Cam")
        cam_obj  = bpy.data.objects.new("Camera", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj
    cam_obj = scene.camera
    cam_obj.data.lens = lens_mm
    cam_obj.location  = Vector(location)
    cam_obj.rotation_euler = (Vector(target) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    if dof_fstop:
        cam_obj.data.dof.use_dof = True
        cam_obj.data.dof.focus_distance = (cam_obj.location - Vector(target)).length
        cam_obj.data.dof.aperture_fstop = dof_fstop
    else:
        cam_obj.data.dof.use_dof = False

def hide_objs(objs):
    for o in objs:
        o.hide_render = True

def show_objs(objs):
    for o in objs:
        o.hide_render = False

def do_render(name):
    path = os.path.join(IMAGES_DIR, f"blender-{name}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] {name} -> {path}")

# ─────────────────────────────────────────────────────────────────────────────
# ASSEMBLY VIEWS (all four STL parts visible)
# ─────────────────────────────────────────────────────────────────────────────

show_objs(base_objs + rotor_objs)
ground.hide_render = False

# 1. Hero: 3/4 from above-front-right, shallow DOF pulls attention to center
set_camera(
    (0.7*D, -3.2*D, 2.7*D),
    target=(0, 0, H/2), lens_mm=70, dof_fstop=5.6
)
do_render("assembly-hero")

# 2. Top-down: full week-scale and calendar ring visible simultaneously
set_camera((0, 0, 4*D), target=(0, 0, 0), lens_mm=50)
do_render("assembly-top")

# 3. Front elevation: reads the full 9 mm stack height + knob profile
set_camera((0, -4*D, H/2), target=(0, 0, H/2), lens_mm=70)
do_render("assembly-front")

# 4. Side elevation: 90° rotated from front — confirms axial symmetry
set_camera((4*D, 0, H/2), target=(0, 0, H/2), lens_mm=70)
do_render("assembly-side")

# 5. Low isometric: ~25° elevation — shows both the disc face and the side wall
set_camera((1.2*D, -2.5*D, 0.7*D), target=(0, 0, H/2), lens_mm=70)
do_render("assembly-iso-low")

# 6. Rim detail: camera just outside the rotor edge, looking inward across the marks
#    The rotor rim sits at ~60 mm from center; base week scale at 62–75 mm.
set_camera((0, -88, 18), target=(0, -52, 5), lens_mm=150)
do_render("assembly-rim-detail")

# ─────────────────────────────────────────────────────────────────────────────
# ROTOR-ONLY VIEWS
# ─────────────────────────────────────────────────────────────────────────────

hide_objs(base_objs)

# 7. Rotor hero: same composition as assembly hero, scaled to rotor diameter
set_camera(
    (0.7*R, -3.2*R, 2.7*R),
    target=(0, 0, H/2), lens_mm=70, dof_fstop=5.6
)
do_render("rotor-hero")

# 8. Rotor top: calendar ring fills the frame; hub + knob dead center
set_camera((0, 0, 4*R), target=(0, 0, 0), lens_mm=50)
do_render("rotor-top")

# 9. Rotor side profile: reads disc thickness (5 mm) + knob height (3 mm)
set_camera((0, -4*R, H/2), target=(0, 0, H/2), lens_mm=70)
do_render("rotor-side")

# 10. Rotor underside: camera below the part looking up; hide ground so it
#     doesn't occlude the shot (ground plane is at z = -0.5 mm).
ground.hide_render = True
set_camera((0, 0, -4*R), target=(0, 0, H/2), lens_mm=50)
do_render("rotor-bottom")
ground.hide_render = False

# 11. Calendar marks detail: tight macro on one arc of the calendar numbers
#     Calendar marks live near the outer edge of the rotor (r ≈ 55 mm).
set_camera((0, -75, 22), target=(0, -45, 6), lens_mm=200)
do_render("rotor-marks-detail")

# ─────────────────────────────────────────────────────────────────────────────
# BASE-ONLY VIEWS
# ─────────────────────────────────────────────────────────────────────────────

show_objs(base_objs)
hide_objs(rotor_objs)

# 12. Base hero: same composition — full base OD in frame
set_camera(
    (0.7*D, -3.2*D, 2.7*D),
    target=(0, 0, H/2), lens_mm=70, dof_fstop=5.6
)
do_render("base-hero")

# 13. Base top: rotor pocket + week-scale lettering on the rim without the rotor
#     blocking it; shows the full open pocket
set_camera((0, 0, 4*D), target=(0, 0, 0), lens_mm=50)
do_render("base-top")

# 14. Base side profile: wall thickness + pocket depth readable from the cross-section
set_camera((0, -4*D, H/2), target=(0, 0, H/2), lens_mm=70)
do_render("base-side")

# 15. Base underside: flat back face + any embossed text
ground.hide_render = True
set_camera((0, 0, -4*D), target=(0, 0, H/2), lens_mm=50)
do_render("base-bottom")
ground.hide_render = False

# ─────────────────────────────────────────────────────────────────────────────
# SPECIAL: EXPLODED VIEW
# ─────────────────────────────────────────────────────────────────────────────

show_objs(rotor_objs)
ground.hide_render = False

# 16. Exploded: rotor floated 45 mm above base, same hero angle but
#     raised camera to keep both parts in frame.
EXPLODE_Z = 45.0
for obj in rotor_objs:
    obj.location.z += EXPLODE_Z

set_camera(
    (0.7*D, -3.2*D, 2.7*D + EXPLODE_Z * 0.7),
    target=(0, 0, H/2 + EXPLODE_Z * 0.4),
    lens_mm=70, dof_fstop=8.0
)
do_render("assembly-exploded")

# Restore rotor position (not strictly needed at end of script but keeps state clean)
for obj in rotor_objs:
    obj.location.z -= EXPLODE_Z

print("\nAll 16 renders complete.")
