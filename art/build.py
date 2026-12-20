"""Build native editable Blender scenes and portable, material-keyed glTF libraries."""
from pathlib import Path
from math import tan
import json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'art'))
from geometry import *
from coliseum import colosseum, Amphitheatre
from coliseum.orders import CASTS, statue
from monuments import MODELS
from rotunda import Rotunda
from roman_forum import Forum
from thermae import Baths
from thermae.plan import plan as bath_plan
from landscape import context_assets
from citizens import hairstyle,complexion
from finishes import finish

MODELS['colosseum']=colosseum
sites=json.loads((ROOT/'data/sites.json').read_text(encoding='utf8'))
streets=json.loads((ROOT/'data/streets.json').read_text(encoding='utf8'))
OUT=ROOT/'public/models'
OUT.mkdir(exist_ok=True,parents=True)
def export(g,name,offset=(0,0,0),rotation=0):
    start=time.monotonic()
    c=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    objs=g.objects(c,name)
    bpy.ops.object.select_all(action='DESELECT')
    fonts=[o for o in objs if o.type=='FONT']
    if fonts:
        for o in fonts:o.select_set(True)
        bpy.context.view_layer.objects.active=fonts[0]
        bpy.ops.object.convert(target='MESH')
        if len(fonts)>1:bpy.ops.object.join()
    for o in c.objects:o.select_set(True)
    bpy.context.view_layer.objects.active=c.objects[0]
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',use_selection=True,
        export_materials='EXPORT',export_image_format='NONE',export_normals=True,export_yup=True,export_cameras=False,export_lights=False)
    transform=Matrix.Translation(offset) @ Matrix.Rotation(radians(rotation),4,'Z')
    for o in c.objects:
        o.matrix_world=transform @ o.matrix_world
    print(name,round(time.monotonic()-start,2),'s',sum(len(o.data.polygons) for o in c.objects),'faces',flush=True)
    return c

