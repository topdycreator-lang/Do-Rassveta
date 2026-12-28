"""Blender 4.3 authoring primitives. Inputs are in metres about a Y-up right-handed frame."""
import bpy, os, sys, json, math, random, itertools
from math import sin,cos,pi,tau,radians,sqrt
from mathutils import Vector as V, Matrix, Euler
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
TEX=ROOT/'game/assets/materials'
MODELS=ROOT/'game/assets/models'
UNIT={'skin':.294,'rib':.497,'fur':.395,'rowan':1.,'enamel':1.26,'rush':.91,'boards':2.68,'wool':.319,'leather':.69,'weather':5.24,'aged':2.14,'joinery':.81,'flaked':2.01,'oxidized':1.49,'snow':3.2,'ice':3.5,'slush':3,'tile':2.4,'brick':2.16,'asphalt':4,'metal':2,'iron':1.4,'wood':1.45,'panel':3,'paint':2.6,'render':3,'stairs':2,'cloth':.8,'ceramic':1.36,'glass':1,'bark':1.3,'rug':1.75,'wallpaper':1.9,'fabric':.7,'paper':.72}
AX=[V((1,0,0)),V((0,1,0)),V((0,0,1))]
def bvec(v):return (v[0],-v[2],v[1])
@lru_cache(None)
def parse(spec):
    if '/' in spec:key,col=spec.split('/')
    elif spec.startswith('#'):key,col='metal',spec[1:]
    else:key,col=spec,'ffffff'
    rgb=tuple((int(col[i:i+2],16)/255)**2.2 for i in (0,2,4))
    return key,rgb
