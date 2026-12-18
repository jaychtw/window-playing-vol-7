"""Window Playing VII | rebuild from an empty scene in Blender 5.3
blender -b -t 8 -P forge.py -- hero open back
"""
import bpy, bmesh, os, sys, time
from math import *
from mathutils import Vector as V, Matrix
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
folder=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def collection(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
body=collection('01  /  MARK XLIV     •     hard surfaces')
rigs=collection('02  /  KINEMATICS')
stage=collection('03  /  PHOTOGRAPHY')
def finish(n,c,metal,rough,coat=0,light=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.metallic=metal;m.roughness=rough;m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF').inputs
 for k,x in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.165),('Emission Color',(*c,1)),('Emission Strength',light)]:b[k].default_value=x
 return m
R=finish('01  Candy • racing crimson',(.425,.013,.025),.68,.265,.42)
D=finish('02  Oxblood • return edges',(.22,.006,.012),.7,.29,.36)
H=finish('03  Lacquer • scarlet',(.52,.022,.03),.63,.24,.4)
G=finish('04  Anodized • warm gold',(.89,.48,.106),.84,.26,.23)
B=finish('05  Burnished brass',(.44,.206,.045),.84,.32)
T=finish('06  Brushed Ti',(.48,.515,.555),.87,.28)
S=finish('07  Moly steel',(.135,.158,.184),.84,.32)
K=finish('08  Blued steel',(.034,.042,.055),.64,.36)
N=finish('09  Gaskets',(.008,.01,.015),.12,.49)
W=finish('10  Arc • diffuser',(.63,.92,1),.18,.18,.2,4.8)
A=finish('11  Arc • dielectric',(.025,.27,.36),.54,.21,.3,.65)
U=.01
joints={}; buffers={}
def vec(p):return V((s*p[0],-p[1],p[2]))*U
def plus(p,q):return tuple(V(p)+V(q))
def step(p,n,l):return tuple(V(p)+V(n).normalized()*l)
def joint(n,p,par=None,length=12):
 global active
 active=n+suffix;joints[active]=(vec(p),par,length);return active
def mesh(mat,vs,fs,b=0,smooth=False):
 key=(active,mat,b,smooth)
 v,f=buffers.setdefault(key,([],[]));k=len(v)
 v.extend(vec(p) for p in vs);f.extend(tuple(i+k for i in face) for face in fs)
def shell(m,rings,b=0,sm=True):
 n=len(rings[0]);vs=sum(rings,[]);fs=[tuple(range(n))[::-1],tuple(range(len(vs)-n,len(vs)))]
 for k in range(0,len(vs)-n,n):
  for i in range(n):
   j=(i+1)%n;fs.append((k+i,k+j,k+j+n,k+i+n))
 mesh(m,vs,fs,b,sm)
def signpow(x,e):return copysign(abs(x)**e,x)
def lathe(m,rows,b=.6,e=.86,n=48,fn=None):
 # cross sections z, radius x, radius depth, centre x, centre depth, optional slope x & y
 rings=[]
 for row in rows:
  z,w,d,x,y,sl,tilt=(tuple(row)+(0,)*6)[:7];ring=[]
  for i in range(n):
   a=tau*i/n;u=signpow(sin(a),e);v=signpow(cos(a),e)
   p=(x+w*u,y+d*v,z+u*sl+v*tilt)
   ring.append(fn(*p) if fn else p)
  rings.append(ring)
 shell(m,rings,b)
def frame(n):
 n=V(n).normalized();a=V((0,0,1)) if abs(n.z)<.9 else V((0,1,0))
 u=a.cross(n).normalized();return u,n.cross(u),n
F=(0,1,0);X=(1,0,0);Z=(0,0,1)
def disk(m,p,n,r,h,b=.35,count=32):
 u,v,w=frame(n)
 shell(m,[[V(p)+u*(r*cos(i*tau/count))+v*(r*sin(i*tau/count))+w*k for i in range(count)] for k in (-h/2,h/2)],b,count>10)
def rod(m,p,q,r,b=.28,count=20):
 disk(m,(V(p)+V(q))*.5,V(q)-V(p),r,(V(q)-V(p)).length,b,count)
def orb(m,p,d,n=36):
 lathe(m,[(p[2]+d[2]*sin(t),d[0]*cos(t),d[1]*cos(t),p[0],p[1]) for t in [-1.55]+[pi*i/20 for i in range(-9,10)]+[1.55]],0,1,n)
def panel(m,points,depth,b=.6):
 shell(m,[list(points),[plus(p,depth) for p in points]],b,False)
def plate(m,pts,y,h,b=.65):
 panel(m,[(x,y(x,z) if callable(y) else y,z) for x,z in pts],(0,-h,0),b)
def side(m,pts,x,h,b=.65):
 panel(m,[(x(y,z) if callable(x) else x,y,z) for y,z in pts],(-h,0,0),b)
