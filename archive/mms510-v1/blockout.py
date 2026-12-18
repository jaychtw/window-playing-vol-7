import bpy as b,bmesh,os,math
from math import radians as rad, sin, cos, pi
from mathutils import Vector
s=b.context.scene
s.frame_start=1;s.frame_end=201;s.render.fps=24
D=b.data.objects
V=lambda p:Vector(p)*.001
def section(n):
 global c
 c=b.data.collections.new(n);s.collection.children.link(c)
def parent(o,p):
 if p:
  o.parent=p;o.location-=V(p['mm'])
def at(n,xyz,p=None):
 o=D.get(n) if n.startswith('SOCKET_') else None
 if o is None:
  o=b.data.objects.new(n,None);c.objects.link(o)
 o['mm']=xyz;o.location=V(xyz);o.empty_display_size=.006;parent(o,p)
 return o
def mat(n,h):
 m=b.data.materials.new(n);m.diffuse_color=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,);return m
R=mat('Crimson • proxy','ae282e');B=mat('Oxblood • proxy','66171e');G=mat('Champagne • proxy','dca859');K=mat('Graphite • proxy','30323b');T=mat('Titanium • proxy','767984');W=mat('Lens • proxy','c2f3ff');M=mat('MK43 • proxy','cf3430');L=mat('MAT_LED_MK43_BUST','ceffff')
def hull(n,p,m,pts):
 # All pieces are individual convex, closed solids
 bm=bmesh.new()
 for q in pts:bm.verts.new(Vector(q))
 r=bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
 assert all(e.is_manifold for e in bm.edges),n
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 for v in bm.verts:v.co=(v.co-Vector(p['mm']))*.001
 d=b.data.meshes.new(n);bm.to_mesh(d);bm.free();d.materials.append(m)
 o=b.data.objects.new(n,d);c.objects.link(o);o.parent=p;return o
def stack(n,p,m,*rows,axis=2,N=12):
 pts=[]
 for x,y,z,a,h in rows:
  for i in range(N):
   t=2*pi*i/N;u=a*cos(t);v=h*sin(t)
   pts.append([(x,y+u,z+v),(x+u,y,z+v),(x+u,y+v,z)][axis])
 return hull(n,p,m,pts)
def plate(n,p,m,face,y1,y2,sign=1):
 return hull(n,p,m,[(sign*x,y,z) for x,z in face for y in (y1,y2)])
def box(n,p,m,x,y,z,a,h,d):
 return hull(n,p,m,[(x+i*a/2,y+j*h/2,z+k*d/2) for i in (-1,1) for j in (-1,1) for k in (-1,1)])
def disk(n,p,m,x,y,z,r,t,axis=1,N=12):
 return stack(n,p,m,*[(*[a+(t*i/2 if j==axis else 0) for j,a in enumerate((x,y,z))],r,r) for i in (-1,1)],axis=axis,N=N)
def move(o,a,f,g,d,loc=False):
 path='location' if loc else 'rotation_euler';vec=getattr(o,path);start=vec[a]
 for time,k in [(f,0),(g,1),(202-g,1),(202-f,0)]:
  vec[a]=start+k*(d*.001 if loc else rad(d));o.keyframe_insert(data_path=path,index=a,frame=time)
 vec[a]=start
def pivot(n,pos,p,a,f,g,d):
 o=at(n,pos,p);move(o,a,f,g,d);return o
