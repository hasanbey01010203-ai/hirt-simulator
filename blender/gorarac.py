import sys, os, math, glob, bpy, json
from mathutils import Vector, Matrix
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models'); bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(glob.glob(D + '/araba?.glb')): bpy.ops.import_scene.gltf(filepath=f)
SP = {}; [SP.update(json.load(open(f))) for f in glob.glob(D + '/araba?.json')]
O = {o.name: o for o in bpy.context.scene.objects}; png = sys.argv[1]; L = sys.argv[2:]; RK = [(.75, .72, .68), (.5, .03, .03), (.02, .06, .25), (.8, .55, .1), (.03, .25, .12)]
for m in bpy.data.materials:
    if m.name.startswith('glass'): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .28; b.inputs['Base Color'].default_value = (.1, .15, .15, 1)
for o in O.values(): o.hide_render = True
for i, a in enumerate(L):
    s = SP[a]; y = ((len(L) - 1) / 2 - i) * 2.5; o = O['dc_' + a]; o.hide_render = False; o.location = (0, y, 0)
    for k, ms in enumerate(o.material_slots):
        if ms.material.name.startswith('paint'): m = ms.material.copy(); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*RK[i % 5], 1); o.data = o.data.copy() if o.data.users > 1 else o.data; o.data.materials[k] = m
    for sx in (1, -1):
        for sy in (1, -1):
            w = O['dr_' + 'dabc'[i % 4]].copy(); bpy.context.collection.objects.link(w); w.hide_render = False; w.matrix_world = Matrix.Translation((sx * s['wb'] / 2, y + sy * (s['W'] / 2 - .10), s['r'])) @ Matrix.Diagonal((s['r'], .19 * sy, s['r'], 1)) @ w.matrix_world.to_3x3().to_4x4()
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.18, .17, .16, 1); bpy.context.object.data.materials.append(g)
sn = bpy.data.lights.new('s', 'SUN'); sn.energy = 3.5; sn.angle = .05; so = bpy.data.objects.new('s', sn); bpy.context.collection.objects.link(so); so.rotation_euler = (.7, .35, .6)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .55, .7, 1); S = bpy.context.scene; S.world = w; c = bpy.data.cameras.new('c'); c.lens = 50; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); S.camera = o; t = Vector((0, 0, .6)); q = float(os.environ.get('ACI', 40)); R = len(L) * 2.2 + 3.4
o.location = (math.cos(math.radians(q)) * R, math.sin(math.radians(q)) * R, R * .33 + .6); o.rotation_euler = (t - o.location).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 1500, 700; S.render.filepath = png; S.view_settings.view_transform = 'AgX'; bpy.ops.render.render(write_still=True)
