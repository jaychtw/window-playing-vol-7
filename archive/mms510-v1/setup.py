import bpy as b, os, glob, math
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='Window Playing VII  •  MMS510'
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=1
s.unit_settings.length_unit='MILLIMETERS'
def coll(n):
 c=b.data.collections.new(n);s.collection.children.link(c);return c
def empty(n,p,c):
 o=b.data.objects.new(n,None);c.objects.link(o);o.location=Vector(p)*.001;o.empty_display_size=.009;return o
c=coll('00   |   Contract · mount points')
for n,p in dict(MK43_BUST=(0,-25,430),CHEST_L=(112,-85,414),ARM_L=(165,5,445),FOREARM_L=(215,10,310),FOREARM_R=(-215,10,310),JH_FOREARM=(215,10,310)).items():
 o=empty('SOCKET_'+n,p,c);o['neutral_mm']=p;o.empty_display_type='ARROWS'
g=coll('01   |   Registration · 550 mm')
empty('ROOT',(0,0,0),g)
empty('CROWN',(0,-35,550),g)
for z in [0,550]:
 o=empty('Datum %d mm'%z,(0,0,z),g);o.empty_display_type='CIRCLE';o.empty_display_size=.21
for n,path,pos,rz,h in [('Front · manual 32','front.png',(0,330,275),0,570),('Left · tier 2','MMS*/ref*/02*/*side_left*',(-330,0,275),90,555),('Rear · tier 2','MMS*/ref*/02*/*back_straight*',(0,-330,259),180,655)]:
 o=empty(n,pos,g);o.empty_display_type='IMAGE';o.data=b.data.images.load(os.path.abspath(glob.glob(path)[0]));o.data.pack();o.empty_display_size=h/1000;o.rotation_euler=(math.pi/2,0,math.radians(rz));o.empty_image_side='FRONT';o.empty_image_depth='BACK';o.show_empty_image_perspective=False;o.show_empty_image_only_axis_aligned=True;o.color[3]=.45
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.clip_start=.001;r=v.region_3d;r.view_location=(0,0,.275);r.view_distance=1.03;r.view_rotation=Vector((0,1,0)).to_track_quat('-Z','Y');r.view_perspective='ORTHO'
s.render.resolution_percentage=100
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('mms510_gate1_setup.blend'),compress=True)
