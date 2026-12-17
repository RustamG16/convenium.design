# layered_scene.py : minimal layered scroll scene for Blender 4.5 (Cycles CPU, headless).
# Three textured planes (bg / mid / fg), one camera on a curve, compositor writes
#   color/f0001.png (RGBA 8-bit), depth/f0001.png (16-bit grey, near = white, FIXED range),
#   alpha_bg|alpha_mid|alpha_fg/f0001.png (8-bit grey masks).
# Run:  blender.exe -b --factory-startup -P layered_scene.py -- OUT_DIR [PCT=100] [FRAMES=all|1,30,60] [N=90] [PLATE_DIR]
# PLATE_DIR (optional): folder with bg.png, mid.png, fg.png (storyboard stills). Without it, procedural test plates are used.
import bpy, sys, os, math, time
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0]) if len(argv) > 0 else os.path.abspath('layered-out')
PCT = int(argv[1]) if len(argv) > 1 else 100
SEL = argv[2] if len(argv) > 2 else 'all'
N = int(argv[3]) if len(argv) > 3 else 90          # frame count = scrub steps (60..120 for a scene)
PLATES = argv[4] if len(argv) > 4 else None

PORTRAIT = os.environ.get('PORTRAIT') == '1'       # phone variant: set PORTRAIT=1, separate run, separate out dir
RES_X, RES_Y = (900, 1600) if PORTRAIT else (1600, 900)
OVERSCAN = 1.10                                    # camera sees 10% more than the page shows
LENS, SENSOR = 35.0, 36.0
CAM_Z0, CAM_Z1 = 10.0, 9.0                         # dolly in 1 unit over the whole scene
SWAY = 0.6                                         # lateral travel each side (world units)
PLANES = [('bg', -6.0, 1), ('mid', 0.0, 2), ('fg', 4.0, 3)]   # (name, z, object index)
NEAR, FAR = 4.5, 18.0                              # fixed depth range in metres from camera: NEVER auto-normalise per frame

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 12
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
sc.cycles.transparent_max_bounces = 8
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RES_X, RES_Y, PCT
sc.view_settings.view_transform = 'Standard'
sc.frame_start, sc.frame_end = 1, N
sc.render.fps = 30

# ---------- plates ----------
def plate(name):
    if PLATES and os.path.exists(os.path.join(PLATES, name + '.png')):
        return bpy.data.images.load(os.path.join(PLATES, name + '.png'))
    s = 256
    img = bpy.data.images.new(name, s, s, alpha=True)
    y, x = np.mgrid[0:s, 0:s] / (s - 1)
    px = np.zeros((s, s, 4), dtype=np.float32)
    if name == 'bg':
        px[..., 0], px[..., 1], px[..., 2], px[..., 3] = 0.10 + 0.2 * y, 0.15 + 0.3 * x, 0.35, 1
    elif name == 'mid':
        d = np.hypot(x - 0.5, y - 0.45)
        px[..., 0], px[..., 1], px[..., 2] = 0.9, 0.6, 0.2
        px[..., 3] = (d < 0.28).astype(np.float32)
    else:
        d = np.hypot(x - 0.2, y - 0.25)
        px[..., 0], px[..., 1], px[..., 2] = 0.95, 0.9, 0.8
        px[..., 3] = (d < 0.12).astype(np.float32)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img

def material(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.extension = 'EXTEND'
    em = nt.nodes.new('ShaderNodeEmission')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tex.outputs['Color'], em.inputs['Color'])
    nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m

# ---------- camera on a path ----------
cam_data = bpy.data.cameras.new('cam'); cam_data.lens = LENS; cam_data.sensor_width = SENSOR; cam_data.sensor_fit = 'HORIZONTAL'
cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam

crv = bpy.data.curves.new('path', 'CURVE'); crv.dimensions = '3D'
sp = crv.splines.new('BEZIER'); sp.bezier_points.add(2)
for bp, (x, y, z) in zip(sp.bezier_points, [(-SWAY, 0.0, CAM_Z0), (0.0, 0.25, (CAM_Z0 + CAM_Z1) / 2), (SWAY, 0.0, CAM_Z1)]):
    bp.co = (x, y, z); bp.handle_left_type = bp.handle_right_type = 'AUTO'
