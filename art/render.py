"""Render the current .blend through Cycles, optionally select any registered camera."""
import bpy,os,sys,math
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
scene=bpy.context.scene
# Optional background distance for stills. Only the render process is affected.
radius=float(os.getenv('STREET_RADIUS','0'))
skyline={'Roofs.streets','Terraces.streets','Tiles.streets','colosseum','View.colosseum','View.forum','View.baths'}
if radius>0 and args and all(k.endswith(('.streets','.pantheon','.forum','.baths')) or k in skyline for k in args):
    cameras=[bpy.data.objects[k if '.' in k else 'View.'+k].location for k in args]
    # Batch visibility changes to avoid updating Blender's relations for each instance.
    import numpy as np
    objects=bpy.data.collections['Districts'].objects
    xy=np.empty((len(objects),3),np.float32)
    objects.foreach_get('location',xy.ravel())
    hide=np.empty(len(objects),dtype=np.bool_)
    objects.foreach_get('hide_render',hide)
    far=np.ones(len(objects),dtype=np.bool_)
    for cam in cameras:far&=(xy[:,0]-cam.x)**2+(xy[:,1]-cam.y)**2>radius**2
    objects.foreach_set('hide_render',hide|far)
    for c in bpy.data.collections:
        if all(k.endswith('.baths') for k in args) and c.name.startswith(('colosseum-','villa-','ostia-','pantheon-','forum-')):
            c.hide_render=True
        if all(k.endswith('.pantheon') for k in args) and c.name.startswith(('colosseum-','villa-','ostia-')):
            c.hide_render=True
        if not c.name.startswith('pavement_'):continue
        _,i,j=c.name.split('_')
        if all((int(i)*576-cam.x)**2+(int(j)*576-cam.y)**2>(radius+465)**2 for cam in cameras):
            c.hide_render=True
scene.render.use_persistent_data=True
scene.render.engine='CYCLES'
scene.render.resolution_x=int(os.environ.get('WIDTH','1920'))
scene.render.resolution_y=round(scene.render.resolution_x*9/16)
scene.render.resolution_percentage=100
scene.cycles.samples=int(os.environ.get('SAMPLES','64'))
scene.cycles.max_bounces=6
scene.cycles.use_denoising=True
prefs=bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX','HIP','METAL','CUDA','ONEAPI'):
    try:
        devices=[d for d in prefs.get_devices_for_type(kind) if d.type==kind]
        if not devices:continue
        prefs.compute_device_type=kind
        for d in prefs.devices:d.use=d.name==devices[0].name
        scene.cycles.device='GPU'
        print('Using',devices[0].name,flush=True)
        break
    except (TypeError,RuntimeError):pass
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.52
scene.render.image_settings.file_format='PNG'
def aerial_perspective():
    """Use scene depth for long views, retaining the HDR clouds above the horizon."""
    layer=scene.view_layers[0]
    layer.use_pass_mist=True
    mist=scene.world.mist_settings
    mist.start=95
    mist.depth=1500
    mist.falloff='QUADRATIC'
    tree=bpy.data.node_groups.new('Latium haze','CompositorNodeTree')
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    create,link=tree.nodes.new,tree.links.new
    passes=create('CompositorNodeRLayers')
    coords=create('CompositorNodeImageCoordinates')
    link(passes.outputs['Image'],coords.inputs['Image'])
    split=create('ShaderNodeSeparateXYZ')
    link(coords.outputs['Normalized'],split.inputs[0])
    sky=create('ShaderNodeMath')
    sky.operation='MULTIPLY_ADD'
    sky.use_clamp=True
    link(split.outputs[1],sky.inputs[0])
    sky.inputs[1].default_value=-5
    factor=create('ShaderNodeMath')
    factor.operation='MULTIPLY'
    link(sky.outputs[0],factor.inputs[0])
    link(passes.outputs['Mist'],factor.inputs[1])
    color=create('ShaderNodeMix')
    color.data_type='RGBA'
    link(factor.outputs[0],color.inputs[0])
    link(passes.outputs['Image'],color.inputs[6])
    color.inputs[7].default_value=(.55,.593,.643,1)
    link(color.outputs[2],create('NodeGroupOutput').inputs[0])
    effect=scene.compositor_effects.new('Latium haze')
    effect.node_group=tree
    return effect,sky.inputs[2]