section('02   |   XLIII · magnetic insert')
socket=at('SOCKET_MK43_BUST',(0,-25,430))
bust=at('MK43_BUST_ROOT',(0,-25,430),socket)
stack('Magnetic foot',bust,K,(0,-25,422,34,22),(0,-25,429,40,25))
stack('XLIII • cuirass',bust,M,(0,-25,430,37,24),(0,-28,453,49,28),(0,-26,461,37,21),N=10)
disk('XLIII • bezel',bust,G,0,-57,446,10,3)
disk('XLIII • arc',bust,L,0,-60,446,7,2)
disk('Neck',bust,K,0,-32,463.5,10,3,2)
head=pivot('MK43_HEAD',(0,-35,485),bust,2,86,101,9)
def mask(p,x,y,z,a,h,m,eye):
 def pane(n,ma,face,i,j):
  plate(n,p,ma,[(u*a+x,z+v*h) for u,v in face],y-i,y-j)
 pane('Face shield',G,[(-.92,.64),(-.88,.04),(-.5,-.8),(.5,-.8),(.88,.04),(.92,.64)],0,3)
 pane('Chin guard',m,[(-.42,-.82),(.42,-.82),(.34,-1),(-.34,-1)],0,3)
 pane('Brow',m,[(-.31,.68),(.31,.68),(.21,.33),(-.21,.33)],3.3,4)
 for j in (-1,1):
  pane('Optic',eye,[(j*u,v) for u,v in [(.12,.02),(.78,.15),(.73,.03),(.16,-.075)]],3.3,4.2)
 pane('Mouth',K,[(-.39,-.58),(.39,-.58),(.29,-.51),(-.29,-.51)],3.3,4)
stack('XLIII • cranium',head,M,(0,-35,466,10,12),(0,-35,484,16,15),(0,-35,498,15,14),(0,-35,504,8,9))
mask(head,0,-51,485,15,18,M,L)
L.use_nodes=True
bs=L.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.45,.88,1,1)
for f,k in [(86,0),(101,1),(116,0)]:
 bs.inputs['Emission Strength'].default_value=k*4;bs.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
 L.diffuse_color=(.08+.58*k,.12+.83*k,.15+.85*k,1);L.keyframe_insert('diffuse_color',frame=f)
section('03   |   Tub · dorsal frame')
core=at('CHEST_CORE',(0,0,340))
stack('Bay floor',core,K,(0,-23,370,94,58),(0,-23,399,119,60),(0,-23,421,115,57))
stack('Spine wall',core,B,(0,56,370,71,14),(0,58,425,129,12),(0,58,469,127,30),(0,58,492,93,31))
box('Seat',core,T,0,2,456,82,3,66)
stack('Backbone',core,G,(0,102,379,20,9),(0,114,444,40,18),(0,110,490,30,13),N=8)
plate('Spinal shield',core,T,[(-15,474),(15,474),(10,413),(-10,413)],134,135)
for j,l in [(1,'L'),(-1,'R')]:
 stack('Bay cheek '+l,core,K,(j*90,-36,422,31,38),(j*94,-34,475,34,37),(j*86,-30,495,24,31))
 box('Cradle rail '+l,core,T,j*55,-27,454,6,49,62)
 stack('Dorsal fairing '+l,core,R,(j*75,96,379,28,13),(j*85,103,446,41,14),(j*81,103,497,29,13))
 for q,z in enumerate([417,465]):
  x=j*(61+q*5)
  disk('Vector bell '+l,core,K,x,121,z,17,5)
  disk('Vector ring '+l,core,T,x,125,z,13,2)
  disk('Vector nozzle '+l,core,W,x,127,z,8,1)
section('04   |   Canopy · double pivot')
link=pivot('HATCH_HELMET_ARM',(0,22,511),core,0,61,91,-105)
dome=pivot('HATCH_HELMET_DOME',(0,-35,514),link,0,75,91,24)
stack('Crown',dome,R,(0,-35,511,47,29),(0,-35,526,44,33),(0,-35,543,31,30),(0,-35,550,15,20),N=16)
for j in [-1,1]:
 disk('Rear pivot',link,G,j*24,22,511,7,8,0)
 box('Neck spar',core,K,j*24,22,497,8,9,13)
 box('Helmet linkage',link,T,j*17,-10,506,5,22,6)
 box('Dome stay',link,T,j*21,8,505,7,13,9)
 stack('Temple',dome,B,(j*29,-45,471,8,14),(j*34,-39,498,12,29),(j*33,-38,510,10,28))
 disk('Ear',dome,G,j*48,-38,498,10,3,0)
