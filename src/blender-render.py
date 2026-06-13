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
HDRI_PATH  = os.path.expanduser("~/opt/blender-assets/studio_small_09_2k.exr")

# ── clean scene ──────────────────────────────────────────────────────────────
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# ── render settings ──────────────────────────────────────────────────────────
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 256
scene.cycles.use_denoising = True
scene.cycles.caustics_refractive = True   # PLA has slight translucency caustics
scene.cycles.caustics_reflective = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

# ── materials: PLA plastic with layer-line bump ───────────────────────────────
def plastic_pla(name, r, g, b, roughness=0.42, sss=0.008):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value  = roughness

    # PLA is slightly translucent — SSS adds waxy depth missing from pure-diffuse
    bsdf.inputs["Subsurface Weight"].default_value = sss
    bsdf.inputs["Subsurface Radius"].default_value = (r * 0.6, g * 0.6, b * 0.6)
    bsdf.inputs["Subsurface Scale"].default_value  = 2.5   # ~2.5mm penetration for 3mm PLA walls

    # Noise texture → Roughness variation (fingerprints / micro-scratches)
    rgh_noise = nodes.new("ShaderNodeTexNoise")
    rgh_noise.inputs["Scale"].default_value     = 12.0   # larger scale = surface smudges
    rgh_noise.inputs["Detail"].default_value    = 6.0
    rgh_noise.inputs["Roughness"].default_value = 0.7
    rgh_map = nodes.new("ShaderNodeMapRange")
    rgh_map.inputs["From Min"].default_value = 0.0
    rgh_map.inputs["From Max"].default_value = 1.0
    rgh_map.inputs["To Min"].default_value   = roughness - 0.08
    rgh_map.inputs["To Max"].default_value   = roughness + 0.08
    links.new(rgh_noise.outputs["Fac"], rgh_map.inputs["Value"])
    links.new(rgh_map.outputs["Result"], bsdf.inputs["Roughness"])

    # Noise texture → bump to fake PLA layer lines
    bump_noise = nodes.new("ShaderNodeTexNoise")
    bump_noise.inputs["Scale"].default_value      = 90.0   # layer-line frequency
    bump_noise.inputs["Detail"].default_value     = 2.0
    bump_noise.inputs["Roughness"].default_value  = 0.6
    bump_noise.inputs["Distortion"].default_value = 0.2

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value  = 0.12
    bump.inputs["Distance"].default_value  = 0.4

    links.new(bump_noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat

m_base   = plastic_pla("base",   0.90, 0.88, 0.86)          # warm off-white PLA
m_marks  = plastic_pla("marks",  0.28, 0.14, 0.06, 0.55)    # chocolate brown, more matte
m_ground = bpy.data.materials.new("Ground")
m_ground.use_nodes = True
m_ground.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.22, 0.23, 1.0)
m_ground.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value  = 0.95

# ── import STLs ──────────────────────────────────────────────────────────────
parts = [
    ("base-body.stl",   m_base),
    ("base-marks.stl",  m_marks),
    ("rotor-body.stl",  m_base),
    ("rotor-marks.stl", m_marks),
]
for fname, mat in parts:
    before = set(bpy.data.objects.keys())
    bpy.ops.wm.stl_import(filepath=os.path.join(EXPORT_DIR, fname))
    obj = bpy.data.objects[(set(bpy.data.objects.keys()) - before).pop()]
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    obj.cycles.is_caustics_caster = True

# ── ground plane ─────────────────────────────────────────────────────────────
bpy.ops.mesh.primitive_plane_add(size=1500, location=(0, 0, -0.5))
ground = bpy.context.object
ground.name = "Ground"
ground.data.materials.append(m_ground)
ground.cycles.is_caustics_receiver = True

# ── world: HDRI environment for real reflections + ambient ───────────────────
scene.world.use_nodes = True
nt = scene.world.node_tree
nt.nodes.clear()

