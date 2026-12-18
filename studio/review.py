"""Blender 5.3. Run against the saved Hulkbuster.blend in background mode.
Writes separate PNGs beside the input file. Does not save over the model.
"""
from pathlib import Path
from math import radians
import bpy
from mathutils import Vector

scene = bpy.context.scene
rig, = [obj for obj in scene.objects if obj.type == 'ARMATURE']
bones = rig.pose.bones
out = Path(bpy.data.filepath).parent / 'renders'
out.mkdir(exist_ok=True)

def update():
    rig.update_tag()
    bpy.context.view_layer.update()
    for curve in rig.animation_data.drivers:
        if not curve.driver.is_valid:
            raise RuntimeError(curve.data_path)

def set_pose(values):
    for name, angles in values.items():
        bones[name].rotation_euler = tuple(map(radians, angles))
    update()

def render(view, camera, wide=False):
    scene.camera = next(o for o in scene.objects if o.type == 'CAMERA'
                        and o.name.startswith(camera + ' |'))
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1032 if wide else 1320
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out / (view + '.png'))
    scene.render.image_settings.file_format = 'PNG'
    scene.cycles.samples = 12
    update()
    bpy.ops.render.render(write_still=True)

if not bpy.data.filepath or not bpy.app.background:
    raise RuntimeError('Run this script on a saved model in background mode.')
for key in ['Cockpit', 'Fist.L', 'Fist.R', 'Guard.L', 'Guard.R']:
    rig[key] = 0.0
update()
rest = {p.name: p.matrix.copy() for p in bones}
for fraction in (.25, .5, .75, 1.):
    rig['Cockpit'] = fraction
    update()
    assert (bones['Mark 43'].matrix.translation - rest['Mark 43'].translation).length < 1e-5
for name in ['Canopy', 'Breastplate.L', 'Breastplate.R', 'Clavicle hatch.L', 'Clavicle hatch.R']:
    assert bones[name].matrix != rest[name], name
render('cockpit','02',True)
rig['Cockpit'] = 0.0
update()
for name in ['Canopy', 'Breastplate.L', 'Breastplate.R']:
    assert (bones[name].matrix.translation - rest[name].translation).length < 1e-5
render('hero','01')
render('front','03')
render('back','04')
render('helmet','05',True)
rig['Fist.R'] = .85
rig['Guard.L'] = 1.
set_pose({'Shoulder.L': (-52, 0, 12), 'Shoulder.R': (-10, 0, -10),
          'Elbow.L': (-32, 0, 0), 'Elbow.R': (-50, 0, 0),
          'Hip.L': (-24, 0, 4), 'Knee.L': (46, 0, 0),
          'Ankle.L': (-22, 9, 0), 'Spine': (0, -8, 0)})
for name in ['Finger 1.R', 'Tip 1.R', 'Slide.L', 'Kneecap.L']:
    assert bones[name].matrix != rest[name], name
render('articulation','01')
print('Checked rig and rendered six views to', out)