stack('Visor backing',dome,R,(0,-77,466,17,10),(0,-78,509,39,12),(0,-81,528,29,9))
mask(dome,0,-91,499,39,32,R,W)
section('05   |   Doors · collar · latch')
disk('Power drum',core,B,0,-100,415,24,9)
disk('Reactor shroud',core,T,0,-112,415,19,13,N=8)
disk('Reactor bezel',core,G,0,-121,415,16,4)
disk('Reactor lens',core,W,0,-125,415,13,2)
plate('Sternum',core,R,[(-32,370),(32,370),(22,388),(-22,388)],-110,-86)
for j,l in [(1,'L'),(-1,'R')]:
 p=(112*j,-85,414)
 door=pivot('HATCH_CHEST_MAIN_'+l,p,core,2,18,46,j*70)
 move(door,1,18,46,-j*26)
 if j==1:door=at('SOCKET_CHEST_L',p,door)
 def pl(n,m,f,y1,y2):plate(n+' '+l,door,m,f,y1,y2,j)
 pl('Main',R,[(26,400),(52,377),(106,407),(113,455),(47,462),(26,439)],-116,-97)
 pl('Chest return',B,[(36,386),(52,373),(99,398),(78,384),(47,368)], -96,-88)
 pl('Keystone',R,[(1,442),(24,442),(36,453),(1,470)],-115,-102)
 pl('Catch',G,[(2,444),(6,444),(6,465),(2,468)],-119,-117)
 for x in [62,82]:
  pl('Staple',G,[(x,437),(x+9,439),(x+9,459),(x,459)],-120,-117)
  box('Staple inlay',door,K,j*(x+4),-121,450,4,1,9)
 pl('Lower tab',G,[(2,392),(23,392),(23,395),(2,395)],-107,-105)
 if j<0:
  tab=at('INTERLOCK',(-6,-110,394),door)
  box('Key',tab,T,1,-110,393,16,3,2);move(tab,0,16,18,-12,True)
 else:
  box('Slot roof',door,T,8,-116,393,14,2,4)
 collar=pivot('HATCH_CHEST_UPPER_'+l,(111*j,-75,471),core,2,41,71,j*80)
 disk('Collar ball '+l,collar,T,j*111,-75,471,7,9,0)
 plate('Gorget '+l,collar,R,[(51,466),(105,466),(105,494),(61,505),(51,500)],-94,-76,j)
 plate('Collar clasp '+l,collar,G,[(64,475),(76,475),(76,499),(64,502)],-98,-95,j)
 cap=pivot('HATCH_SHOULDER_CAP_'+l,(112*j,-32,497),core,1,1,21,j*35)
 stack('Lift cap '+l,cap,R,(86*j,-27,498,25,45),(86*j,-27,519,21,33),N=8)
 box('Cap band',cap,G,j*86,-26,521,13,52,2)