coord   = nt.nodes.new("ShaderNodeTexCoord")
mapping = nt.nodes.new("ShaderNodeMapping")
mapping.inputs["Rotation"].default_value = (0, 0, math.radians(45))  # rotate HDRI

env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(HDRI_PATH)

bg  = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 1.2   # HDRI pulls real ambient + reflections
out = nt.nodes.new("ShaderNodeOutputWorld")

nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
nt.links.new(mapping.outputs["Vector"],  env.inputs["Vector"])
nt.links.new(env.outputs["Color"],       bg.inputs["Color"])
nt.links.new(bg.outputs["Background"],   out.inputs["Surface"])

# ── area lights (reduce vs. pure-flat setup; HDRI fills shadows now) ─────────
def area_light(loc, energy, size, target=(0, 0, 8)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    lt = bpy.context.object
    lt.data.energy = energy
    lt.data.size   = size
    direction = Vector(target) - lt.location
    lt.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lt

area_light(( 100, -200, 220), energy=50000, size=200)   # key
area_light((-220,   60, 130), energy=20000, size=280)   # fill
area_light((   0,  220, 100), energy=18000, size=140)   # rim

# ── camera helper ─────────────────────────────────────────────────────────────
def set_camera(location, target=(0, 0, 5), lens=70, dof_fstop=None):
    if not scene.camera:
        cam_obj = bpy.data.objects.new("Camera", bpy.data.cameras.new("Cam"))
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

# ── compositor: chromatic aberration + vignette ───────────────────────────────
scene.use_nodes = True
ct = scene.node_tree
ct.nodes.clear()

rl   = ct.nodes.new("CompositorNodeRLayers")
comp = ct.nodes.new("CompositorNodeComposite")

# Chromatic aberration: subtle R/B channel split
lens = ct.nodes.new("CompositorNodeLensdist")
lens.inputs["Distortion"].default_value = 0.0
lens.inputs["Dispersion"].default_value = 0.012

# Vignette: ellipse mask → gaussian blur → invert (edges bright) → scale strength → mix to black
ell = ct.nodes.new("CompositorNodeEllipseMask")
ell.mask_width  = 0.82
ell.mask_height = 0.82
blr = ct.nodes.new("CompositorNodeBlur")
blr.filter_type = "GAUSS"
blr.size_x = 140
blr.size_y = 140
inv = ct.nodes.new("CompositorNodeInvert")   # invert: center=0 (no dark), edge=1 (full dark)
scl = ct.nodes.new("CompositorNodeMath")
scl.operation = "MULTIPLY"
scl.inputs[1].default_value = 0.40           # vignette strength
mix = ct.nodes.new("CompositorNodeMixRGB")
mix.blend_type = "MIX"
mix.inputs[2].default_value = (0.0, 0.0, 0.0, 1.0)  # darken toward black

ct.links.new(rl.outputs["Image"],    lens.inputs["Image"])
ct.links.new(lens.outputs["Image"],  mix.inputs[1])
ct.links.new(ell.outputs["Mask"],    blr.inputs["Image"])
ct.links.new(blr.outputs["Image"],   inv.inputs["Color"])
ct.links.new(inv.outputs["Color"],   scl.inputs[0])
ct.links.new(scl.outputs["Value"],   mix.inputs["Fac"])
ct.links.new(mix.outputs["Image"],   comp.inputs["Image"])

# ── hero shot ─────────────────────────────────────────────────────────────────
set_camera((100, -480, 400), target=(0, 0, 5), lens=70, dof_fstop=5.6)
scene.render.filepath = os.path.join(BASE_DIR, "images", "blender-hero.png")
bpy.ops.render.render(write_still=True)
print("Rendered:", scene.render.filepath)

# ── top-down view ─────────────────────────────────────────────────────────────
set_camera((0, 0, 600), target=(0, 0, 0), lens=50)
scene.render.filepath = os.path.join(BASE_DIR, "images", "blender-top.png")
bpy.ops.render.render(write_still=True)
print("Rendered:", scene.render.filepath)
