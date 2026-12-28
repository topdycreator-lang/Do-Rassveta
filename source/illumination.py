"""Compact second channel for the shared, stationary assemblies.

The Blender source keeps both UVs. First UVs are in material space. UV2 uses
independently padded face islands. Small trim instead gets an occlusion term at
each vertex, so it cannot starve the floors of atlas space. Static lights bake
only the soft penumbra, leaving colour and intensity to Godot's light switches.
"""
from pathlib import Path
import math, os, sys, tempfile, subprocess
import numpy as np
from math import cos,sin,pi
import bpy
OUT=Path(__file__).resolve().parents[1]/'game/assets/bakes'
OUT.mkdir(exist_ok=True,parents=True)
ACTIVE=os.environ.get('BAKE','all')
# World coords of neighbours are in the local metre grid of the target mesh.
def mat(x=0,y=0,z=0,deg=0):
    a=deg*pi/180
    return np.array([[cos(a),0,sin(a),x],[0,1,0,y],[-sin(a),0,cos(a),z],[0,0,0,1]],dtype='f')
ID=mat()
SHOP=[(-6,2.966,-2.53,.39),(-2,2.966,-2.53,.39),(2,2.966,-2.53,.39),(6,2.966,-2.53,.39),(-2,2.969,1.95,.36),(2,2.969,1.95,.36),(6,2.969,1.95,.36)]
APT=[(-.714,2.029,-1.959,.12),(-4.091,1.93,-2.764,.144),(-.677,2.443,-4.719,.08)]
FLAT=[('FlatShell',ID),('Cooking',ID),('TeaTable',ID),('Living',ID),('Landline',mat(-4.827,.857,-5.276)),('HomeReceiver',mat(-4.827,1.073,-5.36))]
HALL=[('Landing',ID),('Flight',ID),('Landing',mat(0,3,0)),('Landing',mat(0,-3,0)),('Portal',mat(1.63,0,-9.44))]
LOB=[('Lobby',ID),('BoxRack',mat(-1.451,0,-3.95,90)),('OuterDoor',mat(-.594,0,.012))]
MARKET=[('Market',ID),('Register',mat(4.226,0,-.41))]
for i,j in enumerate([1,0,2,3,4,1,3]):
    MARKET.append(('Shelf'+str(j),mat((i-3)*2.517,0,-4.38)))
for s in [-1,1]:
    for j in [0,1]:
        MARKET.append(('Shelf'+str(2+j),mat(-3.977+2.46*j,0,.303*s,0 if s==1 else 180)))
for i in [0,1]:
    MARKET.append(('Shelf1' if i else 'Breads',mat(-8.678,0,-2.+2.72*i,90)))
    MARKET.append(('Shelf'+str(2+i),mat(8.811,0,-2.01+2.72*i,-90)))
GAR=[('Garage2',ID),('Workbench',ID)]
SETTINGS={
'FlatShell':(1536,FLAT,APT),'Living':(1024,FLAT,APT),'Cooking':(1024,FLAT,APT),'TeaTable':(768,FLAT,APT),
'Lobby':(1024,LOB,[(0,2.48,-3.84,.18),(0,2.27,-.88,.18)]),'BoxRack':(768,[],[(0,2.525,1.279,.2)]),
'Landing':(1536,HALL,[(-.304,2.45,-7.886,.21),(-4.427,2.502,-9.886,.19),(-1.419,2.577,-11.331,.16)]),
'Passage':(512,[],[]),'Units':(512,[],[]),'Flight':(768,HALL,[(-4.427,2.499,-9.886,.145)]),
'LiftBox':(768,[],[(0,1.999,-.025,.255)]),'Portal':(512,[],[(-2,2.418,1.6,.18)]),
'Entrance':(1024,[],[(0,2.09,1.06,.14)]),'HomeBay':(768,[],[]),
'Market':(2048,MARKET,SHOP),'Register':(768,[],[(-2.,2.888,-1.802,.32),(1.72,2.88,2.1,.29)]),
'Breads':(512,[],[]),'Garage2':(1024,GAR,[(0,2.46,-1.94,.18)]),'Workbench':(768,GAR,[(0,2.46,-1.94,.18)]),
'Tester':(768,[],[(-.895,.75,1.56,.23)]),'DryCell':(256,[],[]),'LampTray':(384,[],[]),
'Stop':(1024,[],[]),'Phone':(512,[],[]),'Kiosk':(768,[],[]),'Bench':(384,[],[]),
'Bus':(1024,[],[]),'Slide':(512,[],[]),'DoorBay':(512,[],[]),
}
for i in range(5):SETTINGS['Shelf'+str(i)]=(512,[],[(-1.,2.946,1.611,.35),(.918,2.976,1.98,.37)])
for i in range(4):
    SETTINGS['Torso'+str(i)]=(384,[],[])
    # The armholes share their clothing colours with the torso.
    SETTINGS['Sleeve'+str(i)]=(256,[],[])
    SETTINGS['Cuff'+str(i)]=(256,[],[])
