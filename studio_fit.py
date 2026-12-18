"""Apply the second silhouette pass to the first saved Hulkbuster scene.
Run in Blender background mode. Leaves the source scene untouched.
"""
import bpy
from pathlib import Path
from math import sin, cos, pi, radians
from mathutils import Vector

scene = bpy.context.scene
rig, = [obj for obj in scene.objects if obj.type == 'ARMATURE']
original = Path(bpy.data.filepath)
destination = original.with_name('Hulkbuster-studio.blend')
if not bpy.app.background or not original.is_file() or destination.exists():
    raise RuntimeError('Requires background mode, a saved source scene and a free output name.')
if rig.get('Studio fit') or abs(rig.data.bones['Wrist.L'].head_local.x - 1.47) > .001:
    raise RuntimeError('Use the first saved scene. The wrist adjustment may already be present.')

# Mesh coordinates are in bind space, in metres. Preserve the mirrored
# finger pivot positions when the palm span changes.
def fit(name, p):
    x,y,z = p
    side = 1 if name.endswith('.L') else -1
    hand = name.startswith(('Wrist', 'Finger', 'Tip', 'Thumb'))
    if hand:
        x = side*(1.47+(abs(x)-1.47)*1.22)
        y = -.23 + (y+.23)*1.22
        z = 2.12 + (z-2.12)*1.15
    if hand or name.startswith(('Elbow','Slide')):
        x -= side * min(1., max(0., (2.90-z)/.70)) * .10
    if name == 'Mark 43':
        x *= 1.10
        y = -.34 + (y+.34)*1.07
        z = 3.64 + (z-3.64)*1.035
    return Vector((x,y,z))

bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for bone in rig.data.edit_bones:
    offset = fit(bone.name, bone.head) - bone.head
    bone.translate(offset)
bpy.ops.object.mode_set(mode='OBJECT')
for obj in scene.objects:
    if obj.parent != rig or obj.parent_type != 'BONE' or obj.type != 'MESH':
        continue
    name = obj.parent_bone
    for vertex in obj.data.vertices:
        vertex.co = fit(name, vertex.co)
    obj.data.update()
    bone = rig.data.bones[name]
    bind = bone.matrix_local.copy()
    bind.translation = bone.tail_local
    obj.matrix_parent_inverse = bind.inverted()

for side, sign in [('.L',1),('.R',-1)]:
    rig.pose.bones['Ankle'+side].rotation_euler[1] = radians(9*sign)
    rig.pose.bones['Wrist'+side].rotation_euler[2] = radians(-9*sign)
    for curve in rig.animation_data.drivers:
        if curve.data_path == rig.pose.bones['Slide'+side].path_from_id('location'):
            shift = (-.02*sign,.27,.11)[curve.array_index]
            curve.driver.expression = str(shift) + '*min(1,max(0,u))'

# A curved paper sweep removes the exposed horizon on both cameras.
floor = bpy.data.objects['Infinity']
me = floor.data
mat = me.materials[0]
mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.026,.032,.048,1)
mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = .61
rows = [(6,-.005),(8,-.005)] + [(8+4*sin(pi*i/32),4-4*cos(pi*i/32)) for i in range(1,17)] + [(12,30)]
verts = [(0,0,-.005)] + [(r*cos(i*pi/64),r*sin(i*pi/64),z) for r,z in rows for i in range(128)]
faces = [(0,1+i,1+(i+1)%128) for i in range(128)]
for j in range(len(rows)-1):
    for i in range(128):
        a,b = 1+j*128+i, 1+j*128+(i+1)%128
        faces.append((a,b,b+128,a+128))
me.clear_geometry()
me.from_pydata(verts,[],faces)
me.update()
for face in me.polygons:
    face.use_smooth = True
floor.visible_glossy = False
floor.visible_shadow = False
floor.visible_diffuse = False
scene.world.node_tree.nodes.get('Background').inputs[1].default_value = .31
for light in bpy.data.lights:
    light.energy *= .78
rig['Studio fit'] = True
rig.update_tag()
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)