def native_materials(ruin):
    # Local source images are shared across the whole library.
    for m in bpy.data.materials:
        if m.name not in STYLE:continue
        tex,color,_,_,_=STYLE[m.name]
        nt=m.node_tree
        b=nt.nodes.get('Principled BSDF')
        if m.name=='t_glass':
            b.inputs['Alpha'].default_value=.096
        if m.name=='t_light':
            b.inputs['Emission Color'].default_value=(1,.267,.034,1)
            b.inputs['Emission Strength'].default_value=8
        if m.name=='t_water':
            ripple=nt.nodes.new('ShaderNodeTexNoise')
            ripple.inputs['Scale'].default_value=3.72
            ripple.inputs['Detail'].default_value=4.1
            ripple.inputs['Distortion'].default_value=.671
            stone=nt.nodes.new('ShaderNodeNewGeometry')
            bump=nt.nodes.new('ShaderNodeBump')
            bump.inputs['Distance'].default_value=.036
            bump.inputs['Strength'].default_value=.411
            nt.links.new(stone.outputs['Position'],ripple.inputs['Vector'])
            nt.links.new(ripple.outputs['Fac'],bump.inputs['Height'])
            nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
            b.inputs['IOR'].default_value=1.333
            b.inputs['Transmission Weight'].default_value=.31
        if m.name=='f_flame':
            b.inputs['Emission Color'].default_value=(1,.3,.046,1)
            b.inputs['Emission Strength'].default_value=12
        if not tex:continue
        if tex.startswith('citizens/'):
            image=nt.nodes.new('ShaderNodeTexImage')
            ext='.png' if hairstyle(m.name) else '.jpg'
            image.image=bpy.data.images.load(str(ROOT/'public/maps'/(tex+ext)),check_existing=True)
            image.location=(-860,240)
            tone=nt.nodes.new('ShaderNodeMixRGB')
            tone.blend_type='MULTIPLY'
            tone.inputs[0].default_value=1
            tone.inputs[2].default_value=(*color,1)
            tone.location=(-460,240)
            nt.links.new(image.outputs[0],tone.inputs[1])
            nt.links.new(tone.outputs[0],b.inputs['Base Color'])
            if hairstyle(m.name):nt.links.new(image.outputs['Alpha'],b.inputs['Alpha'])
            if m.name=='face_eyes':
                b.inputs['Coat Weight'].default_value=.78
                b.inputs['Coat Roughness'].default_value=.075
            if complexion(m.name):
                b.inputs['Subsurface Weight'].default_value=.185
                b.inputs['Subsurface Scale'].default_value=.0029
                pores=nt.nodes.new('ShaderNodeTexNoise')
                pores.inputs['Scale'].default_value=830
                pores.inputs['Detail'].default_value=3
                pores.location=(-870,-180)
                bump=nt.nodes.new('ShaderNodeBump')
                bump.inputs['Distance'].default_value=.00017
                bump.inputs['Strength'].default_value=.39
                bump.location=(-420,-120)
                nt.links.new(pores.outputs[0],bump.inputs['Height'])
                nt.links.new(bump.outputs[0],b.inputs['Normal'])
                mottling=nt.nodes.new('ShaderNodeTexNoise')
                mottling.inputs['Scale'].default_value=47
                mottling.inputs['Detail'].default_value=6
                mottling.location=(-1110,710)
                tint=nt.nodes.new('ShaderNodeValToRGB')
                lo,hi=tint.color_ramp.elements
                lo.position=.298
                lo.color=(.829,.639,.609,1)
                hi.position=.567
                hi.color=(1.093,1.067,1.036,1)
                tint.location=(-820,710)
                nt.links.new(mottling.outputs[0],tint.inputs[0])
                skin=nt.nodes.new('ShaderNodeMixRGB')
                skin.blend_type='MULTIPLY'
                skin.inputs[0].default_value=.68
                skin.location=(-361,674)
                nt.links.new(tone.outputs[0],skin.inputs[1])
                nt.links.new(tint.outputs[0],skin.inputs[2])
                nt.links.new(skin.outputs[0],b.inputs['Base Color'])
            continue
        images=[]
        for normal in [False,True]:
            node=nt.nodes.new('ShaderNodeTexImage')
            images.append(node)
            node.image=bpy.data.images.load(str(ROOT/'public/maps'/(tex+('_n' if normal else '')+'.jpg')),check_existing=True)
            node.location=(-900,310 if not normal else -60)
            if normal:
                node.image.colorspace_settings.name='Non-Color'
                mix=nt.nodes.new('ShaderNodeNormalMap')
                mix.inputs['Strength'].default_value=.65
                nt.links.new(node.outputs[0],mix.inputs['Color'])
                nt.links.new(mix.outputs[0],b.inputs['Normal'])
            else:
                mix=nt.nodes.new('ShaderNodeMixRGB')
                mix.blend_type='MULTIPLY'
                mix.inputs[0].default_value=1
                mix.inputs[2].default_value=(*color,1)
                nt.links.new(node.outputs[0],mix.inputs[1])
                nt.links.new(mix.outputs[0],b.inputs['Base Color'])
                base=mix.outputs[0]
            mix.location=(-500,node.location.y)
        finish(m.name,nt,b,images,base)
        if m.name in ('soffit','candle','loft','veil','flax','madder','teal','horn'):
            nt.links.new(base,b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value=.183 if m.name=='candle' else .048
        if tex.startswith('flavian/'):
            def channel(key,y):
                node=nt.nodes.new('ShaderNodeTexImage')
                node.location=(-1300,y)
                node.image=bpy.data.images.load(str(ROOT/'public/maps'/(tex+'_'+key+'.jpg')),check_existing=True)
                node.image.colorspace_settings.name='Non-Color'
                return node.outputs[0]
            rough=nt.nodes.new('ShaderNodeMath')
            rough.operation='MULTIPLY_ADD'
            rough.location=(-590,-600)
            rough.inputs[1].default_value=.43
            rough.inputs[2].default_value=.49 if not STYLE[m.name][-1] else .21
            nt.links.new(channel('r',-580),rough.inputs[0])
            nt.links.new(rough.outputs[0],b.inputs['Roughness'])
            if tex in ('flavian/tivoli','flavian/ivory'):
                bump=nt.nodes.new('ShaderNodeBump')
                bump.location=(-235,-210)
                bump.inputs['Strength'].default_value=.4
                bump.inputs['Distance'].default_value=.022
                nt.links.new(channel('h',-185),bump.inputs['Height'])
                nt.links.new(mix.outputs[0],bump.inputs['Normal'])
                nt.links.new(bump.outputs[0],b.inputs['Normal'])
                mult=nt.nodes.new('ShaderNodeMixRGB')
                mult.location=(-260,330)
                mult.blend_type='MULTIPLY'
                mult.inputs[0].default_value=.82
                nt.links.new(base,mult.inputs[1])
                nt.links.new(channel('ao',400),mult.inputs[2])
                base=mult.outputs[0]
                chalk=nt.nodes.new('ShaderNodeMixRGB')
                chalk.location=(-80,350)
                chalk.inputs[0].default_value=.44 if tex=='flavian/tivoli' else .29
                chalk.inputs[2].default_value=(color[0]*.66,color[1]*.584,color[2]*.519,1)
                nt.links.new(base,chalk.inputs[1])
                base=chalk.outputs[0]
            # Sample in metres across linked meshes, avoiding identical weathering on repeated bays.
            coord=nt.nodes.new('ShaderNodeNewGeometry')
            coord.location=(-1400,1000)
            noise=nt.nodes.new('ShaderNodeTexNoise')
            noise.location=(-1130,1000)
            noise.inputs['Scale'].default_value=.45
            noise.inputs['Detail'].default_value=9
            noise.inputs['Roughness'].default_value=.69
            nt.links.new(coord.outputs['Position'],noise.inputs['Vector'])
            ramp=nt.nodes.new('ShaderNodeValToRGB')
            ramp.location=(-840,1000)
            a,z=ramp.color_ramp.elements
            a.position=.32
            a.color=(.19,.154,.122,1)
            z.position=.57
            nt.links.new(noise.outputs[0],ramp.inputs[0])
            patina=nt.nodes.new('ShaderNodeMixRGB')
            patina.location=(-120,780)
            patina.blend_type='MULTIPLY'
            patina.inputs[0].default_value=.83 if ruin else .46
            nt.links.new(base,patina.inputs[1])
            nt.links.new(ramp.outputs[0],patina.inputs[2])
            nt.links.new(patina.outputs[0],b.inputs['Base Color'])
            if tex in ('flavian/tivoli','flavian/ivory'):
                pores=nt.nodes.new('ShaderNodeTexNoise')
                pores.location=(-1050,1500)
                pores.inputs['Scale'].default_value=76
                pores.inputs['Detail'].default_value=6
                pores.inputs['Roughness'].default_value=.62
                nt.links.new(coord.outputs['Position'],pores.inputs['Vector'])
                cavity=nt.nodes.new('ShaderNodeValToRGB')
                cavity.location=(-765,1500)
                a,z=cavity.color_ramp.elements
                a.position=.244 if ruin else .192
                z.position=.397 if ruin else .346
                nt.links.new(pores.outputs[0],cavity.inputs[0])
                micro=nt.nodes.new('ShaderNodeBump')
                micro.location=(-490,1500)
                micro.inputs['Strength'].default_value=.93 if ruin else .53
                micro.inputs['Distance'].default_value=.0078 if ruin else .0038
                nt.links.new(cavity.outputs[0],micro.inputs['Height'])
                nt.links.new(bump.outputs[0],micro.inputs['Normal'])
                nt.links.new(micro.outputs[0],b.inputs['Normal'])
                pat=nt.nodes.new('ShaderNodeMixRGB')
                pat.location=(-201,1250)
                pat.blend_type='MULTIPLY'
                pat.inputs[0].default_value=.92 if ruin else .6
                nt.links.new(patina.outputs[0],pat.inputs[1])
                nt.links.new(cavity.outputs[0],pat.inputs[2])
                nt.links.new(pat.outputs[0],b.inputs['Base Color'])

def origin(s):
    return (round((s['lon']-12.49223)*82990,2),round((s['lat']-41.89021)*111080,2),s['z'])

def run():
    args=sys.argv[sys.argv.index('--')+1:]
    (ROOT/'public/materials.json').write_text(json.dumps(STYLE))
    (ROOT/'public/sites.json').write_text(json.dumps([dict(s,origin=origin(s)) for s in sites],ensure_ascii=False,indent=1),encoding='utf8')
    for state in ['restored','ruins']:
        if '--restored' in args and state=='ruins' or '--ruins' in args and state=='restored':continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ruin=state=='ruins'
        for s in sites:
            key=s['id']
            if args and key not in args and 'all' not in args and any(not x.startswith('--') for x in args):continue
            g={'colosseum':Amphitheatre,'pantheon':Rotunda,'forum':Forum,'baths':Baths}.get(key,Builder)(ruin)
            MODELS[key](g)
            export(g,key+'-'+state,origin(s),s['yaw'])
            if key=='baths':
                proxy=export(g.distant(),'baths-far-'+state)
                for o in list(proxy.objects):bpy.data.objects.remove(o,do_unlink=True)
                bpy.data.collections.remove(proxy)
            if key=='colosseum' and not ruin:
                lod=Amphitheatre(False)
                for pose in range(len(CASTS)):
                    lod.place('Distant%d'%pose,lambda unit:statue(unit,pose,'mid'))
                aux=export(lod,'statues-lod')
                for o in list(aux.objects):bpy.data.objects.remove(o,do_unlink=True)
                bpy.data.collections.remove(aux)
        if 'context' in args or 'all' in args or not any(not x.startswith('--') for x in args):
            context_assets(sites,origin,ruin,export,OUT,native=not args or 'all' in args,streets='--no-walks' not in args)
        if not args or 'all' in args:
            native_materials(ruin)
            scene=bpy.context.scene
            scene.render.engine='CYCLES'
            scene.unit_settings.system='METRIC'
            scene.render.resolution_x=2304
            scene.render.resolution_y=1296
            scene.render.resolution_percentage=100
            scene.cycles.samples=48
            scene.cycles.use_denoising=True
            scene.world=bpy.data.worlds.new('Latium')
            scene.world.use_nodes=True
            nt=scene.world.node_tree
            sky=nt.nodes.new('ShaderNodeTexEnvironment')
            sky.image=bpy.data.images.load(str(ROOT/'public/maps/sky.hdr'))
            nt.links.new(sky.outputs[0],nt.nodes.get('Background').inputs[0])
            nt.nodes.get('Background').inputs[1].default_value=.69
            bpy.ops.object.light_add(type='SUN',location=(0,0,155))
            sun=bpy.context.object
            from mathutils import Vector
            sun.rotation_euler=Vector((-1,-.23,.59)).to_track_quat('Z','Y').to_euler()
            sun.data.energy=2.68
            sun.data.angle=.016
            scene.view_settings.view_transform='AgX'
            scene.view_settings.look='AgX - Medium High Contrast'
            scene.view_settings.exposure=.52
            cameras=bpy.data.collections.new('Cameras')
            scene.collection.children.link(cameras)
            for s in sites+[streets]:
                pos=Vector(streets['origin'] if s is streets else origin(s))
                if s['id']=='baths':
                    frame=Matrix.Rotation(radians(s['yaw']),3,'Z')
                    lights=[(0,-37.14,-6.08,685),(12,-41,-5.864,550),(-12,-41,-5.864,550),
                            (11.267,-49,-1.116,39),(8.45,-54,-1.421,16),(-7,-46,-1.364,52),
                            (-22,-39,-5.02,236),(22,-39,-5.02,238)]
                    if not ruin:
                        for sign in (-1,1):
                            lights.extend([(37*sign,-39,4.783,1280),(34*sign,-39,1.574,248),(40*sign,-39,1.574,248)])
                    for x,y,z,energy in lights:
                        light=bpy.data.lights.new('Thermae.Hearth' if not ruin else 'Thermae.Service','POINT')
                        light.color=(1,.35,.086) if not ruin else (1,.681,.396)
                        light.energy=energy
                        light.shadow_soft_size=.554
                        lamp=bpy.data.objects.new(light.name,light)
                        scene.collection.objects.link(lamp)
                        lamp.location=pos+frame@(Vector(bath_plan['center'])+Vector((x,y,z)))
                if s['id']=='colosseum' and not ruin:
                    for i in range(10):
                        for sign in (1,-1):
                            pt=Vector((-19.06+i*10,sign*1.79,-2.53)) if i<5 else Vector((-25.91+(i-5)*10,sign*4.79,-2.4))
                            light=bpy.data.lights.new('Hypogeum.Oil','POINT')
                            light.color=(1,.391,.128)
                            light.energy=92
                            light.shadow_soft_size=.124
                            lamp=bpy.data.objects.new(light.name,light)
                            scene.collection.objects.link(lamp)
                            lamp.location=pos+Matrix.Rotation(radians(s['yaw']),3,'Z')@pt
                for key in (list(s['shots']) if s is streets else ('view','close','inside',*s.get('shots',{}))):
                    shot=s.get('shots',{}).get(key,{})
                    pose=shot.get('pose',s.get(key))
                    label=key.capitalize()+'.'+s['id']
                    camera=bpy.data.objects.new(label,bpy.data.cameras.new(label))
                    cameras.objects.link(camera)
                    camera.location=pos+Vector(pose[:3])
                    camera.rotation_euler=(pos+Vector(pose[3:])-camera.location).to_track_quat('-Z','Y').to_euler()
                    fov=shot.get('fov',s.get('lenses',{}).get(key,46))
                    camera.data.lens=36*9/16/(2*tan(radians(fov)*.5)) if s['id'] in ('colosseum','streets','pantheon','forum','baths') else (30 if key=='view' else 24)
                    camera.data.clip_end=9000
                    if label in ('Vendor.streets','Service.baths') and not ruin:
                        camera.data.dof.use_dof=True
                        camera.data.dof.focus_distance=1.86 if label=='Vendor.streets' else 2.008
                        camera.data.dof.aperture_fstop=6.3 if label=='Vendor.streets' else shot['aperture']
                    if label=='View.colosseum':scene.camera=camera
            for screen in bpy.data.screens:
                for area in screen.areas:
                    if area.type!='VIEW_3D':continue
                    view=area.spaces.active
                    view.clip_end=65000
                    view.shading.color_type='MATERIAL'
                    view.shading.show_cavity=True
                    view.overlay.show_overlays=False
                    view.region_3d.view_distance=275
                    view.region_3d.view_location=(0,0,42)
                    view.region_3d.view_perspective='CAMERA'
            bpy.ops.object.select_all(action='DESELECT')
            bpy.context.preferences.filepaths.save_version=0
            for img in bpy.data.images:
                if img.filepath:img.filepath='//../public/maps/'+Path(img.filepath).relative_to(ROOT/'public/maps').as_posix()
            bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'art'/('Roma-'+state+'.blend')),compress=True,relative_remap=False)
if __name__=='__main__':run()
