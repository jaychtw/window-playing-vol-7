import bpy as b, os,sys
from mathutils import Vector
s=b.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=5;s.cycles.use_denoising=True
s.render.resolution_x=s.render.resolution_y=1024
s.world.color=(.245,.27,.32)
for m in b.data.materials:
 if m.name.startswith("MAT_LED"):continue
 col=tuple(m.diffuse_color);m.use_nodes=True;m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=col
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
for loc,pow,size,col in [((-.45,-.65,.93),13,.55,(1,.89,.79)),((.7,-.32,.59),9,.6,(.69,.81,1)),((.14,.55,1),19,.42,(1,.92,.85)),((-.45,.45,.48),7,.5,(.77,.84,1))]:
 d=b.data.lights.new('Softbox','AREA');d.energy=pow;d.shape='DISK';d.size=size;d.color=col;o=b.data.objects.new('Softbox',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,.28))-o.location).to_track_quat('-Z','Y').to_euler()
if 'open' in sys.argv:
 s.frame_set(101)
 d=b.data.cameras.new('Clearance');d.type='ORTHO';d.ortho_scale=.45
 o=b.data.objects.new('Clearance',d);s.collection.objects.link(o);s.camera=o
 o.location=(-.52,-1.24,.88);o.rotation_euler=(Vector((0,-.025,.444))-o.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=os.path.abspath('qa_renders/qa_05_open_cockpit.png')
 b.ops.render.render(write_still=True)
else:
 import runpy
 # Use supplied checks and cameras. Only switch out the GPU-only renderer.
 code=open('qa_validate_mms510.py').read()
 assert code.count('"BLENDER_WORKBENCH"')==1
 exec(compile(code.replace('"BLENDER_WORKBENCH"','"CYCLES"'),'CPU variant','exec'),{'__name__':'__main__'})
