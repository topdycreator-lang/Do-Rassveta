"""Blender inspection aid for multipart furniture, props and wall fittings.
This detects geometric separation, not artistic intent. Pivoting / animated 
parts, bulbs, billboards, decals, foliage, glazing and LODs may be separate.
Run blender -b asset.blend -t 2 -P contacts.py -- report.json [Mesh ...]
World coordinates in file. In a Y-up Godot model they are (x, z, -y).
"""
import bpy,sys,json,math,os
from collections import defaultdict, Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector

class Union:
    def __init__(self,n):
        self.p=list(range(n))
        self.w=[1]*n
    def root(self,i):
        p=self.p
        while p[i]!=i:
            p[i]=p[p[i]]
            i=p[i]
        return i
    def join(self,a,b):
        a,b=self.root(a),self.root(b)
        if a==b:return
        if self.w[a]<self.w[b]:a,b=b,a
        self.p[b]=a
        self.w[a]+=self.w[b]

def bbox(V):
    xyz=list(zip(*V))
    return Vector(tuple(map(min,xyz))),Vector(tuple(map(max,xyz)))
def neighbors(islands,dist):
    events=sorted((a.lo[0],i) for i,a in enumerate(islands))
    live=[]
    for x,i in events:
        a=islands[i]
        live=[j for j in live if islands[j].hi[0]+dist>=x]
        for j in live:
            b=islands[j]
            if a.lo.y>b.hi.y+dist or b.lo.y>a.hi.y+dist or a.lo.z>b.hi.z+dist or b.lo.z>a.hi.z+dist:
                continue
            yield j,i
        live.append(i)

class Island:
    def __init__(self,triangles,points,mats):
        ids=list({i for t in triangles for i in t})
        self.vertices=[points[i] for i in ids]
        self.lo,self.hi=bbox(self.vertices)
        self.mats=mats
        self.size=len(triangles)
        key={v:j for j,v in enumerate(ids)}
        self.tri=[(key[a],key[b],key[c]) for a,b,c in triangles]
        self._tree=None
    def tree(self):
        if self._tree is None:
            self._tree=BVHTree.FromPolygons(self.vertices,self.tri,all_triangles=True,epsilon=.00002)
        return self._tree
    def near(self,other,epsilon):
        lo,hi=other.lo,other.hi
        nearest=float('inf')
        for v in self.vertices:
            if v.x<lo.x-epsilon or v.y<lo.y-epsilon or v.z<lo.z-epsilon or v.x>hi.x+epsilon or v.y>hi.y+epsilon or v.z>hi.z+epsilon:continue
            co,normal,index,d=other.tree().find_nearest(v,epsilon)
            if co is not None:
                nearest=min(nearest,d)
                if d<.00005:return d
        return nearest
    def distance(self,b,search):
        small,large=(self,b) if self.size<=b.size else (b,self)
        if self.tree().overlap(b.tree()):return 0.
        d=small.near(large,search)
        if d<.00005:return d
        return min(d,large.near(small,min(search,d)))

def inspect(obj,nearby=.055,eps=.0015,threshold=.023):
    mesh=obj.data
    xyz=[obj.matrix_world@v.co for v in mesh.vertices]
    u=Union(len(xyz))
    weld={}
    for i,co in enumerate(xyz):
        key=tuple(round(x*20000) for x in co)
        u.join(weld.setdefault(key,i),i)
    for ed in mesh.edges:
        u.join(*ed.vertices)
    tris=defaultdict(list)
    mats=defaultdict(Counter)
    mesh.calc_loop_triangles()
    names=[s.material.name if s.material else "none" for s in obj.material_slots]
    for tri in mesh.loop_triangles:
        ids=tuple(tri.vertices)
        idx=u.root(ids[0])
        tris[idx].append(ids)
        mats[idx][names[tri.material_index] if names else "-"]+=1
    islands=[Island(ts,xyz,mats[key]) for key,ts in tris.items()]
    if len(islands)>6500:return dict(skipped=True,islands=len(islands))
    ids=Union(len(islands))
    arcs=[]
    for a,b in neighbors(islands,nearby):
        if ids.root(a)==ids.root(b):continue
        d=islands[a].distance(islands[b],nearby)
        if d<=eps:
            ids.join(a,b)
        elif d<=nearby:
            arcs.append((d,a,b))
    groups=defaultdict(list)
    for k,i in enumerate(islands):
        groups[ids.root(k)].append(i)
    closest=defaultdict(lambda:(float('inf'),0))
    for dist,a,b in arcs:
        i,j=ids.root(a),ids.root(b)
        if i!=j:
            closest[i]=min(closest[i],(dist,j))
            closest[j]=min(closest[j],(dist,i))
    output=[]
    vec=lambda q:[round(x,4) for x in q]
    for id,parts in groups.items():
        lo,hi=bbox([p for i in parts for p in (i.lo,i.hi)])
        if (hi-lo).length<threshold:continue
        dist,other=closest[id]
        names=sum((i.mats for i in parts),Counter())
        center=(lo+hi)*.5
        output.append(dict(cluster=id,faces=sum(i.size for i in parts),material=[a for a,_ in names.most_common(5)],godot=vec(Vector([center.x,center.z,-center.y])),lo=vec(lo),hi=vec(hi),extent=round((hi-lo).length,3),to=other if math.isfinite(dist) else None,gap_mm=round(dist*1000,2) if math.isfinite(dist) else None))
    biggest=sorted(output,key=lambda i:-i['extent'])
    return dict(islands=len(islands),clusters=len(groups),significant=len(output),parts=biggest)
if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    outpath=args[0]
    seen=set()
    results={}
    for o in bpy.context.scene.objects:
        if o.type!="MESH" or o.data in seen or args[1:] and o.name not in args[1:]:continue
        seen.add(o.data)
        results[o.name]=inspect(o)
        print(o.name,len(o.data.vertices),results[o.name].get('significant',"-"),flush=True)
    with open(outpath,"w") as f:json.dump(results,f,ensure_ascii=False,indent=1)
