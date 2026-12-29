"""Real photo + depth map -> a 3D mesh in Blender, filmed by a moving camera (true parallax).
Usage: python3 depth3d.py <img> <depth16.png> <outdir> <frames> <move: push|crane|drift>"""
import bpy, sys, math, numpy as np, cv2, os
from mathutils import Vector

IMG, DEP, OUT, N, MOVE = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 3; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0; sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.02, 0.03, 1)

img = cv2.imread(IMG); H0, W0 = img.shape[:2]
d = cv2.imread(DEP, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535.0
d = cv2.GaussianBlur(d, (0, 0), 2.0)
GW = 360; GH = int(GW * H0 / W0)
ds = cv2.resize(d, (GW, GH), interpolation=cv2.INTER_AREA)
near, far = 3.0, 16.0
z = 1.0 / (1.0 / far + ds * (1.0 / near - 1.0 / far))           # disparity -> distance
fov = math.radians(62); fx = (GW / 2) / math.tan(fov / 2)
u, v = np.meshgrid(np.arange(GW), np.arange(GH))
X = (u - GW / 2) / fx * z; Y = -(v - GH / 2) / fx * z
verts = np.stack([X, Y, -z], -1).reshape(-1, 3)
idx = np.arange(GW * GH).reshape(GH, GW)
faces = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
if os.environ.get('TEAR'):   # drop faces that stretch across a big depth jump (temple edge vs sky)
    zf = z.reshape(-1)[faces]; keep = (zf.max(1) / zf.min(1)) < float(os.environ['TEAR']); faces = faces[keep]
me = bpy.data.meshes.new('photo'); me.from_pydata(verts.tolist(), [], faces.tolist()); me.update()
uvl = me.uv_layers.new(); uvs = np.stack([u / (GW - 1), 1 - v / (GH - 1)], -1).reshape(-1, 2)
loop_uv = uvs[np.array([l.vertex_index for l in me.loops])]; uvl.data.foreach_set('uv', loop_uv.ravel())
ob = bpy.data.objects.new('photo', me); sc.collection.objects.link(ob)
m = bpy.data.materials.new('p'); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(IMG); t.interpolation = 'Cubic'
e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial')
m.node_tree.links.new(t.outputs['Color'], e.inputs['Color']); m.node_tree.links.new(e.outputs[0], o.inputs[0]); me.materials.append(m)

if os.environ.get('TEAR'):   # flat copy of the photo far behind, fills the torn gaps
    zb = far * 1.6; hw = (GW / 2) / fx * zb; hh = (GH / 2) / fx * zb
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -zb)); bp = bpy.context.object; bp.scale = (2 * hw, 2 * hh, 1)
    bp.data.materials.append(m)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'
# the 9:16 frame sees the middle of the wide photo at the photo's own vertical field of view
vfov = 2 * math.atan((GH / 2) / fx); cam.data.angle = vfov * float(os.environ.get('ANG', 0.92))
def key(f, pos, rot_deg):
    cam.location = pos; cam.rotation_euler = tuple(math.radians(r) for r in rot_deg)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
if MOVE == 'push':      # slow push in towards the centre (doorway), slight rise
    key(1, (-0.3, -0.1, 0), (2, 0, 0)); key(N, (-0.3, 0.1, -1.15), (4, 0, 0))
elif MOVE == 'crane':   # sideways orbit-like slide with a counter turn
    key(1, (-0.35, 0.0, 0), (7.0, -1.0, 0)); key(N, (0.35, 0.1, -0.6), (8.0, 1.0, 0))
else:                   # gentle drift + pull back
    key(1, (0.4, 0, -0.8), (0, 2, 0)); key(N, (-0.3, 0.1, 0.0), (0.5, -1.5, 0))
sc.frame_start, sc.frame_end = int(os.environ.get("F0",1)), int(os.environ.get("F1",N))
sc.render.filepath = os.path.join(OUT, 'f_')
bpy.ops.render.render(animation=True)
