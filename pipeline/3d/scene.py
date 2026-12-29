"""Blender (bpy) scene for the Modhera 3D test: a simple east-facing temple with Poly Haven
sandstone + dawn sky. Shot A = exterior dawn hook (sun rising behind the temple).
Shot B = cutaway: the sun slides to due east and its beam runs through the door to the
pedestal where the idol once stood. Usage: python3 scene.py A|B start end outdir"""
import bpy, math, sys, os
from mathutils import Vector

SHOT, F0, F1, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
PH = '/home/claude/r3d/ph'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- render ----------
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 10
sc.cycles.adaptive_threshold = 0.05
sc.render.use_persistent_data = True
sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = (270, 480) if os.environ.get('LOW') else (540, 960)
sc.render.fps = 30
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

# ---------- world: Poly Haven dawn HDRI ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(f'{PH}/sky.hdr')
mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
mp.inputs['Rotation'].default_value[2] = math.radians(200)
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 0.55
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
nt.links.new(env.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs['Background'], out.inputs['Surface'])

# ---------- materials (Poly Haven textures) ----------
def pbr(name, key, scale, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex(f, cs):
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{PH}/{key}_{f}.jpg'); t.image.colorspace_settings.name = cs
        t.projection = 'BOX'; t.projection_blend = 0.3; l.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    d = tex('diff', 'sRGB')
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
    mix.inputs[7].default_value = (*tint, 1); l.new(d.outputs['Color'], mix.inputs[6]); l.new(mix.outputs[2], b.inputs['Base Color'])
    r = tex('rough', 'Non-Color'); l.new(r.outputs['Color'], b.inputs['Roughness'])
    nm = tex('nor', 'Non-Color'); nmap = n.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = 1.2
    l.new(nm.outputs['Color'], nmap.inputs['Color']); l.new(nmap.outputs['Normal'], b.inputs['Normal'])
    return m
STONE = pbr('stone', 'wall', 0.45, (1.0, 0.86, 0.66))
FLOOR = pbr('floor', 'floor', 0.35, (1.0, 0.9, 0.75))
GROUND = pbr('ground', 'floor', 1.6, (0.95, 0.8, 0.6))

def box(name, loc, size, mat=STONE, bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bm = o.modifiers.new('b', 'BEVEL'); bm.width = bevel; bm.segments = 2
    o.data.materials.append(mat); return o

def cut(target, loc, size):
    c = box('cutter', loc, size, bevel=0); c.display_type = 'WIRE'; c.hide_render = True
    m = target.modifiers.new('cut', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'
    return c

# ---------- temple: east = +X ----------
ground = box('ground', (0, 0, -0.25), (300, 300, 0.5), GROUND, 0); ground.is_shadow_catcher = True
for i, (w_, h) in enumerate([(15, 0.45), (14, 0.45), (13, 0.45)]):          # stepped plinth
    box(f'plinth{i}', (0.5, 0, h * i + h / 2), (w_ + 2, w_ * 0.55, h))
Z = 1.35
# sanctum (garbhagriha): x -5..-1, door on its east wall
san = box('sanctum', (-3, 0, Z + 1.6), (4, 4, 3.2))
cut(san, (-3, 0, Z + 1.75), (3.4, 3.4, 3.2))                                  # hollow inside
cut(san, (-1, 0, Z + 1.1), (1.2, 1.1, 2.2))                                   # east door
# mandapa (hall): x -1..5, pillars, open east entrance
hall_floor_z = Z
pillars = []
for x in (0.2, 1.8, 3.4):
    for y in (-1.8, 1.8):
        pillars.append(box(f'pil{x}{y}', (x, y, Z + 1.3), (0.45, 0.45, 2.6)))
for y in (-2.4, 2.4):
    box(f'wall{y}', (2, y, Z + 0.6), (6.2, 0.3, 1.2))                         # low side walls
roof = box('roof', (2, 0, Z + 2.8), (6.6, 5.2, 0.4))
# shikhara: stacked tiers over the sanctum
shik = []
for i in range(9):
    s = 4.2 - i * 0.38
    shik.append(box(f'shik{i}', (-3, 0, Z + 3.4 + i * 0.42), (s, s, 0.42), bevel=0.08))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(-3, 0, Z + 3.4 + 9 * 0.42 + 0.2)); top = bpy.context.object; top.scale.z = 0.6; top.data.materials.append(STONE)
# pedestal where the idol once stood (empty today)
ped = box('pedestal', (-3.6, 0, Z + 0.45), (0.9, 0.9, 0.9))
glow = bpy.data.materials.new('glow'); glow.use_nodes = True
gb = glow.node_tree.nodes['Principled BSDF']; gb.inputs['Base Color'].default_value = (1, 0.85, 0.55, 1)
gb.inputs['Emission Color'].default_value = (1, 0.7, 0.3, 1); gb.inputs['Emission Strength'].default_value = 0.0
topcap = box('pedtop', (-3.6, 0, Z + 0.93), (0.95, 0.95, 0.06), glow, 0)

# ---------- sun: emissive disc + sun lamp, moving along the eastern horizon ----------
sunm = bpy.data.materials.new('sun'); sunm.use_nodes = True
sn = sunm.node_tree.nodes; sn.clear(); em = sn.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, 0.62, 0.25, 1)
em.inputs['Strength'].default_value = 40; o_ = sn.new('ShaderNodeOutputMaterial'); sunm.node_tree.links.new(em.outputs[0], o_.inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(14, 0, 1)); sun = bpy.context.object; sun.data.materials.append(sunm)
sun.visible_shadow = False
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10)); lamp = bpy.context.object; lamp.data.energy = 6.0
lamp.data.color = (1, 0.72, 0.45); lamp.data.angle = math.radians(1.2)

