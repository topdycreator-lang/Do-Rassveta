"""Preview the same authored meshes from their .blend file, without engine effects."""
import sys,os,bpy,math,random
from mathutils import Vector
sys.path.insert(0,os.path.dirname(__file__))
from forge import bvec,ROOT
random.seed(32)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.21,.31,.51,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.48
arg=sys.argv[sys.argv.index('--')+1:]
kind=arg[0]
refs={o.name:o for o in s.objects}
for o in refs.values():o.hide_render=True
def put(k,x,y,z,yaw=0):
    o=refs[k].copy();s.collection.objects.link(o);o.hide_render=False;o.location=bvec((x,y,z));o.rotation_euler[2]=math.radians(yaw)
    return o
def point(x,y,z,w,size=.4,color=(1,.46,.16)):
    b=bpy.data.lights.new('Light','POINT')
    o=bpy.data.objects.new('Light',b);s.collection.objects.link(o);o.location=bvec((x,y,z));b.energy=w;b.color=color;b.shadow_soft_size=size
def aim(o,tar):o.rotation_euler=(Vector(bvec(tar))-o.location).to_track_quat('-Z','Y').to_euler()
def cam(src,tar,lens):
    bpy.ops.object.camera_add(location=bvec(src));o=bpy.context.object;o.data.lens=lens;aim(o,tar);s.camera=o
def showbay():
    for j in range(5):
        for i in range(-2,2):
            o=put('Bay'+str([1,0,1,3][i+2] if j else 0),i*12,j*3,0)
            m=o.data.materials.find('windows');o.data=o.data.copy()
            col=o.data.color_attributes['Tint'].data
            for f in o.data.polygons:
                if f.material_index==m:
                    x=round(f.center.x/3,1)
                    a=random.choice([(.016,.035,.065),(.021,.033,.056),(.041,.05,.062),(1,.49,.166),(.16,.24,.35),(1,.65,.34),(.012,.023,.035)])
                    for l in f.loop_indices:col[l].color=(*a,1)
            if (i+j)%3==0 and j>0:put('Cooler',i*12-2.96,j*3+1.1,0)
    bpy.data.materials['windows'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=5
    for i in range(-2,2):
        put('Roof',i*12,15,0)
        put('Rainpipe',i*12+5.94,0,0)
        put('DoorBay',i*12-1.5,0,.32)
        point(i*12-1.5,2.17,1.17,100)
    point(4,5.9,5.2,2050,1,(1,.61,.34));point(-10,6,5.9,1200,1,(.64,.83,1))
    cam((7.8,4.3,10.7),(0,6.38,0),32)
if kind=='Stop':
    point(.71,2.31,.196,38,.32,(.85,1,.92))
if kind=='bay':showbay()
else:
    put(kind,0,0,0)
    if kind=='Tester':
        put('MeterPointer',-.295,.092,.1163)
        for i in range(3):
            put('TestPush',-.422+.127*i,-.129,.072)
            for y in [.163,-.111]:
                put('TestBulb'+str(i),-.009+.187*i,y,.114)
        put('DryCell',-.201,-.262,.085)
        point(-.5,.51,.926,26,.64,(.83,.9,1.))
    if kind=='Entrance':
        put('OuterDoor',-.594,0,.012)
        put('Lobby',0,0,0)
        put('InsideDoor',-.571,0,-1.734)
        point(.04,2.23,1.048,45)
    if kind=='TeaTable':
        put('TeaLeaves',-1.854,.776,-1.94)
        put('Poured',-1.478,.776,-1.756)
        put('FruitGift',-1.639,.776,-1.468)
        point(-1.288,2.088,-1.221,75,.774,(1,.72,.44))
    if kind=='Garage2':
        put('GarageGate',-1.552,0,0,83)
        put('GarageSign',0,3.223,-.21)
        put('Workbench',0,0,0)
        put('BulbCase',0,0,0)
        point(-.2,2.23,-3.55,95)
    if kind=='Bus':
        for d in [-4.113,4.113]:
            for i in [-.285,.285]:put('BusDoor',d+i,0,-1.226)
    if kind not in ['TeaTable','Kettle','Landline']:
        point(2.8,5,3.7,1400,3,(1,.85,.66));point(-3,3,-4,1700,2,(.75,.8,1))
    else:
        point(.816,1.97,-.714,204,1.7,(1,.983,.95));point(-1.79,1.98,.61,138,1.37,(.748,.862,1.))
    cam(tuple(map(float,arg[1:4])),tuple(map(float,arg[4:7])),float(arg[7]))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.3985 if kind=='Tester' else -.02))
if 'snow' in bpy.data.materials:bpy.context.object.data.materials.append(bpy.data.materials['snow'])
s.render.image_settings.file_format='PNG'
s.render.filepath=str(ROOT.parent/'Release'/('Blender-'+kind+'.png'))
bpy.ops.render.render(write_still=True)