def box(m,p,dim,b=.5,rot=(0,0,0)):
 from mathutils import Euler
 mat=Euler(tuple(map(radians,rot))).to_matrix()
 w,d,h=[v*.5 for v in dim]
 shell(m,[[V(p)+mat@V((i*w,j*d,k*h)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [-1,1]],b,False)
def beam(m,p,q,w,d,b=.4,normal=F):
 t=(V(q)-V(p)).normalized();u=t.cross(V(normal)).normalized()*w*.5;v=t.cross(u).normalized()*d*.5
 shell(m,[[V(k)+u*i+v*j for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in (p,q)],b,False)
def seam(m,ps,r=.35):
 for a,c in zip(ps,ps[1:]):rod(m,a,c,r,.03,10)
def ram(p,q,r):
 n=V(q)-V(p)
 def a(t):return V(p)+n*t
 rod(T,p,q,r*.6);rod(S,a(.03),a(.63),r)
 for t,h,m in [(.04,.11,K),(.155,.38,G),(.55,.05,B),(.6,.06,T),(.86,.11,S),(.95,.05,K)]:rod(m,a(t),a(t+h),1.09*r)
def bolt(p,n,r=1):
 disk(K,p,n,r,.35,.09,16);disk(T,step(p,n,.19),n,r*.75,.3,.07,12);disk(N,step(p,n,.35),n,r*.37,.07,.01,6)
def hub(p,n,r,lit=False,m=T):
 for k,h,t,c in [(1,.25,0,K),(.939,.2,.155,m),(.83,.11,.273,S),(.79,.095,.32,T),(.7,.07,.36,K if lit else S),(.61,.12,.375,A if lit else m),(.53,.095,.414,W if lit else T)]:
  disk(c,step(p,n,r*t),n,r*k,h*r,.035*r,40)
 u,v,w=frame(n)
 for i in range(16 if lit else 8):
  a=tau*i/(16 if lit else 8);l=u*cos(a)+v*sin(a);c=V(step(p,n,.39*r))
  rod(T if lit else K,c+l*r*.635,c+l*r*.78,.044*r,.02,8)
def arc(m,rows,lo,hi,h=2,b=.45,Ns=22):
 # shell sector with independently swept flanks
 rings=[]
 for row in rows:
  z,w,d,x,y,sl,tilt,off,edge=(tuple(row)+(0,)*6)[:9]
  ring=[]
  for j in range(Ns+1):
   a=radians(lo+off+(hi-lo+edge-off)*j/Ns);u=sin(a);v=cos(a)
   ring.append((x+w*u,y+d*v,z+sl*u+tilt*v))
  rings.append(ring)
 n=Ns+1;L=len(rows);vs=sum(rings,[]);fs=[]
 for j in range(L-1):
  for i in range(Ns):
   k=j*n+i;fs.append((k,k+1,k+1+n,k+n))
 # thicken around the perimeter
 for j,row in enumerate(rows):
  for p in rings[j]:vs.append((p[0]-(p[0]-row[3])*h/row[1],p[1]-(p[1]-row[4])*h/row[2],p[2]))
 l=n*L;fs += [tuple(i+l for i in reversed(f)) for f in fs]
 edge=list(range(n))+[i*n+n-1 for i in range(1,L)]+list(range(l-2,l-n-1,-1))+[i*n for i in range(L-2,0,-1)]
 for a,c in zip(edge,edge[1:]+edge[:1]):fs.append((a,a+l,c+l,c))
 mesh(m,vs,fs,b,True)
def both():
 global s,suffix
 for s,suffix in [(1,'.L'),(-1,'.R')]:yield s
def mid():
 global s,suffix
 s=1;suffix=''
mid()
base=joint('Root',(0,0,0),None,35)
hips=joint('Pelvis',(0,0,222),base,26)
lathe(D,[(201,16,19),(210,30,26),(228,44,31),(248,43,32)],1)
lathe(K,[(229,45,32),(243,50,34),(251,45,31)])
lathe(R,[(229,48,34,0,0,0,-9),(235,51,35,0,0,0,-8),(249,49,35,0,0,0,-5),(253,45,33,0,0,0,-4)],1.2)
plate(R,[(-23,233),(23,233),(16,213),(8,204),(-8,204),(-16,213)],lambda x,z:32+(z-225)*.38,9,1.25)
plate(D,[(-12,226),(12,226),(8,213),(-8,213)],34,4)
box(G,(0,35,223),(12,2,6));box(K,(0,36,224),(8,2,3))
for i in range(-2,3):box(T,(i*1.45,37,224),(.83,1,3),.15)
plate(G,[(-24,247),(24,247),(18,231),(-18,231)],38,6,1)
box(B,(0,38,233),(27,2,4))
for s in both():
 arc(G,[(244,50,37,0,0,0,-1),(249,50,37,0,0,0,-1)],21,124,3)
 arc(R,[(233,53,37,0,0,0,-13),(248,51,37,0,0,0,-7)],21,159,4,.7)
 for i in range(3):arc(D if i==0 else R,[(211+i*8,55-i*2,37,0,-1,-2,3),(221+i*8,50-i*2,35,0,-1,-2,3)],83,170,3)
mid()
torso=joint('Spine',(0,0,248),hips,62)
lathe(K,[(242,36,27),(266,44,33),(302,61,42),(326,66,40),(361,65,36),(379,47,28)],1)
lathe(R,[(245,34,29),(252,39,34),(264,43,38),(281,46,39),(294,44,38)],1.4)
arc(D,[(250,39,34,0,0),(266,43,38,0,0),(280,46,39,0,0)],-38,38,2)
arc(R,[(251,40,35,0,0),(265,44,39,0,0),(272,45,40,0,0)],-37,37,3)
arc(R,[(273,45,40,0,0),(283,44,40,0,0),(288,39,38,0,0)],-37,37,3)
lathe(D,[(280,43,35),(292,52,40),(306,61,44),(319,66,44)],1)
plate(T,[(-24,315),(24,315),(12,287),(-12,287)],45,9,1)
hub((0,46,306),F,11.4,True)
for s in both():
 for i in range(2):box(K,(24+i*1,34,260+6*i),(4,2,1.5),.3,(0,-14,-28))
 for i in range(3):
  a=(32+1.8*i,23,257+i*8);q=(46+3*i,0,270+i*8)
  ram(a,q,4);disk(G,a,F,4.4,3);disk(T,plus(a,(0,2,0)),F,3.4,1)
  seam(S,[(a[0]-2,25,a[2]-4),(a[0]+6,15,a[2]+1),(q[0]+1,-4,q[2]-2)],1)
 plate(R,[(12,287),(21,287),(34,303),(23,314),(16,309)],lambda x,z:47-x*.23,8)
 beam(T,(11,46,289),(15,46,311),3,3)
 for i in range(9):beam(T,(23+1.7*i,40-.72*i,305-i*1.15),(21+1.7*i,40-.72*i,301-i*1.15),1.35,4,.23)
 # Side thorax and shoulder girdle
 arc(D,[(292,56,40,0,0,-1,6),(310,71,46,0,0),(335,76,45,0,0),(361,72,43,0,0)],38,151,7,1)
 arc(G,[(294,67,45,0,0,-2,4),(305,73,47,0,0,0,4),(315,73,47,0,0,0,4)],49,129,5,1)
 box(G,(55,33,306),(10,7,21),1,(0,21,-33));box(B,(56,37,309),(6,3,10),.55,(0,21,-33))
 # back vents and lumbar panel
 for i in range(3):arc(R,[(247+i*12,45+3*i,34+i*3,0,0,0,6),(259+i*12,44+3*i,33+i*3,0,0,0,6)],108,180,3)
 for i in range(3):ram((29+i*4,-24+i*3,279),(34+i*5,-29+i*3,304),2.6)
mid()
plate(R,[(-19,282),(19,282),(27,265),(15,253),(-15,253),(-27,265)],-41,-10,2)
plate(R,[(-21,303),(21,303),(17,280),(0,275),(-17,280)],-42,-9,1)
plate(T,[(-12,287),(12,287),(9,278),(0,275),(-9,278)],-43,-2)
lathe(R,[(296,29,14,0,-24),(312,52,23,0,-23),(355,68,26,0,-23),(383,52,23,0,-22),(393,25,16,0,-19)],1.6)
for s in both():
 plate(R,[(16,308),(36,302),(62,313),(67,355),(46,380),(24,388)],lambda x,z:-55+.28*(x-20),-11,1.3)
 plate(G,[(14,320),(28,335),(29,371),(18,388),(4,390),(4,322)],-56,-9)
 for z in [332,361]:hub((21,-56,z),(0,-1,0),12,True)
 for i in range(3):box(K,(41,-50,342+i*6),(13,3,3),.55,(0,-14,15))
mid()
plate(K,[(-16,389),(16,389),(14,367),(8,313),(-8,313),(-14,367)],-58,-9,1)
for i in range(4):box(G,(0,-59,321+13*i),(13+2*i,7,12),1)
box(G,(0,-54,385),(26,15,10),1.6)
# Cockpit. The secondary shell is suspended inside the two clavicle hinges.
active=torso
plate(S,[(-36,375),(36,375),(52,340),(20,313),(-20,313),(-52,340)],35,12,2)
for s in both():
 for i in range(3):
  seam(T,[(18+4*i,28,383),(24+4*i,30,379),(28+4*i,34,360),(39+4*i,36,351),(40+4*i,32,337)],1.5)
 beam(T,(3,46,326),(31,46,355),7,6)
 beam(G,(5,50,327),(32,50,353),2.8,2.5)
 ram((26,46,327),(47,42,346),2.7)
 for i in range(3):box(K,(20+i*4,46,329+i*4),(2,2,4))
mid()
lathe(D,[(329,12,10,0,32),(346,26,15,0,31),(357,24,12,0,31),(363,11,11,0,31)],1)
plate(T,[(-21,355),(-10,354),(0,349),(10,354),(21,355),(12,342),(0,337),(-12,342)],48,4,.5)
hub((0,47,344),F,5.5,True)
disk(S,(0,35,362),Z,10,12)
for z in [359,362,365]: disk(T,(0,35,z),Z,10,1)
for s in both():
 plate(R,[(8,355),(13,365),(20,365),(30,355),(24,347)],43,9)
 plate(T,[(9,361),(12,364),(24,356),(20,354)],45,5)
 beam(S,(8,49,324),(38,47,352),10,4)
 ram((15,45,322),(43,44,344),2.2)
 bolt((15,49,322),F,2)
mid()
pilot=joint('Mark 43',(0,35,362),torso,17)
lathe(R,[(364,6,7,0,34),(370,10,10,0,33),(382,11,11,0,32),(389,10,10,0,32),(393,7,8,0,32),(394,3,5,0,32)],.55)
for s in both():
 disk(D,(10,32,379),X,5,2)
 def pilotmask(x,z):return 47-.032*x*x-.014*(z-380)**2
 plate(G,[(0,366),(4,366),(8,372),(8,376),(10,378),(10,387),(6,391),(3,386),(0,386)],pilotmask,3,.35)
 for mat,k in [(N,1),(W,1.6)]:
  plate(mat,[(1,379),(8,380.3),(7.3,378),(2,377.6)],lambda x,z:pilotmask(x,z)+k,1,.16)
 plate(G,[(0,367),(4,367),(5,369),(0,369)],46,2,.2)
 seam(D,[(0,46,370),(4,45.3,370),(6,44.75,369)],.21)
mid()
# High-domed outer helmet and fitted segmented face shield
dome=joint('Canopy',(0,1,391),torso,18)
lathe(D,[(353,14,7,0,51),(361,22,9,0,51),(378,29.5,11,0,50),(391,28,11,0,47),(398,25,12,0,42),(403,21,13,0,34),(408,14,11,0,30),(409,8,8,0,30)],.65,1)
# open-backed horseshoe shell; crown above pilot
arc(R,[(355,20,24,0,32),(367,27,29,0,32),(383,31,31,0,31),(395,28,30,0,30),(403,22,24,0,30),(408,14,16,0,30),(410,5,6,0,30)],48,312,3,.6,48)
lathe(R,[(395,26,28,0,30),(401,24,26,0,30),(407,17,19,0,30),(410,9,10,0,30),(410.6,3,4,0,30)],.4,1)
def face(x,z):return 67-.016*x*x-.011*(z-380)**2
def skin(m,p,f,h,b=.34,n=7):
 # tessellate pairs of transverse profile edges, with curvature in both axes
 verts=[];fs=[]
 for z,a,c in p:
  for i in range(n+1):
   x=a+(c-a)*i/n;verts.append((x,f(x,z),z))
 l=len(verts);w=n+1
 for j in range(len(p)-1):
  for i in range(n):
   k=j*w+i;fs.append((k,k+1,k+w+1,k+w))
 verts+=[(x,y-h,z) for x,y,z in verts];fs+=[tuple(i+l for i in reversed(q)) for q in fs]
 edge=list(range(w))+[i*w+n for i in range(1,len(p))]+list(range(l-2,l-w-1,-1))+[i*w for i in range(len(p)-2,0,-1)]
 for a,c in zip(edge,edge[1:]+edge[:1]):fs.append((a,c,c+l,a+l))
 mesh(m,verts,fs,b,True)
skin(G,[(358,-9,9),(362,-14,14),(367,-19,19),(374,-22,22),(379,-24,24),(385,-23,23),(394,-22,22),(398,-19,19),(400,-14,14)],face,6,.55,32)
skin(R,[(351,-7,7),(353,-14,14),(359,-17,17),(362,-16,16)],lambda x,z:face(x,z)-.9,6,.6,16)
skin(R,[(391,-2.7,2.7),(396,-4,4),(401,-8,8),(405,-9,9),(409,-8,8),(410,-6,6)],lambda x,z:face(x,z)+.6-max(z-400,0)**1.5*.53,6,.4,16)
for s in both():
 disk(K,(27,31,377),X,10,5);disk(R,(30,31,377),X,9,3)
 disk(B,(31,31,377),X,5,2)
 plate(R,[(19,397),(24,395),(29,386),(30,374),(26,368),(21,373),(25,382)],lambda x,z:face(x,z)-.7,9)
 def line(m,p,r,off=.35):seam(m,[(x,face(x,z)+off,z) for x,z in p],r)
 line(T,[(8,400),(14,400),(19,398),(22,395),(23,385),(25,382),(24,378)],1)
 line(B,[(16,398),(16,389),(17,384),(19,381)],.28)
 line(B,[(0,379),(3,379),(5,375)],.21)
 line(K,[(4,375),(9,375.6),(15,377.5),(20,381)],.85,.6)
 line(W,[(5.4,375.2),(10,376),(15.2,377.8),(18.4,380)],.39,1.2)
 line(B,[(22,373),(18,366),(12,362),(10,359),(0,359)],.37)
 line(K,[(24,373),(20,366),(14,362),(12,359)],.46)
 plate(G,[(14,360),(22,366),(26,373),(25,366),(21,361),(16,358)],lambda x,z:face(x,z)+1,5)
 box(T,(12,56,357),(1.2,5,5),.3,(0,20,0))
 line(D,[(0,359),(9,359),(12,362),(18,365)],.55,1)
 line(B,[(12,362),(15,367),(23,373)],.28,1)
 line(B,[(3,391),(5,396),(8,401)],.38,.6)
 ram((26,12,376),(24,10,395),2.9)
# Thoracic shutters
for s in both():
 collar=joint('Clavicle hatch',(44,-6,382),torso)
 def cfront(x,z):return 56-.25*(x-31)-.39*(z-356)
 plate(R,[(29,355),(33,377),(34,387),(57,385),(67,380),(73,365),(71,351),(57,354),(54,357),(45,357),(42,355)],cfront,22,1.15)
 plate(D,[(31,383),(34,400),(54,396),(64,388),(65,377),(48,382)],lambda x,z:34-(x-31)*.35,38,1)
 box(G,(59,22,387),(10,22,17),1,(4,12,-10))
 box(B,(58,33,386),(2,2,13),.35,(4,12,-10))
 seam(D,[(x,cfront(x,z)+.1,z) for x,z in [(32,357),(36,376),(37,386)]],.44)
 for x in (38,54):
  y=cfront(x,356)+3.4
  beam(B,(x,y-3,362),(x,y+6,340),9,5,.85)
  beam(G,(x,y,361),(x,y+11,341),8,5,.95)
  beam(B,(x,y+3,360),(x,y+8,353),3,3)
  rod(T,(x-1,y+6,357),(x+1,y+6,357),1.1)
  bolt((x,y+10,347),F,1.12)
  rod(B,(x-3,y+11,341),(x+3,y+11,341),1)
 door=joint('Breastplate',(68,19,328),torso,22)
 def pf(x,z):return 60-.0039*(x-9)**2+.08*(z-337)
 outline=[(3,315),(4,330),(21,349),(29,354),(44,354),(65,350),(73,344),(71,323),(65,315),(29,303),(21,308),(11,313)]
 plate(D,outline,lambda x,z:pf(x,z)-3,8,1.5)
 # compound curvature by hand-spaced longitude bands
 pts=[(3,315,330),(6,315,333),(13,312,341),(23,307,351),(29,303,354),(37,306,354),(46,309,354),(55,312,353),(65,315,351),(71,319,350),(73,325,345)]
 rings=[]
 for x,z1,z2 in pts:
  rings.append([(x,pf(x,z)+d,z) for z,d in [(z1,-7),(z1,0),(z1*.68+z2*.32,.7),(z1*.3+z2*.7,.6),(z2,0),(z2,-7)]])
 shell(R,rings,1.05)
 seam(D,[(x,pf(x,z)+.65,z) for x,z in [(45,309),(45,313),(54,316),(63,320),(71,324)]],.35)
 beam(D,(5,61,319),(6,61,332),6,3)
 seam(G,[(7,63,317),(6,63,327),(5,63,329),(1,63,329)],1.16)
 box(T,(4,61.5,331),(6,3,2),.42)
 box(G,(7,63,317),(5,3,3),.6)
 beam(T,(2,56,331),(24,53,354),4,5)
 beam(G,(1.6,58,332),(22,56,352),3.4,4)
 rod(T,(69,24,324),(69,24,342),3)
 for x in [38,54]:
  box(D,(x,pf(x,346),346),(9.6,2,16),.6,(0,0,-13))
  box(R,(x,pf(x,346)+1,346),(8.6,2,15),.6,(0,0,-13))
# Upper limbs
for s in both():
 upper=joint('Shoulder',(93,0,349),torso,26)
 rod(S,(61,0,349),(108,0,349),24)
 for i,m in enumerate([K,T,G,B,G,K]):disk(m,(68+4*i,0,349),X,27-i*.45,3.9)
 orb(K,(101,0,348),(29,30,29))
 lathe(D,[(297,21,22,119,-6,-7),(325,27,26,110,-2,-8),(342,26,27,106,0,-9)],.8)
 for z,m,r,h in [(307,T,24,9),(315,K,24,4),(324,R,26,12),(332,B,26,4),(335,G,26,3)]:
  disk(m,(112-(z-315)*.33,-3,z),(-.33,.08,1),r,h,.6)
 for i in range(3):ram((95+6*i,16+i,303),(88+6*i,17+i,334),2.3)
 disk(S,(121,-5,290),X,20,40,1)
 for i in [-1,1]:hub((121+20*i,-5,290),(i,0,0),12,False,B)
 for i in range(5):
  rod(T,(110+i*5,11,283),(106+i*5,12,306),1.65)
 # Sloped floating shoulder armor, split face and inset plate
 cap=joint('Pauldron',(83,-1,366),upper,18)
 lathe(D,[(332,28,34,112,0,-17),(351,33,39,107,0,-16),(369,29,34,102,0,-14),(385,18,25,96,0,-9),(391,9,18,94,0,-6)],1.25,.84)
 arc(R,[(333,31,37,113,0,-17,3),(352,34,41,107,0,-17,2),(371,31,36,102,0,-14),(386,20,27,96,0,-9),(393,9,19,94,0,-6)],-57,230,4,1.05,42)
 def shoulder(x,z):return 43-.008*(x-104)**2-.004*(z-349)**2
 plate(D,[(74,362),(86,395),(94,399),(119,383),(137,360),(141,344),(133,346),(115,352),(92,349)],shoulder,15,1.6)
 plate(R,[(76,363),(87,394),(94,398),(117,383),(132,368),(135,359),(112,365),(95,361)],lambda x,z:shoulder(x,z)+1.7,10,1.15)
 plate(H,[(84,363),(94,373),(116,370),(138,356),(141,342),(121,352),(102,354),(92,352)],lambda x,z:shoulder(x,z)+2.1,9,.95)
 seam(B,[(x,shoulder(x,z)+2.75,z) for x,z in [(93,360),(111,362),(124,358),(137,350)]],.65)
 plate(R,[(76,369),(87,396),(96,400),(102,396),(96,386),(90,366),(83,359)],lambda x,z:shoulder(x,z)+4,38,1.3)
 for i in range(3):box(D,(102+i*5,shoulder(102+i*5,380)+2,381-3*i),(4,1,1.2),.24,(0,28,0))
 # rear vane
 plate(R,[(80,369),(92,394),(108,383),(133,356),(140,337),(100,358)],lambda x,z:-shoulder(x,z),-13,1.2)
 # Forearm follows an oblique axis with the gold scabbard outboard
 lower=joint('Elbow',(121,-5,290),upper,21)
 def fp(x,y,z):
  t=(z-223)/67
  return (147+x-26*t,21+y-26*t,z+.39*x+.39*y)
 def point(p):return fp(*p)
 def axis(a):return tuple(V(fp(*a))-V(fp(0,0,0)))
 def fd(m,x,y,z,r,h):disk(m,fp(x,y,z),axis(Z),r,h,.5,40)
 lathe(D,[(222,18,18),(234,22,23),(258,28,28),(274,28,28),(282,24,25)],.75,.98,48,fp)
 for z,r,h,m in [(218,16,8,S),(221,19,4,B),(224,20,3,G),(228,20,4,T),(279,26,6,K),(282,25,4,B)]:fd(m,0,0,z,r,h)
 lathe(R,[(229,21,21),(235,24,24),(265,29,29),(276,28,28)],.95,1,48,fp)
 for i in range(4):
  z=236+i*8;r=24+i*1.32
  panel(D,[fp(x,r+1-abs(x)*.19,z+j) for x,j in [(-15,2),(-12,-2),(0,-3),(9,-3),(12,-1),(10,3),(-10,3)]],(0,-4,0),.48)
 for y in [-13,13]:
  beam(R,fp(-15,y,232),fp(-21,y,267),8,10,.9)
  rod(S,fp(16,y,225),fp(23,y,276),2.7)
  ram(fp(20,y,222),fp(28,y,272),2.2)
 for i in range(3):rod(T,fp(21,i*5-5,228),fp(25,i*5-5,214),2.35)
 # nested slides
 for i in range(2):beam(S if i==0 else B,fp(24+i*4,0,219),fp(30+i*4,0,271),26-3*i,6,.9,X)
 guard=joint('Slide',fp(30,0,273),lower,18)
 def shield(m,pts,x,h,b):
  panel(m,[fp(x-abs(y)*.26,y,z) for y,z in pts],(-h,0,0),b)
 shield(B,[(-23,273),(-21,215),(-14,208),(17,208),(23,220),(23,268),(13,281),(-12,281)],35,7,1)
 shield(G,[(-23,268),(-21,216),(-15,209),(16,209),(22,217),(23,267),(13,279),(-13,279)],37,6,1)
 shield(G,[(-17,268),(-14,243),(-10,239),(11,239),(17,247),(17,267),(10,277),(-10,277)],39,4,.85)
 shield(B,[(-10,237),(-8,219),(9,219),(10,237)],38,3,.6)
 for y in [-1,1]:
  beam(G,fp(34,18*y,212),fp(34,18*y,227),4,5,.6,X)
  rod(T,fp(32,20*y,234),fp(32,20*y,255),1.15)
  bolt(fp(36,13*y,233),X,1.35)
 hub(fp(39,0,257),X,5,False,T)
 # Wrist gimbal and palm
 hand=joint('Wrist',(147,23,212),lower,13)
 orb(T,(147,23,212),(14,14,15))
 disk(K,(147,23,209),Z,16,6);disk(G,(147,23,207),Z,16,3)
 lathe(R,[(183,11,17,146,25),(190,14,21,147,25),(201,13,19,147,24),(207,11,14,147,23)],.9,.62)
 side(D,[(6,189),(8,203),(17,207),(36,205),(46,199),(46,189),(35,184),(17,184)],161,7)
 side(R,[(10,190),(13,202),(24,206),(40,202),(44,194),(39,187),(20,187)],162,5,.9)
 hub((134,25,195),(-1,0,0),11,True)
 for i in range(4):
  y=40-10*i;z=186-max(0,2-i);x=147
  box(D,(156,y,188),(13,9.5,10),1.8)
  finger=joint('Finger '+str(i+1),(x,y,z),hand,8)
  disk(S,(x,y,z),F,6.5,9)
  for dy in [-3,0,3]:disk(T,(x,y+dy,z),F,6.7,1.1)
  beam(R,(x,y,z-2),(x-3,y,z-14+i*.65),12,9.3,1.9)
  box(H,(x+4,y,z-8),(4,8,9),1,(0,12,0))
  z-=13-i*.65;x-=3
  digit=joint('Tip '+str(i+1),(x,y,z),finger,6)
  disk(T,(x,y,z),F,5.25,8.7)
  beam(R,(x+1,y,z),(x-10,y,z-7),10,9,1.8)
  disk(S,(x-10,y,z-7),F,4.5,8)
  beam(D,(x-9,y,z-7),(x-18,y,z-4),9,8.8,1.8)
  box(R,(x-16,y,z-6),(8,8,7),1.55,(0,18,0))
 thumb=joint('Thumb',(140,41,199),hand,9)
 orb(K,(139,41,199),(7,7,7))
 beam(R,(141,41,201),(129,47,194),14,13,2)
 disk(T,(129,47,193),F,6,10)
 beam(G,(130,47,194),(126,46,188),12,11,1)
 beam(D,(126,46,189),(124,40,179),11,11,1.8)
# Pelvic ball, quadriceps sleeves and heel trunnions
for s in both():
 thigh=joint('Hip',(43,0,225),hips,23)
 orb(K,(45,0,220),(25,26,25))
 lathe(D,[(157,24,26,63,5,4),(177,32,31,59,2,5),(208,30,30,50,0,5),(222,22,23,47,0,4)],1)
 lathe(R,[(174,33,34,60,3,4),(183,34,35,58,2,4),(213,31,32,49,0,4),(221,26,25,46,0,4)],.95,.82)
 arc(D,[(177,35,36,60,3,4),(211,31,34,50,0,4),(222,25,28,46,0,4)],-66,-22,3)
 arc(R,[(170,34,36,61,4,4),(181,35,37,58,3,4),(215,31,34,49,0,4),(222,26,30,46,0,4)],-20,32,4,.85)
 arc(D,[(167,34,35,62,5,4),(171,34,36,61,4,4)],-44,110,3,.42)
 for z in (188,205):
  x=60-.295*(z-174);y=41-.15*(z-174)
  box(G,(x,y,z),(24,5,7),.9,(9,-6,-4))
  box(T,(x-3,y+2.5,z),(15,2,3.4),.47,(9,-6,-4))
  for j in [-1,1]:bolt((x+9*j,y+2.6,z+j),F,.88)
 # Outer thigh pod with exposed rails
 for i in range(3):
  x=72+3*i;y=32-2*i
  rod(S,(x,y,170+i),(x-13,y-3,217+i),2.2)
  ram((x,y+1.6,178+i),(x-13,y-1.4,223+i),1.28)
 def tx(y,z):return 95-.277*(z-175)-.011*y*y
 side(B,[(28,170),(25,208),(13,220),(-15,221),(-28,201),(-30,172),(-18,161),(17,163)],tx,12,1.4)
 side(G,[(26,168),(24,208),(14,218),(-14,218),(-25,201),(-25,172),(-15,164),(16,164)],lambda y,z:tx(y,z)+2,6,1.3)
 side(B,[(14,179),(12,209),(-7,212),(-12,194),(-8,177),(7,175)],lambda y,z:tx(y,z)+3,4)
 side(G,[(12,180),(10,208),(-6,211),(-10,194),(-7,178),(5,177)],lambda y,z:tx(y,z)+3.6,4)
 hub((95,1,183),(1,0,.28),7.5,False,T)
 for i in range(3):
  z=182+10*i;box(S,(tx(-20,z)+2,-20,z),(4,8,6),.7,(0,-15,0))
  box(T,(tx(-20,z)+4,-20,z),(2,6,4),.4,(0,-15,0))
 for i in range(3):
  arc(R,[(166+i*10,32,34,62-2*i,3,4),(175+i*10,31,33,60-2*i,2,4)],122,220,4,.68)
 # rear hydraulic tendons on thigh
 for i in range(4):
  x=49+i*7
  ram((x,-21,138),(x-7,-30,188),3.45)
  rod(T,(x,-22,146),(x-3,-26,165),2.64)
 for i in range(7):
  x=46+i*5
  beam(B if i in (0,6) else G,(x,26,151),(x-3,30,172),4.6,7,.44)
  box(S,(x,30,162),(4.7,3,2),.26)
 disk(K,(64,4,146),X,23,48,1)
 # patella on its own half-angle follower
 knee=joint('Knee',(65,4,144),thigh,21)
 disk(T,(65,4,144),X,19,56,1)
 for a in [-1,1]:hub((65+28*a,4,144),(a,0,0),10.8,False,T)
 lathe(D,[(82,23,24,69,0),(110,30,31,67,2),(130,28,29,66,4),(140,20,22,65,4)],1.2)
 lathe(R,[(70,22,23,70,-3),(80,26,25,69,-2),(98,32,31,68,0),(114,33,34,67,2),(127,30,32,66,4),(135,27,27,66,4)],1.15)
 arc(R,[(83,28,28,68,-1,0,-2),(100,34,33,68,0,0,-1),(117,34,35,67,2,0,-2),(132,30,32,66,4,0,-4)],-61,66,3,.92)
 arc(D,[(71,23,24,70,-3),(82,28,28,68,-1)],-118,126,2)
 arc(R,[(65,25,26,70,-3),(70,25,26,70,-3),(80,28.5,29,69,-1)],-100,130,4)
 for i in range(4):disk(S if i%2 else K,(70,-2,61+3*i),Z,22.6,3.1)
 for i in [-1,1]:
  beam(T,(67+21*i,29,127),(67+25*i,25,114),3,3)
  bolt((67+26*i,24,114),F,1.15)
  box(K,(67+25*i,-17,114),(8,11,17),1.7,(15,0,32*i))
 # shin reactor socket
 plate(B,[(54,131),(79,131),(77,113),(73,106),(61,106),(56,113)],39,7,1.3)
 plate(S,[(55,130),(78,130),(75,115),(71,109),(63,109),(58,115)],40,7,1)
 for i in range(4):box(K,(66.5,41,112+i*3),(7+2*i,3,1.6),.32)
 hub((68,-31,112),(0,-1,0),10,False,G)
 for i in range(2):arc(D,[(67+i*12,26,28,70,-2),(78+i*12,28,30,69,-1)],113,227,4)
 for i in range(4):rod(T,(59+i*7,-21,35),(59+i*7,-21,70),2.6)
 side(R,[(-24,84),(-34,83),(-38,54),(-27,51),(-16,59)],93,10,1.2)
 for i in range(4):box(D,(93,-30,58+6*i),(4,13,2),.5)
 pat=joint('Kneecap',(65,4,144),thigh,16)
 arc(R,[(129,32,38,65,4,0,-3),(137,34,41,65,4),(149,33,39,65,4),(159,30,35,65,4,0,-5)],-89,89,5,1,36)
 arc(H,[(143,34,42,65,4,0,-2),(157,32,41,65,4,0,-6),(163,29,35,65,4,0,-6)],-58,58,3,1)
 hub((65,46,139),F,12.6,True)
 for i in [-1,1]:
  beam(D,(65+11*i,43,146),(65+25*i,32,150),2,2)
  bolt((65+24*i,33,146),F)
 # rockers, heel, instep
 ankle=joint('Ankle',(70,0,47),knee,16)
 disk(S,(70,0,45),X,19,53)
 for i in [-1,1]:hub((70+i*26,0,45),(i,0,0),13.6,False,G)
 lathe(D,[(13,33,43,70,3),(25,34,42,70,4),(42,29,34,70,5),(54,23,24,70,1)],1.2,.71)
 lathe(R,[(18,31,36,70,17),(28,31,34,70,16),(43,26,26,70,12),(59,21,16,70,7)],1,.79)
 for i in [-1,1]:
  box(S,(70+18*i,-24,7),(29,31,14),2.3)
  box(R,(70+18*i,-26,16),(28,29,13),2)
  box(T,(70+18*i,-41,9),(27,5,14),1.4)
  for j in [-1,1]:box(N,(70+18*i+6*j,-43.5,8),(4,2,3),.4)
  ram((70+25*i,-22,21),(70+21*i,-11,51),3.6)
 for i in range(3):box(K,(70,-4+i*9,6),(57,8,12),1)
 for i in range(2):
  arc(R,[(26+i*12,32-i*2,37-i*6,70,14-i*3,0,-4),(39+i*12,29-i*4,33-i*8,70,12-i*4,0,-4)],-63,63,4,.8)
  box(G,(70,46-i*11,31+i*12),(12,4,5),.75,(28,0,0))
 side(B,[(-14,51),(-7,59),(4,60),(17,50),(50,23),(48,8),(30,8),(-4,28),(-14,37)],100,8,2)
 side(G,[(-12,50),(-5,58),(4,58),(14,49),(48,23),(46,10),(32,10),(-4,30),(-12,37)],102,5,1.3)
 hub((102,0,45),X,10,False,G)
 beam(B,(102,10,42),(102,41,18),5,2,.65,X)
 for i in range(13):rod(B,(103,13+2*i,46-i*1.54),(103,15+2*i,48-i*1.54),.68,.18)
 for i in range(3):bolt((104,15+10*i,38-i*7.8),X,1.55)
 rod(S,(41,35,13),(99,35,13),6)
 # ball of foot and split toe bumper
 toe=joint('Toe',(70,35,12),ankle,11)
 lathe(K,[(0,34,25,70,47),(7,37,26,70,47),(11,37,26,70,47)],1.1,.59)
 lathe(R,[(10,35,25,70,47),(21,33,24,70,47),(28,26,20,70,45),(34,18,12,70,41)],1,.69)
 arc(T,[(2,38,28,70,47),(13,38,28,70,47),(17,37,27,70,47)],-108,108,5,.87)
 arc(H,[(16,29,26,70,47),(21,28,25,70,47),(27,25,22,70,44),(30,18,19,70,44)],-59,59,4)
 for i in range(-6,7):
  a=radians(14*i)
  box(N,(70+37.3*sin(a),47+27.6*cos(a),3.5),(3,3,6),.4,(0,0,-14*i))
 for i in [-1,1]:
  box(T,(70+i*27,64,11),(16,6,16),1.25,(0,0,-42*i))
  for j in [-1,1]:bolt((70+27*i+4*j,67-3*i*j,13),(.62*i,.7,0),1)
mid()
arm=bpy.data.armatures.new('XLIV  /  FK')
rig=bpy.data.objects.new('HULKBUSTER   |   Pose controls',arm);rigs.objects.link(rig);rig.show_in_front=True
bpy.context.view_layer.objects.active=rig;rig.select_set(True);arm.display_type='STICK'
bpy.ops.object.mode_set(mode='EDIT')
for name,(p,parent,length) in joints.items():
 eb=arm.edit_bones.new(name);eb.head=p;eb.tail=p+V((0,0,U*length))
 if parent:eb.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
for key,(vs,fs) in buffers.items():
 n,m,b,sm=key
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 for f in bm.faces:f.smooth=True
 for edge in bm.edges:edge.smooth=sm and edge.calc_face_angle(0)<.65
 bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(n+'   /   '+m.name[4:],me);body.objects.link(o);me.materials.append(m)
 if b:
  mod=o.modifiers.new('Edge breaks','BEVEL');mod.width=b*U;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.48;mod.harden_normals=True
  mod=o.modifiers.new('Surface normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 o.parent=rig;o.parent_type='BONE';o.parent_bone=n
 bone=arm.bones[n];mat=bone.matrix_local.copy();mat.translation=bone.tail_local;o.matrix_parent_inverse=mat.inverted()
for pb in rig.pose.bones:pb.rotation_mode='XYZ'
def control(n):
 rig[n]=0.0;rig.id_properties_ui(n).update(min=0.,max=1.,soft_min=0.,soft_max=1.)
def drive(n,prop,mode,k,value,st=0,en=1):
 dr=rig.pose.bones[n].driver_add(mode,k).driver;v=dr.variables.new();v.name='u';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+prop+'"]'
 dr.expression=f'{value}*min(1,max(0,(u-{st})/{en-st}))'
def hinge(n,prop,k,deg,st=0,en=1):drive(n,prop,'rotation_euler',k,radians(deg),st,en)
control('Cockpit')
hinge('Canopy','Cockpit',0,-92,.17,1)
for s in both():
 hinge('Clavicle hatch'+suffix,'Cockpit',0,-54,0,.49)
 hinge('Breastplate'+suffix,'Cockpit',1,48*s,.32,1)
 dr=rig.pose.bones['Kneecap'+suffix].driver_add('rotation_euler',0).driver
 v=dr.variables.new();v.name='angle';v.type='TRANSFORMS';t=v.targets[0];t.id=rig;t.bone_target='Knee'+suffix;t.transform_space='LOCAL_SPACE';t.transform_type='ROT_X';dr.expression='angle*0.48'
 control('Fist'+suffix)
 control('Guard'+suffix)
 for i in range(4):
  hinge('Finger '+str(i+1)+suffix,'Fist'+suffix,2,-s*31)
  hinge('Tip '+str(i+1)+suffix,'Fist'+suffix,2,-s*32)
 hinge('Thumb'+suffix,'Fist'+suffix,0,-23)
 for k,val in enumerate((-2*s,27,11)):drive('Slide'+suffix,'Guard'+suffix,'location',k,val*U)
mid()
# Studio
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=4;sc.cycles.sample_clamp_indirect=6
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Softbox');sc.world.use_nodes=True
nt=sc.world.node_tree;bg=nt.nodes.get('Background');bg.inputs[1].default_value=.47
tex=nt.nodes.new('ShaderNodeTexEnvironment')
tex.image=bpy.data.images.load(os.path.join(bpy.utils.system_resource('DATAFILES'),'studiolights','world','studio.exr'));tex.image.pack()
nt.links.new(tex.outputs[0],bg.inputs[0])
def aim(o,at):o.rotation_euler=(V(at)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,p,power,color,w,h,target=(0,0,2)):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color
 o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=p;aim(o,target)
light('Chimera',(-4,-4,6.8),650,(1,.87,.74),3.4,4)
light('Edge',(3,1.5,5.5),900,(.77,.86,1),1.4,4.6)
light('Strip',(4,-3,3.4),330,(1,.94,.88),.74,4)
light('Crown',(-2,2,6),750,(1,.87,.69),3,2)
light('Fill',(-2,-5,1.5),160,(.76,.86,1),3,2)
ground=finish('Carbon paper',(.046,.057,.077),.1,.44)
me=bpy.data.meshes.new('Infinity');me.from_pydata([(-200,-200,-.005),(200,-200,-.005),(200,200,-.005),(-200,200,-.005)],[],[(0,1,2,3)])
floor=bpy.data.objects.new('Infinity',me);stage.objects.link(floor);me.materials.append(ground)
def camera(name,p,target,lens):
 d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=500
 o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=p;aim(o,target);return o
cams={'hero':camera('01 | Hero',(5.2,-11.6,4.6),(0,0,2.03),91),'open':camera('02 | Cockpit',(1.2,-6.5,4.8),(0,.0,3.72),82),'front':camera('03 | Elevation',(0,-13,2.05),(0,0,2.05),98),'back':camera('04 | Reverse',(-5,11,4.5),(0,0,2.03),88),'close':camera('05 | Helmet',(1.55,-5,4.4),(0,0,3.46),83)}
sc.camera=cams['hero'];sc.render.resolution_x=1500;sc.render.resolution_y=1650;sc.render.resolution_percentage=100;sc.cycles.samples=48
for o in stage.objects:o.hide_set(True)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.overlay.show_overlays=False;space.shading.color_type='MATERIAL';space.shading.type='SOLID';space.shading.light='STUDIO';space.shading.studio_light='paint.sl';space.region_3d.view_distance=7.6;space.region_3d.view_location=(0,0,2.05);space.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
bpy.context.preferences.filepaths.save_version=0
if 'save' in args:bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Hulkbuster.blend'),compress=True)
print('Bodies:',len(body.objects),'Controls:',len(joints),flush=True)
for arg in args:
 if arg not in cams:continue
 rig['Cockpit']=1. if arg=='open' else 0.;rig.update_tag();bpy.context.view_layer.update()
 sc.camera=cams[arg];w=1500 if 'studio' in args else 650
 sc.render.resolution_x=w;sc.render.resolution_y=int(w*(.86 if arg in ['open','close'] else 1.1));sc.cycles.samples=32 if 'studio' in args else 5
 sc.render.filepath=os.path.join(folder,arg+'.png');bpy.ops.render.render(write_still=True)
