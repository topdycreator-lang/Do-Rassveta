"""Street furniture anchors shared by the CPU contact bake, physics and GDScript."""
import json,math,random
from pathlib import Path
base=Path(__file__).resolve().parents[1]
r=random.Random(320);f=r.uniform
trees=[]
def tree(x,z,h=1,k=None):
    trees.append([k if k!=None else r.choice([0,1]),round(x,3),round(z,3),r.randrange(359),round(h,3)])
for s in [-1,1]:
    for i in range(11):
        tree(s*f(33.9,35.8),-21+i*5.73,f(.84,1.27))
    for i in range(10):
        tree(s*f(20.9,24.2),-15+i*4.08,f(.61,1.22),r.choice([0,1,2]))
    for i in range(6):
        tree(s*f(36,42),41+i*1.39,f(.53,1.07))
for x in [-53,-44,-37,-31,-25,-16,-10,-3,3,11,17,26,33,39,43,51,58]:tree(x,f(61.46,62.06),f(.86,1.38))
for x in [-49,-41,-34.91,-27.63,-17.53,-13.7,-8.27,2.1,9.16,17,24,36,41,45,56]:tree(x,f(44.71,46.21),f(.86,1.22))
for x,z in [(-26,41),(-20,36),(-14,21),(-13,5),(-9,-5),(-15,-9),(8,-12),(10,-13),(17,-12),(15,-6),(10,19),(19,12),(-4,21),(1,13),(-4,14),(1.09,-14.53),(24,-21),(21,-24),(17,-24),(-15,-23),(-39,-26),(-35,-31),(-40,-37),(27,34),(20,38),(12,39),(10,33)]:
    tree(x,z,f(.73,1.26))
for i in range(16):tree(f(-48,47),f(-52.9,-47.6),f(.89,1.42))
cars=[]
for x,z,angle,c in [(-17,51.58,88,0),(-9.75,51.31,93,2),(2,51.38,-91,4),(16,51.48,-93,3),(-40,61.9,90,1),(2,62,90,3),(-23,61.57,-88,2),(24,61.8,90,5),
(-22,32,-11,5),(-18.4,32,3,3),(-25.7,31.94,-3,2),(18.61,31.86,178,4),(6,32,6,0),(10,32,173,2),(14,32,186,1),
(-26.93,-5,7,1),(-26,8,-9,4),(26,-11,1,3),(26,5,-5,1),(25.9,14,1,5),(-12,-23.9,92,2),(12,-23.77,-90,4),(20,-23.78,-92,5),(-19,-24,89,4),(-27.5,-31,6,2),(-29,-36,180,0)]:
    cars.append([c,x,z,angle])
def clear(x,z):
    if -26.3<x<-11.75 and -12.02<z<6.5:return False
    for c,cx,cz,angle in cars:
        a=math.radians(angle)
        if abs((x-cx)*math.cos(a)-(z-cz)*math.sin(a))<1.59 and abs((z-cz)*math.cos(a)+(x-cx)*math.sin(a))<2.8:return False
    if -45<x<-25 and -48.4<z<-40:return False
    return True
trees=[t for t in trees if clear(t[1],t[2])]
data=dict(trees=trees,cars=cars)
for dest in [base/'source/layout.json',base/'game/assets/layout.json']:dest.write_text(json.dumps(data,indent=1))
