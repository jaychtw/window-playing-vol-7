import bpy,math
rig,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
bones=rig.pose.bones
print('rig bones',len(bones),'meshes',sum(o.type=='MESH' and o.parent==rig for o in bpy.context.scene.objects))
def evaluate():
 rig.update_tag()
 bpy.context.view_layer.update()
 assert all(f.driver.is_valid for f in rig.animation_data.drivers)
for suffix in ['.L','.R']:
 bones['Knee'+suffix].rotation_euler.x=math.radians(48)
 rig['Fist'+suffix]=1.
 rig['Guard'+suffix]=1.
 evaluate()
 a=math.degrees(bones['Kneecap'+suffix].rotation_euler.x)
 b=math.degrees(bones['Finger 1'+suffix].rotation_euler.z)
 c=bones['Slide'+suffix].location.length
 print(suffix, 'knee follower',a,'curl',b,'guard travel',c)
 assert abs(a-23.04)<.01 and abs(abs(b)-31)<.01 and .28<c<.3
for i in range(11):
 rig['Cockpit']=i/10
 evaluate()
 print(i,*(round(math.degrees(bones[key].rotation_euler[axis]),2) for key,axis in [('Clavicle hatch.L',0),('Canopy',0),('Breastplate.L',1)]))
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.filepath)