for i in range(5):SETTINGS['Car'+str(i)]=(768,[],[])
for i in range(4):
    SETTINGS['OpenBay'+str(i)]=(768,[],[])
    SETTINGS['Bay'+str(i)]=(768,[],[])
    SETTINGS['UnitDoor'+str(i)]=(512,[],[])
for i in ['OuterDoor','InsideDoor','ShopDoor','GarageGate','PressHand','GlovedHand','Sand','Snowman','Skip']:
    SETTINGS[i]=(384,[],[])
NO_SHADOW={'clear','fogged','glow','storeglass','lamp','bulb','frost','lit_labels','lit_signs','windows','festoon','lit_window','redlamp','signs','labels','plates','blocks','portraits'}
def occlude(obs):
    if ACTIVE=='0':return
    bank={o.name:o for o in obs}
    data={}
    def extract(key):
        if key in data:return data[key]
        m=bank[key].data
        m.calc_loop_triangles()
        verts=np.array([v.co for v in m.vertices],'f')[:,[0,2,1]]*[1,1,-1]
        mats=[s.name not in NO_SHADOW for s in m.materials]
        tris=verts[np.asarray([list(t.vertices) for t in m.loop_triangles if mats[t.material_index]],np.int32).reshape(-1,3)]
        data[key]=(verts,tris)
        return data[key]
    with tempfile.TemporaryDirectory() as temp:
        cache=Path(temp)
        for key,(n,co,lights) in SETTINGS.items():
            if key not in bank or ACTIVE!='all' and key not in ACTIVE.split(','):continue
            m=bank[key].data
            v=extract(key)[0]
            rays=[]
            for name,t in co or [(key,ID)]:
                if name in bank:rays.append(extract(name)[1]@t[:3,:3].T+t[:3,3])
            # The active UV is the original material scale.
            p=v[[i.vertex_index for i in m.loops]]
            f=np.array([[a.loop_start,a.loop_total] for a in m.polygons],dtype='i')
            normals=np.array([f.normal for f in m.polygons],'f')[:,[0,2,1]]*[1,1,-1]
            np.savez(cache/(key+'.npz'),points=p.astype('f'),triangles=np.vstack(rays).astype('f'),faces=f,normals=normals.astype('f'),lights=np.array(lights,'f'),n=n)
        files=list(cache.glob('*.npz'))
        if not files:return
        # The external interpreter has numpy, scipy, Pillow and embreex installed.
        env=os.environ.copy()
        env.pop('PYTHONPATH',None)
        env.pop('PYTHONHOME',None)
        env['OPENBLAS_NUM_THREADS']='1'
        subprocess.run([os.environ.get('BAKE_PYTHON','python'),str(Path(__file__).with_name('raypaint.py')),*map(str,files)],check=True,env=env)
        for f in files:
            m=bank[f.stem].data
            baked=np.load(f)
            uv=m.uv_layers.new(name='Occlusion')
            uv.data.foreach_set('uv',baked['uv'].ravel())
            m.uv_layers.active_index=0
            m.uv_layers[0].active_render=True
            attr=m.color_attributes['Tint']
            color=np.empty((len(m.loops),4),'f')
            attr.data.foreach_get('color',color.ravel())
            color[:,:3]*=baked['vertex'][:,None]
            attr.data.foreach_set('color',color.ravel())
            m.update()
            # Retain this image in the .blend even though export binds it externally.
            img=bpy.data.images.load(str(OUT/(f.stem+'.webp')),check_existing=True)
            img.colorspace_settings.name='Non-Color'
            img.use_fake_user=True
            bank[f.stem]['occlusion_map']=img.name

