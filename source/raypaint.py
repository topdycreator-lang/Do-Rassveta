"""Cosine-weighted hemisphere occlusion and soft local penumbra for static meshes."""
import math,sys,os,time
from pathlib import Path
import numpy as np
import scipy.ndimage as nd
from PIL import Image
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
OUT=Path(__file__).resolve().parents[1]/'game/assets/bakes'
OUT.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(763011)
samples=int(os.environ.get('BAKE_SAMPLES',24))
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(norm(x)[:,None],1.e-7)
def packed(quads,n):
    # Rotate the rectangular face charts and rack them in descending height.
    w=.5*(norm(quads[:,1]-quads[:,0])+norm(quads[:,2]-quads[:,3]))
    h=.5*(norm(quads[:,2]-quads[:,1])+norm(quads[:,3]-quads[:,0]))
    trans=w<h
    uu=np.where(trans,h,w)
    vv=np.where(trans,w,h)
    order=np.argsort(-vv)
    density=np.sqrt((n-8)**2/np.sum(uu*vv))*.936
    density=min(density,(n-9)/np.max(uu))
    guard=3
    for _ in range(50):
        ext=np.maximum(np.ceil(np.column_stack((uu,vv))*density).astype(int)+1,3)
        coords=np.empty_like(ext)
        x=0;y=8
        top=0
        for i in order:
            a,b=ext[i]
            if x+a+2*guard>n:
                y+=top+2*guard;top=0;x=0
            coords[i]=x+guard,y+guard
            x+=a+2*guard
            top=max(b,top)
        if top+y+2*guard<=n:break
        density*=.956
    assert y+top+2*guard<=n,'requested too many surface islands'
    return trans,coords,ext,guard,density
def shade(scene,pts,normals,lamps,rays=24,offset=.003):
    out=[]
    k=np.arange(rays,dtype='f')
    elev=np.sqrt((k+.48)/rays)
    rad=np.sqrt(np.clip(1.-elev**2,0.,1.))
    for start in range(0,len(pts),16400):
        p=pts[start:start+16400].astype('f')
        n=normals[start:start+16400].astype('f')
        p+=n*offset
        count=len(p)
        dx=unit(np.cross(n,np.where(np.abs(n[:,1:2])>.927,np.array([1.,0.,0.],'f'),np.array([0.,1.,0.],'f'))))
        dy=np.cross(n,dx)
        rng_angle=rng.uniform(-np.pi,np.pi,(count,1)).astype('f')+k*2.3999633
        vec=(dx[:,None]*(np.cos(rng_angle)*rad)[:,:,None]+dy[:,None]*(np.sin(rng_angle)*rad)[:,:,None]+n[:,None]*elev[:,None]).reshape(-1,3)
        d=scene.run(np.repeat(p,rays,axis=0),np.ascontiguousarray(vec,'f'),query='DISTANCE').reshape(count,rays)
        contact=np.mean(np.exp(-1.68*d)*.697+np.exp(-7.3*d)*.347,axis=1)
        v=np.clip(1.034-1.071*contact**.83,.129,1.)
        if len(lamps):
            delta=lamps[None,:,:3]-p[:,None]
            d2=np.sum(delta*delta,axis=2)
            weight=np.maximum(0,(n[:,None]*delta).sum(axis=2))/(.29+np.power(d2,1.52))
            idx=np.argmax(weight,axis=1)
            f=np.minimum(np.max(weight,axis=1)*7.8,1.)
            b=lamps[idx]
            nr=7 if rays>=20 else 4
            vec=(b[:,:3]-p)[:,None,:]+rng.uniform(-1.,1.,(count,nr,3)).astype('f')*b[:,None,3:]
            d=scene.run(np.repeat(p,nr,axis=0),np.ascontiguousarray(vec.reshape(-1,3),'f'),query='DISTANCE').reshape(count,nr)
            v*=1.-.331*np.mean(d<.994,axis=1)*f
        out.append(v)
    return np.concatenate(out) if out else np.array([],'f')
