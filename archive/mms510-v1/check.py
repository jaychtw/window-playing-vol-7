import bpy as b,numpy as np,math,sys
D=b.data.objects;s=b.context.scene
assert all(tuple(o.scale)==(1,1,1) for o in D)
jh=next(c for c in b.data.collections if c.name.startswith('09 '));
for obj in jh.objects:obj.hide_viewport=False
b.context.view_layer.update()
objs=[o for o in D if o.type=='MESH']
geo={}
for o in objs:
 v=np.array([list(x.co) for x in o.data.vertices])*1000
 e=np.array([x.vertices[:] for x in o.data.edges]);e=v[e[:,1]]-v[e[:,0]]
 geo[o]=v,np.array([list(x.normal) for x in o.data.polygons]),e
cache={};bad={}
def sat(a,u,d,h):
 x,n,e=geo[a];y,m,f=geo[d]
 r=u[:3,:3].T@h[:3,:3];t=u[:3,:3].T@(h[:3,3]-u[:3,3])*1000
 key=a,d,r.round(5).tobytes(),t.round(4).tobytes()
 if key in cache:return cache[key]
 y=y@r.T+t
 def sep(k):
  X=x@k.T;Y=y@k.T
  return np.any((X.max(0)<=Y.min(0)+1e-5)|(Y.max(0)<=X.min(0)+1e-5))
 ok=sep(n) or sep(m@r.T)
 if not ok:
  axes=np.cross(e[:,None,:],f@r.T).reshape(-1,3);lens=np.linalg.norm(axes,axis=1);sel=lens>1e-6
  ok=sep(axes[sel]/lens[sel,None])
 cache[key]=ok;return ok
def sample(label):
 M=np.array([o.matrix_world for o in group]);P=(V@M[:,:3,:3].transpose(0,2,1))+M[:,None,:3,3]*1000
 low=P.min(1);high=P.max(1)
 overlap=np.ones((len(group),len(group)),dtype=bool)
 for k in range(3):overlap&=low[:,k,None]<high[None,:,k]-1e-5
 for i,j in zip(*np.where(np.triu(overlap&overlap.T,1))):
  a,d=group[i],group[j]
  if not sat(a,M[i],d,M[j]):bad.setdefault((a.name,d.name),[]).append(label)
def report():
 for pair,poses in bad.items():print('HIT',*pair,poses[0],poses[-1],len(poses))
 print('Failing pairs:',len(bad))
quick='quick' in sys.argv
for swap in [False,True]:
 group=[o for o in objs if (o.name not in jh.objects if not swap else o not in D['ARM_UPPER_L'].children_recursive)]
 V=np.array([np.resize(geo[o][0],(max(len(geo[x][0]) for x in group),3)) for o in group])
 mode='JH' if swap else 'STD'
 for i in range(0,801,20 if quick else 1):s.frame_set(1+i//4,subframe=(i%4)/4);sample(mode+str(1+i/4))
 print(mode,"reveal checked",41 if quick else 801,"samples")
 for phase in ([1,51] if swap else [1]):
  s.frame_set(1)
  if phase==51:
   D["JH_PISTON_EXTEND"].location.z-=.060
   b.context.view_layer.update()
  if swap:
   verts=[(o.matrix_world @ v.co).z for o in jh.objects if o.type=="MESH" for v in o.data.vertices]
   print("JH axial length",round(max(verts)-min(verts),5));assert abs(max(verts)-min(verts)-(.35 if phase==1 else .41))<1e-5
  for tag,rng,parts in [('pitch',range(-30,31,5 if quick else 1),['LEG_UPPER_L','LEG_UPPER_R']),('swing',range(-180,181,15 if quick else 1),['JH_SHOULDER' if swap else 'ARM_UPPER_L','ARM_UPPER_R'])]:
   for i in rng:
    for p,sign in zip(parts,[1,-1]):D[p].rotation_euler.x=math.radians(i*sign)
    b.context.view_layer.update();sample(mode+tag+str(i))
   for p in parts:D[p].rotation_euler.x=0
   b.context.view_layer.update()
   print(mode,tag,len(rng),'samples')
report()
assert not bad