def sun_at(frame, az_deg, alt_deg):
    """az 0 = due east (+X), positive = towards north (+Y)."""
    az, alt = math.radians(az_deg), math.radians(alt_deg)
    d = Vector((math.cos(alt) * math.cos(az), math.cos(alt) * math.sin(az), math.sin(alt)))
    sun.location = d * 14; sun.keyframe_insert('location', frame=frame)
    lamp.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); lamp.keyframe_insert('rotation_euler', frame=frame)

# beam: a soft emissive slab from the door to the pedestal (only visible when aligned)
beamm = bpy.data.materials.new('beam'); beamm.use_nodes = True; bn = beamm.node_tree.nodes; bn.clear()
be = bn.new('ShaderNodeEmission'); be.inputs['Color'].default_value = (1, 0.78, 0.4, 1); be.inputs['Strength'].default_value = 1.2
bt = bn.new('ShaderNodeBsdfTransparent'); bm_ = bn.new('ShaderNodeMixShader'); bm_.inputs['Fac'].default_value = 0.0
bo = bn.new('ShaderNodeOutputMaterial'); L = beamm.node_tree.links
L.new(bt.outputs[0], bm_.inputs[1]); L.new(be.outputs[0], bm_.inputs[2]); L.new(bm_.outputs[0], bo.inputs[0])
beam = box('beam', (-2.3, 0, Z + 0.75), (2.6, 0.7, 0.9), beamm, 0); beam.visible_shadow = False
beam.visible_diffuse = False; beam.visible_glossy = False; beam.hide_render = True

def ray(name, a, b, r=0.09):
    a, b = Vector(a), Vector(b); mid = (a + b) / 2; L_ = (b - a).length
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L_, location=mid); o = bpy.context.object; o.name = name
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    mt = bpy.data.materials.new(name); mt.use_nodes = True; nn = mt.node_tree.nodes; nn.clear()
    em_ = nn.new('ShaderNodeEmission'); em_.inputs['Color'].default_value = (1, 0.75, 0.35, 1); em_.inputs['Strength'].default_value = 10
    tr = nn.new('ShaderNodeBsdfTransparent'); mx = nn.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0
    oo = nn.new('ShaderNodeOutputMaterial'); LL = mt.node_tree.links
    LL.new(tr.outputs[0], mx.inputs[1]); LL.new(em_.outputs[0], mx.inputs[2]); LL.new(mx.outputs[0], oo.inputs[0]); o.data.materials.append(mt)
    em_ = mx
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    return em_
def key_ray(mx, frame, s_):
    mx.inputs['Fac'].default_value = min(1.0, s_ / 10.0); mx.inputs['Fac'].keyframe_insert('default_value', frame=frame)

def key_beam(frame, fac, pedglow):
    bm_.inputs['Fac'].default_value = fac; bm_.inputs['Fac'].keyframe_insert('default_value', frame=frame)
    gb.inputs['Emission Strength'].default_value = pedglow; gb.inputs['Emission Strength'].keyframe_insert('default_value', frame=frame)

# ---------- camera + animation per shot ----------
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 24
def look(frame, pos, target):
    cam.location = pos; cam.keyframe_insert('location', frame=frame)
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); cam.keyframe_insert('rotation_euler', frame=frame)

if SHOT == 'A':          # exterior at dawn, looking east past the temple; sun rises behind it
    sun_at(0, 6, -3.0); sun_at(115, 6, 5.0)
    key_beam(0, 0, 0)
    look(0, (-17, -7.5, 2.0), (2, 0, Z + 3.2)); look(115, (-14.5, -5.0, 2.6), (2, 0, Z + 3.4))
    bg.inputs['Strength'].default_value = 0.35
else:                    # cutaway from above-south: hall roof and shikhara hidden
    for o in [roof, top] + shik: o.hide_render = True
    cut(san, (-5.0, 0, Z + 1.75), (1.0, 4.4, 3.6))                            # open the west wall: cutaway
    az = math.radians(32); sp = Vector((math.cos(az), math.sin(az), 0.06)) * 14
    off = ray('rayoff', sp, (-0.95, 1.25, Z + 1.3)); on = ray('rayon', (14, 0, 1.0), (-3.5, 0, Z + 0.95))
    key_ray(off, 0, 0); key_ray(off, 12, 14); key_ray(off, 70, 14); key_ray(off, 84, 0)
    key_ray(on, 0, 0); key_ray(on, 112, 0); key_ray(on, 126, 16); key_ray(on, 201, 16)
    sun_at(0, 32, 2.5); sun_at(70, 32, 2.5); sun_at(120, 0, 2.5); sun_at(201, 0, 2.8)
    key_beam(0, 0, 0); key_beam(112, 0, 0); key_beam(135, 0.3, 6); key_beam(201, 0.35, 9)
    cam.data.lens = 22; look(0, (-13.5, -3.0, 11.0), (3.5, 0, Z)); look(201, (-11.0, -2.0, 8.6), (1.5, 0, Z + 0.4))

sc.frame_start, sc.frame_end = F0, F1
sc.frame_step = int(os.environ.get('STEP', 1))
sc.render.filepath = os.path.join(OUT, f'{SHOT}_')
bpy.ops.render.render(animation=True)
