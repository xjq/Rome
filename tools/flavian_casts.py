"""Run in Blender. Reduce source scans once, independent of both city builds."""
from pathlib import Path
import bpy, numpy as np, sys, subprocess, zipfile

ROOT=Path(__file__).resolve().parents[1]
CASTS={
    'athena':'2016/02/Athena.obj.zip',
    'aule':'2015/11/Portrait_Statue_Of_-Aule_Meteli.obj.zip',
    'zenobia':'2019/03/Hosmer.OBJ.zip',
}
def sculpt(name):
    root=ROOT/'.cache/refs'
    root.mkdir(parents=True,exist_ok=True)
    z=root/(name+'.zip')
    if not z.exists():
        subprocess.run(['curl','-fSL','--retry','2','https://threedscans.com/wp-content/uploads/'+CASTS[name],'-o',str(z)],check=True)
    with zipfile.ZipFile(z) as source:
        file=next(k for k in source.namelist() if k.lower().endswith('.obj') and not k.startswith('__'))
        tmp=root/(name+'.obj')
        tmp.write_bytes(source.read(file))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=str(tmp),forward_axis='NEGATIVE_Y',up_axis='Z',use_split_objects=False,use_split_groups=False)
    obj=bpy.context.selected_objects[0]
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    print(name,'size',tuple(obj.dimensions),len(obj.data.polygons),flush=True)
    # Handle both Y-up and Z-up sculptures. Front orientation is adjusted in the kit.
    if obj.dimensions.y>obj.dimensions.z:
        obj.rotation_euler.x=np.pi/2
        bpy.ops.object.transform_apply(location=False,rotation=True,scale=False)
    for detail,count in [('full',48000),('mid',6500)]:
        mod=obj.modifiers.new(name='Reduce',type='DECIMATE')
        mod.ratio=min(1,count/len(obj.data.polygons))
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        v=np.zeros((len(obj.data.vertices),3),np.float32)
        obj.data.vertices.foreach_get('co',v.ravel())
        v-=(v.min(axis=0)+v.max(axis=0))/2
        v[:,2]-=v[:,2].min()
        v/=v[:,2].max()
        f=np.zeros((len(obj.data.loop_triangles),3),np.int32)
        obj.data.loop_triangles.foreach_get('vertices',f.ravel())
        print(name,detail,len(f),v.min(axis=0),v.max(axis=0),flush=True)
        np.savez_compressed(ROOT/'art/coliseum'/(name+'-'+detail+'.npz'),v=v,f=f)
    tmp.unlink()
for name in sys.argv[sys.argv.index('--')+1:] or CASTS:sculpt(name)