section('06   |   Abdominal stack')
pel=at('PELVIS',(0,0,285))
stack('Crotch',pel,B,(0,0,255,31,39),(0,0,298,45,66),(0,0,320,55,63))
plate('Pelvic shield',pel,R,[(-31,304),(31,304),(17,264),(-17,264)],-74,-68)
stack('Girdle',pel,K,(0,0,321,70,68),(0,0,334,83,71))
stack('Abdominal',pel,R,(0,-6,335,78,73),(0,-8,369,94,78))
stack('Abdominal inset',pel,B,(0,-89,339,42,7),(0,-98,363,54,12),N=8)
plate('Belt',pel,G,[(-71,336),(71,336),(33,316),(-33,316)],-86,-81)
plate('Buckle',pel,T,[(-18,335),(18,335),(11,321),(-11,321)],-89,-87)
for j,l in [(1,'L'),(-1,'R')]:
 stack('Hip mantle '+l,pel,B,(j*100,0,322,19,48),(j*99,0,330,15,49),(j*100,0,347,8,36))
 disk('Hip pin '+l,pel,T,j*52,0,291,5,3,0)
 disk('Shoulder spindle '+l,core,T,j*131,0,445,9,5,0)
 section('07   |   Leg '+l)
 leg=at('LEG_UPPER_'+l,(95*j,0,285),pel);leg.lock_rotation[1]=True
 knee=at('LEG_LOWER_'+l,(105*j,-15,175),leg)
 ankle=at('FOOT_'+l,(105*j,10,48),knee)
 def tube(n,p,m,*rows,N=12):stack(n+' '+l,p,m,*[(x*j,y,z,a,h) for x,y,z,a,h in rows],N=N)
 tube('Hip',leg,K,(95,0,285,40,39),(95,0,307,32,30))
 tube('Thigh',leg,R,(104,-10,208,48,53),(96,0,275,49,58),(95,0,284,41,49))
 tube('Quad rim',leg,G,(104,-10,198,47,52),(104,-10,207,49,54))
 tube('Side cassette',leg,G,(160,-4,213,6,21),(156,-1,272,8,28),(151,0,282,6,18),N=8)
 for q in [-1,1]:
  disk('Thigh strut',leg,T,j*171,q*13,242,4,46,2)
 tube('Knee',knee,K,(105,-9,153,40,47),(105,-10,197,41,47))
 for q in [-1,0,1]:
  disk('Knee piston',knee,T,105*j+q*14,45,176,6,41,2)
 plate('Knee shield '+l,knee,R,[(62,196),(148,196),(138,152),(105,130),(72,152)],-79,-65,j)
 for i,(r,m) in enumerate([(25,K),(20,T),(16,G),(11,W)]):
  disk('Knee optic',knee,m,105*j,-82-i*4,170,r,3)
 tube('Greave',knee,R,(105,10,68,50,53),(105,11,117,57,65),(105,4,152,49,60))
 tube('Boot cuff',knee,B,(105,9,55,47,50),(105,10,67,51,53))
 plate('Instep '+l,knee,R,[(70,70),(140,70),(137,116),(73,116)],-64,-55,j)
 box('Shin tag',knee,G,105*j,-66,96,19,2,10)
 box('Rear vent',knee,T,105*j,80,112,17,5,49)
 box('Calf light',knee,W,105*j,84,112,9,2,32)
 tube('Foot',ankle,B,(105,-13,0,56,65),(105,-13,17,58,66),(105,-3,54,46,51),N=8)
 tube('Toe cap',ankle,R,(105,-99,15,53,18),(105,-98,24,51,17),(105,-86,40,34,13),N=8)
 tube('Toe sole',ankle,T,(105,-100,0,55,20),(105,-100,14,54,20),N=8)
 for q in [-1,1]:
  box('Heel pad',ankle,K,105*j+q*26,76,9,42,43,18)
  box('Heel',ankle,R,105*j+q*26,73,31,39,39,24)
 disk('Rocker',ankle,G,j*166,15,35,18,11,0)
 disk('Axle',ankle,T,j*174,15,35,10,4,0)