crv.use_path = True; crv.path_duration = N
path = bpy.data.objects.new('path', crv); sc.collection.objects.link(path)
fp = cam.constraints.new('FOLLOW_PATH'); fp.target = path; fp.use_curve_follow = False; fp.use_fixed_location = False
# progress 0..1 == frame 1..N, LINEAR = constant speed (ease only in the browser)
crv.eval_time = 0; crv.keyframe_insert('eval_time', frame=1)
crv.eval_time = N; crv.keyframe_insert('eval_time', frame=N)
for fc in crv.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# NOTE: constraint offsets the camera by the curve; the camera object itself stays at the origin.

# ---------- planes (sized to cover the overscanned frustum at their depth, plus the sway) ----------
tan_h = (SENSOR / 2) / LENS
for name, z, idx in PLANES:
    dist = CAM_Z0 - z
    w = 2 * dist * tan_h * OVERSCAN + 2 * SWAY + 0.5
    h = w * RES_Y / RES_X
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, z))
    o = bpy.context.active_object; o.name = 'plane_' + name; o.scale = (w, h, 1); o.pass_index = idx
    o.data.materials.append(material(name, plate(name)))

# ---------- passes + compositor ----------
vl = sc.view_layers[0]
vl.use_pass_z = True; vl.use_pass_object_index = True
sc.use_nodes = True                                  # fine in 4.5 (deprecated from 5.0)
nt = sc.node_tree; nt.nodes.clear()
rl = nt.nodes.new('CompositorNodeRLayers')
comp = nt.nodes.new('CompositorNodeComposite')
nt.links.new(rl.outputs['Image'], comp.inputs['Image'])

def file_node(label, fmt, depth, slots):
    n = nt.nodes.new('CompositorNodeOutputFile'); n.label = label
    n.base_path = OUT; n.format.file_format = 'PNG'; n.format.color_mode = fmt; n.format.color_depth = depth
    if label != 'color':                             # data, not picture: store raw values, no sRGB curve
        n.format.color_management = 'OVERRIDE'; n.format.linear_colorspace_settings.name = 'Non-Color'
    items = n.file_slots if hasattr(n, 'file_slots') else None
    if items is None: raise RuntimeError('File Output slots API changed: check bpy docs for this Blender version')
    items.clear() if hasattr(items, 'clear') else None
    for s in slots: items.new(s)
    return n

col = file_node('color', 'RGBA', '8', ['color/f'])
nt.links.new(rl.outputs['Image'], col.inputs[0])

# depth: Z (metres) -> fixed range, near = 1.0 (white), far = 0.0. Same range every frame, no per-frame normalise.
mr = nt.nodes.new('CompositorNodeMapRange'); mr.use_clamp = True
mr.inputs['From Min'].default_value = FAR; mr.inputs['From Max'].default_value = NEAR
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
nt.links.new(rl.outputs['Depth'], mr.inputs['Value'])
dep = file_node('depth', 'BW', '16', ['depth/f'])
nt.links.new(mr.outputs[0], dep.inputs[0])

alp = file_node('alpha', 'BW', '8', ['alpha_' + n + '/f' for n, _, _ in PLANES])
for i, (name, z, idx) in enumerate(PLANES):
    im = nt.nodes.new('CompositorNodeIDMask'); im.index = idx; im.use_antialiasing = True
    nt.links.new(rl.outputs['IndexOB'], im.inputs[0]); nt.links.new(im.outputs[0], alp.inputs[i])

# ---------- render ----------
frames = list(range(1, N + 1)) if SEL == 'all' else [int(x) for x in SEL.split(',')]
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
for f in frames:
    sc.frame_set(f)
    t = time.time()
    bpy.ops.render.render(write_still=False)
    print('FRAME %d/%d done in %.1fs (elapsed %.1fs)' % (f, N, time.time() - t, time.time() - t0), flush=True)
print('DONE frames=%d out=%s' % (len(frames), OUT), flush=True)
