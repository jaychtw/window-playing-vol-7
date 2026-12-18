"""Bake rigid bone-local indexed geometry, split by finish.
blender -b Hulkbuster-studio.blend --python-exit-code 1 -P studio/export.py
"""
import bpy, struct, gzip, json
from pathlib import Path
from collections import defaultdict
out=Path(__file__).resolve().parents[1]/'assets'
rig,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
def web(v):return [round(v[0],6),round(v[2],6),round(-v[1],6)]
bones={b.name:[b.parent.name if b.parent else '',web(b.head_local)] for b in rig.data.bones}
objects=[o for o in bpy.context.scene.objects if o.parent==rig and o.type=='MESH']
# The working mesh is already in world bind space. Keep one chamfer on broad panel edges.
for o in objects:
 for m in o.modifiers:
  if m.type=='BEVEL':
   m.segments=1
   if m.width<.0045: m.show_viewport=False
dg=bpy.context.evaluated_depsgraph_get()
batches=defaultdict(lambda:({},[]))
for o in objects:
 n=o.parent_bone; off=rig.data.bones[n].head_local
 mat=int(o.data.materials[0].name[:2])
 verts,idx=batches[n,mat]
 me=o.evaluated_get(dg).data
 coords=[tuple(round(i*6000) for i in web(v.co-off)) for v in me.vertices]
 me.calc_loop_triangles()
 norm=me.corner_normals
 for tri in me.loop_triangles:
  for vi,li in zip(tri.vertices,tri.loops):
   normal=norm[li].vector
   key=coords[vi]+(round(normal.x*127),round(normal.z*127),round(-normal.y*127))
   idx.append(verts.setdefault(key,len(verts)))
raw=bytearray();parts=[]
for (n,mat),(v,idx) in batches.items():
 parts.append([n,mat,len(v),len(idx)])
 for row in v:raw+=struct.pack('<hhhbbb',*row)
 raw+=struct.pack('<'+str(len(idx))+('H' if len(v)<65536 else 'I'),*idx)
header=json.dumps([bones,parts],separators=(',',':')).encode()
data=gzip.compress(struct.pack('<I',len(header))+header+raw,compresslevel=7,mtime=0)
(out/'mark44.bin').write_bytes(data)
print(len(data),'bytes',len(parts),'batches',sum(row[-1] for row in parts)//3,'triangles')
print([p for p in parts if p[1]==10])
