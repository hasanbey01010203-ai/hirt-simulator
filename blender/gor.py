# npz parçalarını birlikte göster: gor.py cikti.png gorunum parca:renk ...   (gorunum: yuz|boy|yan)
import sys, os, math, glob
import numpy as np, bpy
from mathutils import Vector
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')
bpy.ops.wm.read_factory_settings(use_empty=True)
Z = {}
for f in glob.glob(D + '/h_*.npz'):
    z = np.load(f)
    for k in z.files: a, q = k.split('|'); Z.setdefault(a, {})[q] = z[k]
def hx(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))
RK = {1: (.62, .45, .42), 2: (.10, .04, .04), 4: (.80, .80, .82), 5: (1, 1, 1)}
def ekle(ad, renk, ro=.55, dx=0):
    d = Z[ad]; me = bpy.data.meshes.new(ad); p = d['p'].copy(); p[:, 1] += dx; me.from_pydata(p.tolist(), [], d['t'].tolist())
    me.normals_split_custom_set_from_vertices(d['n'].tolist())
    c = np.ones((len(p), 4)); c[:, :3] = np.array(hx(renk)) * (.55 + .45 * d['a'])[:, None]
    for i, m in RK.items(): c[d['m'] == i, :3] *= m
    at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', c.astype('f4').ravel())
    mt = bpy.data.materials.new(ad); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; a = mt.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'c'
    mt.node_tree.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = ro
    me.materials.append(mt); o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o)
def goz(dx=0):
    for s in (1, -1):
        for r, x, c in ((.0127, .0655, 'f2eeea'), (.0068, .0722, '4a2c18'), (.0035, .0757, '050505')):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, s * .0315 + dx, 1.6515), segments=32, ring_count=16); o = bpy.context.object; bpy.ops.object.shade_smooth()
            mt = bpy.data.materials.new('g'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*hx(c), 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .1; o.data.materials.append(mt)
png, gor = sys.argv[1:3]; grup = [[]]
for a in sys.argv[3:]:
    if a == '+': grup.append([])
    else: grup[-1].append(a)
ara = {'yuz': .30, 'boy': 1.15, 'yan': 1.15, 'el': 1}[gor]
for i, g in enumerate(grup):
    dx = (i - (len(grup) - 1) / 2) * -ara
    for a in g: ad, r = a.split(':'); ekle(ad, r, dx=dx)
    if any(a.startswith('kafa') for a in g): goz(dx)
def isik(l, e, s, c=(1, 1, 1)):
    d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.size = s; d.color = c; o = bpy.data.objects.new('l', d); bpy.context.collection.objects.link(o); o.location = l; o.rotation_euler = (Vector((0, 0, 1.3)) - o.location).to_track_quat('-Z', 'Y').to_euler()
isik((2.2, 1.6, 2.9), 90, .9, (1, .94, .85)); isik((1.5, -2.6, 1.6), 30, 2, (.8, .9, 1)); isik((-2, -1, 2.6), 70, 1)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .34, .40, 1); S = bpy.context.scene; S.world = w
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); S.camera = o; n = len(grup)
t = {'yuz': Vector((0, 0, 1.625)), 'boy': Vector((0, 0, .92)), 'yan': Vector((0, 0, .92)), 'el': Vector((0, .5, .95))}[gor]
o.location = t + {'yuz': Vector((1.3, .55, .08)), 'boy': Vector((6, 1.6, .5)), 'yan': Vector((-1.8, 6, .6)), 'el': Vector((1.2, .9, .2))}[gor]; c.lens = {'yuz': 120, 'boy': 85, 'yan': 85, 'el': 90}[gor]
if n > 1 : 
    o.location = t + Vector((1, .35 if gor == 'yuz' else .2, .08)) * (n * ara * 1.7 + 1.0); c.lens = 70 
o.rotation_euler = (t - o.location).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = 20; S.cycles.use_denoising = True; S.cycles.max_bounces = 3
S.render.resolution_x, S.render.resolution_y = (760, 860) if n == 1 else (1500, 620); S.render.filepath = png; S.view_settings.view_transform = 'AgX'; bpy.ops.render.render(write_still=True)