def material(key):
    if key in bpy.data.materials:return bpy.data.materials[key]
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    nt=m.node_tree;nodes=nt.nodes;add=nodes.new;link=nt.links.new
    bs=nodes.get('Principled BSDF');bs.location=(370,330)
    vc=add('ShaderNodeVertexColor');vc.layer_name='Tint';vc.location=(-480,600)
    rgb=vc.outputs[0]
    def texture(path,y,linear=False):
        img=bpy.data.images.load(str(path),check_existing=True)
        if linear:img.colorspace_settings.name='Non-Color'
        nd=add('ShaderNodeTexImage');nd.image=img;nd.location=(-800,y);return nd.outputs[0]
    def mult(a,b,x,y):
        nd=add('ShaderNodeMixRGB');nd.blend_type='MULTIPLY';nd.inputs[0].default_value=1;nd.location=(x,y)
        link(a,nd.inputs[1]);link(b,nd.inputs[2]);return nd.outputs[0]
    maps={'benchprint':'benchprint','dials':'dials','tv':'testcard','needles':'needles','plates':'plates','blocks':'blocks','price':'price','storeglass':'glass_color','windows':'windows','signs':'signs','lit_signs':'signs','labels':'labels','lit_labels':'labels','portraits':'portraits','fogged':'glass_color','leaves':'leaves'}
    p=TEX/(maps.get(key,key+'_color')+'.webp')
    if key=='portraits':p=TEX/'portraits.png'
    if p.exists():rgb=mult(texture(p,325),rgb,-170,490)
    if key in UNIT:
        normal=add('ShaderNodeNormalMap');normal.location=(-100,-330)
        link(texture(TEX/(key+'_normal.webp'),-340,True),normal.inputs[1]);link(normal.outputs[0],bs.inputs['Normal'])
        channels=add('ShaderNodeSeparateColor');channels.location=(-300,30)
        link(texture(TEX/(key+'_orm.webp'),20,True),channels.inputs[0])
        link(channels.outputs[1],bs.inputs['Roughness'])
        rgb=mult(rgb,channels.outputs[0],80,340)
    else:bs.inputs['Roughness'].default_value=.59
    link(rgb,bs.inputs['Base Color'])
    if key=='needles':link(next(z for z in nodes if z.type=='TEX_IMAGE').outputs[1],bs.inputs['Alpha'])
    if key in ('festoon','glow','lamp','lit_signs','windows','lit_labels','redlamp','tv'):
        link(rgb,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.6 if key=='lamp' else .62
    if key in ('clear','fogged','storeglass'):bs.inputs['Alpha'].default_value=.23
    return m
def start(seed=561):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    random.seed(seed)
def export(name):
    # Only the material names are needed in the GLB. The full node trees use shared external maps.
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    bpy.context.view_layer.update()
    import illumination
    illumination.occlude(obs)
    target=ROOT/'art'/(name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    import bmesh
    for o in obs:
        bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
        bm.to_mesh(o.data);bm.free();o.data.update()
    for m in bpy.data.materials:
        m.use_nodes=False
        m.diffuse_color=(1,1,1,1)
    bpy.ops.export_scene.gltf(filepath=str(MODELS/(name+'.glb')),export_format='GLB',export_texcoords=True,export_normals=True,export_tangents=True,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_animations=False,export_cameras=False,export_lights=False,export_yup=True)
    print('SAVED',name,len(obs),sum(len(o.data.polygons) for o in obs),flush=True)
def layout(ob):
    idx=len(bpy.context.scene.objects)-1
    return (idx%7*7, idx//7*7, 0)
def rot(x=0,y=0,z=0):
    return Euler((radians(x),radians(y),radians(z)),'XYZ').to_matrix()
class Mesh:
    def __init__(self,name):
        self.name=name;self.vertices=[];self.faces=[];self.mats={};self.slots=[];self.uvs=[];self.tints=[];self.sm=[]
        self.offset=V((0,0,0));self.basis=Matrix.Identity(3)
    def set(self,pos=(0,0,0),rotation=None):
        self.offset=V(pos);self.basis=rotation if rotation is not None else Matrix.Identity(3)
        return self
    def face(self,points,m,normal=None,uv=None,fac=1,smooth=False):
        p=[V(v) for v in points]
        n=(p[1]-p[0]).cross(p[2]-p[0])
        if n.length<.00000001:return
        key,tint=parse(m)
        if normal is not None and n.dot(V(normal))<0:
            p.reverse();n=-n
            if uv is not None:uv=uv[::-1]
        if uv is None:
            k=max(range(3),key=lambda k:abs(n[k]))
            a,b=[(2,1),(0,2),(0,1)][k]
            s=UNIT.get(key,1)
            uv=[(v[a]/s,v[b]/s) for v in p]
        self.uvs.extend(uv)
        if key not in self.mats:self.mats[key]=len(self.mats)
        self.slots.append(self.mats[key]);self.sm.append(smooth)
        i=len(self.vertices);self.faces.append(tuple(range(i,i+len(p))))
        for v in p:
            w=self.offset+self.basis@v
            self.vertices.append(bvec(w))
            t=fac(w) if callable(fac) else fac
            self.tints.append((tint[0]*t,tint[1]*t,tint[2]*t,1.0))
    def box(self,c,d,m,b=0,R=None,fac=1,skip=()):
        c=V(c);d=V(d)*.5;b=min(min(d)*.94,b)
        if min(d)<=0:return
        def point(v):return c+(R@v if R else v)
        def side(v):return R@v if R else v
        for k in range(3):
            a=(k+1)%3;g=(k+2)%3
            da=AX[a]*(d[a]-b);db=AX[g]*(d[g]-b)
            for sign in (-1,1):
                if (k+1)*sign in skip:continue
                n=AX[k]*sign;cen=n*d[k]
                self.face([point(cen+da*u+db*w) for u,w in ((-1,-1),(1,-1),(1,1),(-1,1))],m,side(n),fac=fac)
            if not b:continue
            for i,j in itertools.product((-1,1),repeat=2):
                v=da*i+db*j;ex=AX[k]*(d[k]-b)
                self.face([point(v+AX[h]*(mag*b)+ex*end) for h,mag,end in ((a,i,-1),(a,i,1),(g,j,1),(g,j,-1))],m,side(AX[a]*i+AX[g]*j),fac=fac)
        if b:
            for i,j,k in itertools.product((-1,1),repeat=3):
                n=V((i,j,k));v=V([(d[l]-b)*n[l] for l in range(3)])
                self.face([point(v+AX[l]*b*n[l]) for l in range(3)],m,side(n),fac=fac)
    def quad(self,c,w,h,m,region=None,R=None,fac=1):
        c=V(c);a=V((w*.5,0,0));b=V((0,h*.5,0))
        if R:a=R@a;b=R@b
        u,v,uw,vh=region or (0,0,1,1)
        self.face([c-a-b,c+a-b,c+a+b,c-a+b],m,uv=[(u,1-v-vh),(u+uw,1-v-vh),(u+uw,1-v),(u,1-v)],fac=fac)
    def tube(self,a,b,r,m,n=10,r2=None,caps=True,fac=1):
        a,b=V(a),V(b);u=(b-a).normalized()
        if not u.length:return
        j=u.orthogonal().normalized();k=u.cross(j)
        vs=[j*cos(i*tau/n)+k*sin(i*tau/n) for i in range(n)]
        base=[a+v*r for v in vs];up=[b+v*(r if r2 is None else r2) for v in vs]
        for i in range(n):
            h=(i+1)%n
            self.face([base[i],base[h],up[h],up[i]],m,fac=fac,smooth=True)
        if caps:
            self.face(base,m,-u,fac=fac);self.face(up,m,u,fac=fac)
    def line(self,pts,r,m,n=8,fac=1,caps=True):
        # A continuous swept profile. At a bend we share the mitred ring, so
        # railings, wires and bent taps don't have the wedges of disconnected tubes.
        path=[]
        for pt in pts:
            v=V(pt)
            if not path or (path[-1]-v).length>.000012:path.append(v)
        if len(path)<2:return
        if len(path)==2:
            self.tube(*path,r,m,n,caps=caps,fac=fac)
            return
        loop=(path[-1]-path[0]).length<.00003
        dirs=[(b-a).normalized() for a,b in zip(path,path[1:])]
        if loop:path.pop()
        rings=[]
        last=None
        for i,v in enumerate(path):
            h=dirs[i-1] if i>0 or loop else dirs[0]
            t=dirs[min(i,len(dirs)-1)]
            avg=(h+t).normalized()
            if avg.length<.4:avg=t
            if last is None:
                x=avg.orthogonal().normalized()
            else:
                x=last.rotation_difference(avg)@x
                x=(x-x.dot(avg)*avg).normalized()
            z=x.cross(avg).normalized()
            last=avg
            diff=(h-t).normalized()
            factor=min(1.81,1/max(.1,avg.dot(t)))-1.
            row=[]
            for j in range(n):
                u=tau*j/n
                k=x*cos(u)+z*sin(u)
                row.append(v+(k+diff*(k.dot(diff)*factor))*r)
            rings.append(row)
        if loop:
            # Close planar and nonplanar paths with the smallest possible seam.
            end=rings[-1][0]
            first=rings[0]
            shift=min(range(n),key=lambda j:(end-first[j]).length)
            rings.append(first[shift:]+first[:shift])
        self.bridge(rings,m,fac,True)
        if caps and not loop:
            self.face(rings[0],m,-dirs[0],fac=fac)
            self.face(rings[-1],m,dirs[-1],fac=fac)
    def orb(self,c,d,m,n=12,l=7,R=None,fac=1):
        c=V(c);d=V(d)
        rings=[]
        for j in range(l+1):
            t=pi*(j/l-.5)
            row=[]
            for i in range(n):
                p=tau*i/n
                v=V((d.x*cos(p)*cos(t),d.y*sin(t),d.z*sin(p)*cos(t)))
                row.append(c+(R@v if R else v))
            rings.append(row)
        self.bridge(rings,m,fac,True)
    def lathe(self,c,rings,m,n=12,R=None,fac=1,caps=True):
        c=V(c);pp=[]
        for row in rings:
            y,r=row[:2];z=row[2] if len(row)>2 else r
            x0=row[3] if len(row)>3 else 0;z0=row[4] if len(row)>4 else 0
            ring=[]
            for i in range(n):
                v=V((x0+r*cos(i*tau/n),y,z0+z*sin(i*tau/n)))
                ring.append(c+(R@v if R else v))
            pp.append(ring)
        self.bridge(pp,m,fac,True)
        if not caps:return
        for ring,sign in [(pp[0],-1),(pp[-1],1)]:
            if len(ring)>2:self.face(ring,m,(R@AX[1] if R else AX[1])*sign,fac=fac)
    def bridge(self,rings,m,fac=1,smooth=False):
        n=len(rings[0])
        for a,b in zip(rings,rings[1:]):
            for j in range(n):
                k=(j+1)%n
                pp=[a[j],b[j],b[k],a[k]]
                if (a[j]-a[k]).length<.000001:pp=pp[:3]
                if (b[j]-b[k]).length<.000001:pp=[a[j],b[j],a[k]]
                self.face(pp,m,fac=fac,smooth=smooth)
    def offset_uv(self,du,dv,keys=None):
        slots={s for k,s in self.mats.items() if not keys or k in keys}
        for j,inds in enumerate(self.faces):
            if self.slots[j] in slots:
                for i in inds:
                    u,v=self.uvs[i]
                    self.uvs[i]=(u+du,v+dv)
    def finish(self,where=None):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices,[],self.faces)
        for key in self.mats:mesh.materials.append(material(key))
        if len(self.mats)>1:mesh.polygons.foreach_set('material_index',self.slots)
        mesh.polygons.foreach_set('use_smooth',self.sm)
        layer=mesh.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',[a for p in self.uvs for a in p])
        col=mesh.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='CORNER')
        col.data.foreach_set('color',[a for p in self.tints for a in p])
        mesh.update()
        # Rejoin smooth groups along coinciding surface vertices. Corner data keeps islands intact.
        if any(self.sm):
            import bmesh
            bm=bmesh.new();bm.from_mesh(mesh)
            bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if any(f.smooth for f in v.link_faces)],dist=.000025)
            bm.to_mesh(mesh);bm.free();mesh.update()
        o=bpy.data.objects.new(self.name,mesh)
        bpy.context.scene.collection.objects.link(o)
        o.location=layout(o) if where is None else bvec(where)
        return o
def rectuv(ix,iy,cols=4,rows=4,pad=.001):
    return (ix/cols+pad,iy/rows+pad,1/cols-2*pad,1/rows-2*pad)
def signuv(k):
    return json.loads((ROOT/'source/signs.json').read_text())[k]