def generate(src):
    start=time.monotonic()
    key=src.stem
    data=np.load(src)
    points,tri,faces,normals,lights,n=[data[i] for i in ('points','triangles','faces','normals','lights','n')]
    n=int(n)
    scene=EmbreeScene()
    model=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    iv=np.where(faces[:,1]==4)[0]
    inds=faces[iv,:1]+np.arange(4)
    qu=points[inds]
    a=qu[:,1]-qu[:,0];b=qu[:,3]-qu[:,0]
    area=norm(np.cross(a,b))
    # Curved trim and thin bevels need no more than a corner interpolation.
    size_guess=.117*np.sqrt(np.sum(area))/max(1,n/122.)
    lo=max(.018,min(.094,size_guess*.349))
    yes=(np.minimum(norm(a),norm(b))>lo)&(area>lo**2*2.)
    iv=iv[yes];inds=inds[yes];qu=qu[yes]
    uv=np.empty((len(points),2),'f');uv[:]=[(4./n),1.-4./n]
    # Keep a nonzero gradient on the white patch. Otherwise anisotropic drivers
    # can produce undefined samples when UVs are compressed on import.
    j=np.repeat(faces[:,0],faces[:,1])
    angle=math.tau*(np.arange(len(points))-j)/np.repeat(faces[:,1],faces[:,1])
    uv+=np.column_stack([np.cos(angle),np.sin(angle)])*(1.297/n)
    val=np.ones(len(points),'f')
    small=np.ones(len(points),bool)
    small[inds.ravel()]=False
    centers=np.add.reduceat(points,faces[:,0],axis=0)/faces[:,1,None]
    q=points[small]
    mid=np.repeat(centers,faces[:,1],axis=0)[small]
    q=q+unit(mid-q)*np.minimum(.0071,norm(mid-q)*.189)[:,None]
    ns=np.repeat(normals,faces[:,1],axis=0)[small]
    val[small]=np.clip(.22+.846*shade(scene,q,ns,[],min(14,samples),.0011),.213,1.)
    sheet=np.ones((n,n),'f')
    if len(iv):
        transpose,coords,ext,guard,density=packed(qu,n)
        print('Baking',key,'charts',len(iv),'px/m',round(float(density),1),'small',small.sum(),flush=True)
        chunk=[];chsz=0
        def flush():
            if not chunk:return
            pts=np.concatenate([q[0] for q in chunk])
            nrm=np.concatenate([q[1] for q in chunk])
            values=shade(scene,pts,nrm,lights,samples)
            i=0
            for pts,nn,x,y,w,h in chunk:
                part=values[i:i+len(pts)].reshape(h,w)
                i+=len(pts)
                rad=.645 if min(w,h)<7 else .847 if density<58 else .99
                area=nd.gaussian_filter(part,rad,mode='nearest')
                area=np.minimum(area,part*.31+area*.73)
                sheet[y-guard:y+h+guard,x-guard:x+w+guard]=np.pad(area,guard,mode='edge')
            chunk.clear()
        for i,f in enumerate(iv):
            x,y=coords[i];w,h=ext[i]
            planar=np.array([[0,0],[1,0],[1,1],[0,1]],'f')
            if transpose[i]:planar=planar[:,::-1]
            tex=(coords[i]+.5+planar*(ext[i]-1))/n
            tex[:,1]=1.-tex[:,1]
            uv[inds[i]]=tex
            u,v=np.meshgrid(np.linspace(.042/(w-1),1.-.042/(w-1),w,dtype='f'),np.linspace(.042/(h-1),1.-.042/(h-1),h,dtype='f'))
            if transpose[i]:u,v=v,u
            u=u.reshape(-1,1);v=v.reshape(-1,1)
            a,b,c,d=qu[i]
            pts=(a+(b-a)*u)*(1.-v)+(d+(c-d)*u)*v
            chunk.append((pts,np.broadcast_to(normals[f],pts.shape),x,y,w,h))
            chsz+=len(pts)
            if chsz>200000:flush();chsz=0
        flush()
    Image.fromarray(np.uint8(np.clip(sheet*255.,0.,255.))).save(OUT/(key+'.webp'),method=4,quality=95)
    np.savez(src,uv=uv,vertex=val)
    print('BAKED',key,n,'px',round(float(sheet.mean()),3),'avg',round(time.monotonic()-start,1),'sec',flush=True)
if __name__=='__main__':
    for file in sys.argv[1:]:generate(Path(file))