section('08   |   Standard modules')
for j,l in [(1,'L'),(-1,'R')]:
 pos=(165*j,5,445)
 mount=at('SOCKET_ARM_L' if j>0 else 'Clavicle R',pos,core)
 arm=at('ARM_UPPER_'+l,pos,mount)
 cap=pivot('PAULDRON_'+l,(137*j,4,455),arm,1,1,21,-j*35)
 move(cap,0,1,21,j*15,True)
 def tube(n,p,m,*rows,N=12):stack(n+' '+l,p,m,*[(x*j,y,z,a,h) for x,y,z,a,h in rows],N=N)
 tube('Pauldron',cap,R,(191,4,466,53,67),(186,4,493,46,57),(173,4,522,27,35),(165,4,529,15,19),N=10)
 tube('Lip',cap,B,(191,4,455,54,68),(191,4,465,54,69))
 disk('Shoulder roundel',cap,G,249*j,4,474,20,5,0)
 disk('Shoulder insert',cap,K,254*j,4,474,13,2,0)
 tube('Rotator',arm,K,(181,5,416,41,47),(180,5,454,43,52))
 tube('Yoke',arm,G,(187,5,400,45,49),(184,5,415,44,49))
 tube('Bicep',arm,R,(203,8,345,41,48),(190,6,399,46,49))
 tube('Bicep band',arm,T,(206,9,333,42,46),(205,9,344,42,47))
 el=(215*j,10,310)
 fore=at('ARM_LOWER_'+l,el,arm)
 tube('Elbow',fore,K,(216,10,294,35,41),(212,10,332,36,41))
 socket=at('SOCKET_FOREARM_'+l,el,fore)
 tube('Gauntlet',fore,R,(220,-14,212,35,39),(215,4,275,40,51),(215,7,293,38,44))
 tube('Cuff',fore,G,(225,-14,201,34,39),(225,-14,211,36,40))
 tube('Slide',socket,K,(259,-12,212,3,27),(259,4,289,3,35),N=8)
 for q in range(3):
  z=212+28*q
  tube('Gold shell '+str(q),socket,G,(268+q,-13+6*q,z,5,37),(269+q,-7+6*q,z+26,5,42),N=8)
 hand=at('HAND_'+l,(225*j,-15,195),fore)
 disk('Wrist',hand,K,225*j,-15,192,27,16,2)
 tube('Hand',hand,B,(223,-18,140,32,36),(225,-16,183,34,37),N=8)
 for q in range(4):
  y=-46+q*19
  box('Knuckle',hand,R,222*j,y,127+abs(q-1),43,17,19)
  box('Finger',hand,T,196*j,y,129+abs(q-1),7,15,14)
 box('Thumb',hand,R,199*j,-58,161,20,13,29)
section('09   |   Jackhammer · swap for ARM_UPPER_L')
jh=at('JH_SHOULDER',(165,5,445),D['SOCKET_ARM_L'])
el=at('JH_ELBOW',(215,10,310),jh)
base=at('SOCKET_JH_FOREARM',(215,10,310),el)
p=at('JH_PISTON_EXTEND',(215,10,305),base)
move(p,2,1,51,-60,True)
stack('JH • shoulder',jh,R,(186,5,433,47,59),(183,5,479,46,60),(171,5,510,30,35))
disk('JH • hub',jh,T,247,5,456,33,7,0)
disk('JH • ring',jh,G,254,5,456,26,5,0)
stack('JH • upper',jh,B,(213,10,341,47,51),(190,5,432,44,52))
disk('JH • elbow',el,K,215,10,336,43,8,2)
for i in range(8):
 t=i*pi/4
 disk('JH • liner',el,K,232+41*cos(t),10+41*sin(t),309,8,43,2)
for i in range(12):
 t=pi*i/6
 disk('JH • drive',base,G,232+42*cos(t),10+42*sin(t),275,10.5,24,2)
# Annular carriage, four guide rails with clear central passage
for i in range(8):
 t=i*pi/4;disk('JH • guide',base,T,232+41*cos(t),10+41*sin(t),244,8,36,2)
disk('JH • shaft',p,K,232,10,274,29,108,2)
disk('JH • ram',p,R,232,10,209,53,21,2)
disk('JH • ferrule',p,G,232,10,193,50,9,2)
box('JH • fist',p,B,232,10,181,72,84,14)
for i in range(4):box('JH • finger',p,R,232,-23+i*22,166.5,59,19,13)
for o in c.objects:o.hide_viewport=True;o.hide_render=True

for f,n in [(1,'01   Lift'),(16,'02   Unlock'),(41,'03   Collar'),(61,'04   Retract'),(86,'05   Wake'),(101,'EXPOSED'),(201,'CLOSED')]:s.timeline_markers.new(n,frame=f)
s.frame_set(1)
s.world=b.data.worlds.new('Stone');s.world.color=(.15,.17,.20)
sh=s.display.shading
sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.4;sh.curvature_valley_factor=1.25;sh.show_object_outline=True;sh.object_outline_color=(.024,.018,.024);sh.background_type='WORLD'
s.view_settings.view_transform='Standard'
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.overlay.show_overlays=False;v.shading.studio_light='paint.sl';v.shading.show_cavity=True;v.region_3d.view_rotation=Vector((.4,1,-.16)).to_track_quat('-Z','Y')
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('mms510_gate2_blockout.blend'),compress=True)
