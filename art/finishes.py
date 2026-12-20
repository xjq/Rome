"""Shared weathering scale and offset for Cycles instances; see src/finishes.js for WebGL."""
from geometry import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
coats={'chalk','sandstone','ash','dust','cinnabar'}
roof={'terra_roof','weathered','umber','imbrex','cap_dust','cap_fired','cap_smoke','cap_sun'}
wood={'rust','sash','chestnut','oak','olivewood','patina','shade'}
stone={'russet','basement'}
def finish(name,nt,bsdf,maps,base):
    def node(kind,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    link=nt.links.new
    fabric=name.startswith('robe_')
    if name.startswith('pear') or fabric:
        # Object space keeps flax dye and fruit blemishes attached to the surface.
        coord=node('TexCoord',-1500,885)
        patch=node('TexNoise',-1240,901)
        patch.inputs['Scale'].default_value=9 if fabric else 21
        patch.inputs['Detail'].default_value=6
        patch.inputs['Roughness'].default_value=.695
        link(coord.outputs['Object'],patch.inputs['Vector'])
        tint=node('ValToRGB',-868,1010)
        a,z=tint.color_ramp.elements
        a.position=.275 if fabric else .351
        a.color=(.61,.59,.56,1) if fabric else (.66,.234,.052,1)
        z.position=.62 if fabric else .491
        z.color=(1.096,1.054,1.046,1)
        link(patch.outputs[0],tint.inputs[0])
        dye=node('MixRGB',-420,765)
        dye.blend_type='MULTIPLY'
        dye.inputs[0].default_value=.84
        link(base,dye.inputs[1])
        link(tint.outputs[0],dye.inputs[2])
        link(dye.outputs[0],bsdf.inputs['Base Color'])
        if fabric:
            bsdf.inputs['Sheen Weight'].default_value=.098
            bsdf.inputs['Sheen Roughness'].default_value=.764
        else:
            pores=node('TexNoise',-1204,-508)
            pores.inputs['Scale'].default_value=627
            pores.inputs['Detail'].default_value=2.5
            link(coord.outputs['Object'],pores.inputs['Vector'])
            marks=node('ValToRGB',-891,-482)
            a,z=marks.color_ramp.elements
            a.position=.276
            a.color=(.145,.048,.011,1)
            z.position=.342
            link(pores.outputs[0],marks.inputs[0])
            fade=node('MixRGB',-177,694)
            fade.blend_type='MULTIPLY'
            fade.inputs[0].default_value=.89
            link(dye.outputs[0],fade.inputs[1])
            link(marks.outputs[0],fade.inputs[2])
            link(fade.outputs[0],bsdf.inputs['Base Color'])
        return
    if name not in coats|roof|wood|stone:return
    # A collection can be referenced thousands of times. Keep the color and normal offsets together.
    uv=node('TexCoord',-1790,0)
    origin=node('ObjectInfo',-1850,450)
    offset=node('VectorMath',-1530,490)
    offset.operation='SCALE'
    offset.inputs['Scale'].default_value=.314159
    link(origin.outputs['Location'],offset.inputs[0])
    add=node('VectorMath',-1270,100)
    add.operation='ADD'
    link(uv.outputs['UV'],add.inputs[0])
    link(offset.outputs[0],add.inputs[1])
    for tex in maps:link(add.outputs[0],tex.inputs['Vector'])
    loc=node('NewGeometry',-1570,1050)
    noise=node('TexNoise',-1310,1030)
    noise.inputs['Scale'].default_value=.444 if name in roof else .698
    noise.inputs['Detail'].default_value=8
    noise.inputs['Roughness'].default_value=.738
    link(loc.outputs['Position'],noise.inputs['Vector'])
    if name in coats|stone:
        chip=node('TexImage',-958,950)
        chip.image=bpy.data.images.load(str(root/'public/maps/sienna.jpg'),check_existing=True)
        link(add.outputs[0],chip.inputs[0])
        remap=node('MapRange',-951,1411)
        remap.inputs[1].default_value=.309
        remap.inputs[2].default_value=.441
        remap.inputs[3].default_value=.72 if name in coats else .51
        remap.inputs[4].default_value=0
        link(noise.outputs[0],remap.inputs[0])
        plaster=node('MixRGB',-636,1084)
        link(remap.outputs[0],plaster.inputs[0])
        link(base,plaster.inputs[1])
        link(chip.outputs[0],plaster.inputs[2])
        base=plaster.outputs[0]
    tint=node('ValToRGB',-649,754)
    low,high=tint.color_ramp.elements
    low.position=.31
    low.color=(.42,.354,.293,1)
    high.position=.644
    high.color=(1.19,1.166,1.106,1)
    link(noise.outputs[0],tint.inputs[0])
    mix=node('MixRGB',-248,650)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.599 if name in wood else .872
    link(base,mix.inputs[1])
    link(tint.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bsdf.inputs['Base Color'])