haze=aerial_perspective() if skyline.intersection(args or ['colosseum']) else None
sun=next((o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN'),None)
default_sun=sun.rotation_euler.copy() if sun else None
rotunda_sun=Vector((-.327,-.223,1)).to_track_quat('Z','Y').to_euler()
root=Path(__file__).resolve().parents[1]
if args and all(k.endswith('.baths') for k in args) and 'restored' in bpy.data.filepath:
    # Soft bounced skylight in the roofed rooms. These lights are only for still photography.
    import json
    from mathutils import Matrix
    spec=next(s for s in json.loads((root/'public/sites.json').read_text(encoding='utf8')) if s['id']=='baths')
    base=Vector(json.loads((root/'data/thermae.json').read_text())['center'])
    frame=Matrix.Rotation(math.radians(spec['yaw']),3,'Z')
    for x,y,z,w,power in [(-12,2,19,14,1241),(12,-2,19,14,1193),(0,-27,10.97,9,548),
                           (45,42,8.93,11,427),(0,-61,19,21,1927),(98,-180,11,12,558)]:
        area=bpy.data.lights.new('Thermae.Skylight','AREA')
        area.energy=power
        area.shape='DISK'
        area.size=w
        area.color=(.83,.906,1)
        area.specular_factor=.14
        fill=bpy.data.objects.new(area.name,area)
        scene.collection.objects.link(fill)
        fill.location=Vector(spec['origin'])+frame@(base+Vector((x,y,z)))
    # Broad reflection off the pale west portal, also visible in the eyes.
    bounce=bpy.data.lights.new('Thermae.Portal','AREA')
    bounce.energy=26
    bounce.size=2.26
    bounce.color=(1,.887,.759)
    lamp=bpy.data.objects.new(bounce.name,bounce)
    scene.collection.objects.link(lamp)
    lamp.location=Vector(spec['origin'])+frame@(base+Vector((-22.7,-5.83,3.32)))
    lamp.rotation_euler=(frame@Vector((2.7,1.32,-1.81))).to_track_quat('-Z','Y').to_euler()
if 'Hypocaust.baths' in args:
    # A very low inspection light near the camera keeps the brick courses readable.
    cam=bpy.data.objects['Hypocaust.baths']
    fill=bpy.data.lights.new('Pilae.Inspection','POINT')
    fill.energy=6.2
    fill.shadow_soft_size=.37
    fill.color=(1,.671,.429)
    lamp=bpy.data.objects.new(fill.name,fill)
    scene.collection.objects.link(lamp)
    lamp.location=cam.location+cam.rotation_euler.to_matrix()@Vector((.07,.12,-.45))
for i in bpy.data.images:
    if i.filepath and not Path(bpy.path.abspath(i.filepath)).exists():raise FileNotFoundError(i.filepath)
for site in args or ['colosseum']:
    scene.camera=bpy.data.objects[site if '.' in site else 'View.'+site]
    is_temple=scene.camera.name.endswith('.pantheon')
    if sun:sun.rotation_euler=rotunda_sun if is_temple else default_sun
    if haze:
        effect,offset=haze
        effect.enable_for_render=site in skyline
        if effect.enable_for_render:
            cam=scene.camera
            horizon=.5+cam.data.lens/(36*9/16*math.tan(cam.rotation_euler.x))
            offset.default_value=1+5*horizon
    scene.view_settings.exposure={'Arcade':2.84,'Hypogeum':1.35,'Winch':2.17 if 'restored' in bpy.data.filepath else .84,'Sculpture':.91,'Capital':.82}.get(site.split('.')[0],.58)
    if site.endswith('.baths'):
        key=site.split('.')[0]
        if 'restored' in bpy.data.filepath:
            scene.view_settings.exposure={'Inside':3.407,'Service':2.49,'Warm':3.987,'Hot':2.894,'Lockers':3.954,
                'Oil':3.849,'Furnace':1.351,'Hypocaust':3.24,'Steam':-.571,'Library':3.466}.get(key,.59)
        elif key in ('Furnace','Hypocaust'):scene.view_settings.exposure=1.878 if key=='Furnace' else 3.657
    if site.endswith('.forum') and 'restored' in bpy.data.filepath:
        # The vaulted aisle receives only indirect light under the upper gallery.
        scene.view_settings.exposure={'Julia.forum':3.17,'Vesta.forum':1.31,'Castor.forum':1.015}.get(site,.58)
    if site.endswith('.streets'):
        scene.view_settings.exposure={'Lane.streets':1.56,'East.streets':.96,'Market.streets':.813,
             'Windows.streets':1.156,'Vendor.streets':1.27}.get(site,.7) if 'restored' in bpy.data.filepath else .63
    if is_temple:
        key=scene.camera.name.split('.')[0]
        # Expose the shaded marble independently of the sunlit piazza.
        scene.view_settings.exposure={'Inside':6.52,'Marble':5.97,'Chapel':7.24,'Oculus':7.11,'Altar':7.53,
               'Doors':4.31,'Portico':2.37,'Cornice':1.46,'Close':1.113,'Arches':.92}.get(key,.61)
    output=root/os.getenv('OUTPUT_DIR','renders')/(site+'-'+Path(bpy.data.filepath).stem+'.png')
    output.parent.mkdir(exist_ok=True,parents=True)
    scene.render.filepath=str(output)
    bpy.ops.render.render(write_still=True)
