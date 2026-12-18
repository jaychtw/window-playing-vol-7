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

# Fade the contact shadow plane into a matching camera background.
floor = bpy.data.objects['Infinity']
me = floor.data
mat = me.materials[0]
mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.026,.032,.048,1)
mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = .61
nt = mat.node_tree
def node(kind):
    return nt.nodes.new('ShaderNode'+kind)
dist = node('VectorMath')
dist.operation = 'LENGTH'
nt.links.new(node('NewGeometry').outputs['Position'], dist.inputs[0])
rng = node('MapRange')
rng.interpolation_type = 'SMOOTHERSTEP'
rng.inputs[1].default_value = 1.5
rng.inputs[2].default_value = 6.8
nt.links.new(dist.outputs['Value'],rng.inputs[0])
tone = (.024,.031,.047,1)
bg = node('Emission')
bg.inputs[0].default_value = tone
mix = node('MixShader')
nt.links.new(rng.outputs[0],mix.inputs[0])
nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
nt.links.new(bg.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
nt = scene.world.node_tree
mix = node('MixShader')
bg = node('Background')
bg.inputs[0].default_value = tone
nt.links.new(node('LightPath').outputs['Is Camera Ray'],mix.inputs[0])
nt.links.new(nt.nodes.get('Background').outputs[0],mix.inputs[1])
nt.links.new(bg.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('World Output').inputs[0])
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
