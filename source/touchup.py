"""Surface studies made from CC0 material channels plus physical wear, not facade photographs.
All references can be reconstructed from the CC0 source directory. Run after age.py.
"""
from age import source,lum,bias,fields
import materials as M, numpy as np, math, random
from PIL import Image
from materials import N,X,Y,fb,noise,blend,sat,c,grey,save,crackmap,OUT
import scipy.ndimage as nd
M.rng=np.random.default_rng(5768)
random.seed(803)
def norm_save(name,ref,a,h,r,power=1.,intensity=1.,darken=.0,trans=False):
    q=source(ref,'nor_gl')/127.5-1.
    if trans:
        q=q.transpose(1,0,2)[:,:,[1,0,2]]*c([-1,-1,1])
    grad=nd.gaussian_filter(h,.698,mode='wrap')
    dx=(np.roll(grad,1,1)-np.roll(grad,-1,1))*power
    dy=(np.roll(grad,-1,0)-np.roll(grad,1,0))*power
    n=q*c([intensity,intensity,1])+np.stack([dx,dy,dx*0],2)
    n/=np.clip(np.linalg.norm(n,axis=-1,keepdims=True),.01,None)
    ao=1-sat((nd.gaussian_filter(h,6.2,mode='wrap')-h)*1.55+darken)*.81
    orm=255*np.stack([ao,sat(r),sat(h)],axis=2)
    for ch,data,ql in [('color',a,90),('normal',(n+1)*127.5,93),('orm',orm,86)]:
        Image.fromarray(np.clip(data,0,255).astype('uint8')).save(OUT/f'{name}_{ch}.webp',quality=ql)
    print(name,flush=True)
def maps(n):
    d=source(n);l=lum(d);rou=lum(source(n,'rough'))/255.
    return d,bias(l),rou
def outdoors():
    macro,fine,run,grain=fields()
    x=source('snow_03');v3=bias(lum(x))
    d,v,w=maps('snow_02')
    h=.54+.091*v+.028*fine+.018*grain
    norm_save('snow','snow_02',c([222,225,231])+grey(7*v+fine*4.8+grain*4.8+macro*6.5),h,.43+w*.428+fine*.039,1.41,1.71)
    d,v,w=maps('snow_01')
    # Packed footprints cut into wetter snow along established walkways.
    a=c([194,195,192])+grey(v*18+fine*6.4+grain*5+v3*6.1)
    satr=sat(.27-.23*macro)
    a-=grey(satr*23)
    norm_save('ice','snow_01',a,.56+.09*v+.038*grain+.021*fine,.12+w*.384-satr*.125+v*.034,1.352,1.49)
    d,v,w=maps('worn_asphalt')
    crack=crackmap(10)
    l=lum(d)
    patch=sat((fb(3,186,.638)+fine*.061-.57)*11)
    a=c([74,79,82])+grey(9.2*v+4.1*grain+macro*4.-patch*14-crack*51)
    norm_save('asphalt','worn_asphalt',a,.549+.076*v+.029*grain-.091*patch-crack*.257,.183+w*.515+fine*.062-.271*patch,1.281,1.219)
    d,v,w=maps('asphalt_snow')
    mud=sat((v3+macro*.4)*.44+.28)
    a=blend(d*c([.966,.898,.801]),x*c([1.,.951,.876]),.691*mud)
    norm_save('slush','asphalt_snow',a,.524+.088*v+.062*v3,.219+w*.343+fine*.046+.17*mud,1.29,1.4)
    d,v,w=maps('brick_wall_09')
    oxide=sat((d[:,:,0]-d[:,:,1]-16)*.036)
    d=d*c([1.081,.847,.749])
    a=blend(d+grey(fine*5.3+macro*8.1),c([147,75,52])+grey(v*17+grain*6),oxide*.483)
    norm_save('brick','brick_wall_09',a,.526+.102*v+.018*grain,.466+w*.458,1.232,1.3)
def indoors():
    macro,fine,run,grain=fields()
    # The floor is varnished pine, the veneer on the cabinetry is less worn.
    d,v,w=maps('old_wood_floor')
    a=d.transpose(1,0,2)*c([1.63,1.65,1.67])+c([22,14,4])+grey(macro*5+fine*4)
    norm_save('boards','old_wood_floor',a,.469+.073*v.T+fine*.019,.292+.436*w.T+macro*.086,1.26,.9,trans=True)
    d,v,w=maps('american_walnut_veneer')
    a=c([214,173,123])+grey(13*v.T+1.726*fine+grain*3)
    norm_save('wood','american_walnut_veneer',a,.484+.063*v.T+fine*.011,.221+.394*w.T+macro*.043,1.36,1.021,trans=True)
    d,v,w=maps('leather_white')
    a=c([231,219,211])+grey(v*16+macro*6)
    norm_save('leather','leather_white',a,.51+.069*v,.49+.283*w+macro*.071,1.216,1.45)
    d=source('poly_wool_herringbone')
    v=bias(lum(d))
    s=source('knitted_fleece')
    q=bias(lum(s))
    save('cloth',c([230,226,217])+grey(v*13+fine*4.73+macro*8+q*3),.469+.071*v+.061*q,.797+fine*.063,1.529)
    save('wool',c([233,228,221])+grey(q*21+macro*10+grain*4.17),.498+.102*q+grain*.031,.846+fine*.078,1.841)
    # Decorative wallpaper. Shadow at the original narrow roll seams and sun bleaching.
    M.create('wallpaper')
    a=np.asarray(Image.open(OUT/'wallpaper_color.webp'),'f')
    faded=bias(lum(source('decrepit_wallpaper')))
    k=sat(faded*(-.52)-.84)
    seams=(1.-sat(np.abs((X*4+.0012*run+.5)%1.-.5)*55))
    a=blend(a,c([200,179,147])+grey(faded*8.2),.289+.32*k)+grey(faded*5+run*2.-seams*17)
    save('wallpaper',a,.528+faded*.027-k*.085+grain*.017-seams*.093,.816+fine*.04,1.395)
    # Distinct glaze, dirty cracks, faded pattern in the landing and shop tiles.
    d=bias(lum(source('dirty_tiles')))
    worn=bias(lum(source('concrete_floor_worn_02')))
    u=X*10+fine*.007;v=Y*10+fine*.007
    edge=np.minimum(abs(u-np.round(u)),abs(v-np.round(v)))
    grout=sat((.021-edge)*114)
    cracks=crackmap(16)
    tone=(np.floor(u)+np.floor(v))%2
    tint=M.rng.uniform(-1.,1.,(10,10))[(u//1%10).astype(int),(v//1%10).astype(int)]
    dirt=sat(-d*.311+macro*.179)
    chip=sat((worn*.46+.24*grain+.36*fine-.79-.91*edge)*2.)
    a=blend(c([185,166,136])+grey(grain*2.72),c([129,107,89])+grey(worn*5),tone)
    a=blend(a,c([73,65,55])+grey(worn*11),grout*.846+chip*.426+cracks*.748)
    a+=grey(fine*5.93+worn*5.1+7.7*tint+macro*5.47+d*5.2-21*dirt)
    save('tile',a,.512-grout*.20+fine*.016+worn*.023+.031*tint-.133*chip-.145*cracks,.389+fine*.069+grout*.271+.21*chip+.241*dirt+macro*.043,1.861)
    s=c([158,151,138])+grey(worn*16+macro*8+fine*7+grain*4-cracks*41)
    save('stairs',s,.485+fine*.029+grain*.017+worn*.058-cracks*.176,.733+fine*.078,1.273)
if __name__=='__main__':
    outdoors()
    indoors()
