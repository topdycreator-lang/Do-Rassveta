"""Individual window interiors, painted lettering and letterpress ephemera for 1998."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np, random, math, json
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'game/assets/materials'
rng=np.random.default_rng(1180);random.seed(94)
def patina(im,strength=1,marks=True):
    w,h=im.size
    d=ImageDraw.Draw(im)
    if marks:
        for _ in range(w*h//2200):
            x=random.randrange(w);y=random.randrange(h)
            d.line((x,y,x+random.randint(-6,6),y+random.randint(-1,4)),random.choice(['#aa997e','#bdb495','#695f51']),random.choice([1,1,2]))
    def noise(s,v):return np.asarray(Image.fromarray(rng.normal(0,v,(h//s,w//s)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
    v=noise(1,5.4)+noise(6,3.4)+noise(55,6)
    return Image.fromarray(np.clip(np.asarray(im).astype('f')+v[:,:,None]*strength,0,255).astype('uint8'))
@lru_cache(None)
def font(size,style):
    face=['open-sans/OpenSans-CondBold','liberation/LiberationSerif-Bold','liberation/LiberationSans-Regular','liberation/LiberationSerif-Italic','dejavu/DejaVuSans-Bold','liberation/LiberationSans-BoldItalic','dejavu/DejaVuSansMono'][style]
    return ImageFont.truetype('/usr/share/fonts/truetype/'+face+'.ttf',size)
def center(d,box,txt,col,sty=0):
    x,y,r,b=box
    size=int(b-y)
    while size>5:
        f=font(size,sty);l,t,w,h=d.textbbox((0,0),txt,font=f)
        if w-l<r-x and h-t<b-y:break
        size-=1
    d.text(((x+r-w-l)*.5,(y+b-h-t)*.5),txt,font=f,fill=col)
def windows():
    S=384;im=Image.new('RGB',(S*4,S*4))
    y,x=np.mgrid[:S,:S]/S
    for k in range(16):
        rand=random.Random(144+k);r=rand.random
        img=Image.new('RGB',(S,S),'#decead');d=ImageDraw.Draw(img)
        base=rand.randint(100,174)
        d.rectangle((0,0,S,S),fill=(base,)*3)
        light_x=.18+.62*r();light_y=.17+.34*r()
        d.polygon([(0,0),(S,0),(S,int(108*r())),(0,int(89*r()))],fill='#ccc3ae')
        for j in range(rand.randrange(1,4)):
            u=r()*S;v=S*(.36+.27*r());w=.15*S*r()+41
            d.rectangle((u,v,u+w,S),'#59544f')
            d.line((u-4,v-5,u+w+3,v-5),'#3e3b36',5)
            for i in range(10):d.line((u+w*r(),v,u+w*r(),v+110),'#67615b',5)
        if k%3==1:
            d.rectangle((92,214,282,334),'#404040')
            d.rounded_rectangle((102,219,272,325),13,'#f9f9ff')
        if k%3==0:
            px=light_x*S;py=light_y*S
            d.line((px,0,px,py),'#423f36',4);d.polygon([(px-17,py-7),(px+17,py-7),(px+58,py+38),(px-58,py+38)],'#8e7459')
            d.ellipse((px-50,py+31,px+51,py+48),'#ffffff')
        a=np.array(img.filter(ImageFilter.GaussianBlur(5.4))).astype('f')
        phi=x*(84+54*r())+np.sin(3.9*x+6*y)*1.6+4*np.sin(6*x)
        cur=.75+.25*np.sin(phi)+.05*np.sin(2*phi+.5)
        lace=1-.12*((np.sin(x*120)*np.cos(y*144))>.6)
        mask=(x<(.04+.37*r())-y*.096)|(x>(.52+.4*r())+y*.053)
        a=np.where(mask[:,:,None],(cur*128*lace)[:,:,None],a)*(.89+.09*cur[:,:,None])
        if k%5==1:
            a=(a*.36+108)*(.81+.12*np.sin(99*y))[:,:,None]
        a=a*(.59+.27*np.sin(x*math.pi)*np.sin(y*math.pi))[:,:,None]+(np.exp(-((x-light_x)**2+(y-light_y)**2)*12)*185)[:,:,None]
        img=Image.fromarray(np.clip(a,0,255).astype('uint8'))
        d=ImageDraw.Draw(img)
        for i in range(rand.randint(0,3)):
            px=S*r();py=S-r()*34
            d.polygon([(px-17,py-29),(px+17,py-29),(px+12,S),(px-12,S)],'#37322c')
            for j in range(10):
                ex=px+r()*96-48;ey=py-r()*115-30
                d.line((px,py-19,ex,ey),'#342f2b',3);d.ellipse((ex-9,ey-14,ex+9,ey+14),'#252925')
        im.paste(img.filter(ImageFilter.GaussianBlur(2.4)),(k%4*S,k//4*S))
    patina(im,.35,False).save(OUT/'windows.webp',quality=94)
def signs():
    im=Image.new('RGB',(2048,2048),'#6a5e4c')
    regions={}
    def area(key,loc,bg,edge=None):
        x,y,w,h=loc
        regions[key]=[(x+2)/2048,(y+2)/2048,(w-4)/2048,(h-4)/2048]
        d=ImageDraw.Draw(im);d.rectangle((x,y,x+w-1,y+h-1),bg)
        if edge:d.rectangle((x+6,y+6,x+w-7,y+h-7),outline=edge,width=3)
        return lambda rect,txt,col,sty=0:center(d,(x+rect[0]*w,y+rect[1]*h,x+rect[2]*w,y+rect[3]*h),txt,col,sty)
    ivory='#fff0c9';ink='#252932';blue='#17416a';red='#ae2e24';jade='#19615b';paper='#e8d7af'
    def panel(k,x,y,w,h,bg,fg,tx,sty=0):
        area(k,(x,y,w,h),bg,fg)((.035,.06,.965,.89),tx,fg,sty)
    panel('stop',0,0,1024,160,blue,ivory,'УЛИЦА  СИРЕНЕВАЯ')
    panel('bus',1024,0,1024,160,ink,ivory,'24    ВОКЗАЛ  —  ТЭЦ')
    panel('shop',0,160,1280,220,'#83302b',ivory,'П Р О Д У К Т Ы',1)
    panel('kiosk',1280,160,768,220,'#175660',ivory,'Союзпечать',1)
    txt=area('schedule',(0,380,512,640),paper,ink)
    txt((.03,.015,.97,.145),'СИРЕНЕВАЯ',blue,4)
    txt((.03,.15,.97,.22),'ПОСЛЕДНИЕ  РЕЙСЫ',red,4)
    for i,(a,b,c) in enumerate([('6','БОЛЬНИЦА','23:56'),('24','ТЭЦ','23:47'),('13','ВОКЗАЛ','23:50')]):
        y=.26+i*.174;txt((.05,y,.22,y+.15),a,blue,4);txt((.24,y,.64,y+.15),b,ink);txt((.65,y,.95,y+.15),c,red,0)
    txt((.06,.806,.94,.89),'С  1  ДЕКАБРЯ  1998  ГОДА',ink,2)
    txt((.04,.90,.96,.965),'Городское автобусное предприятие № 2',ink,3)
    txt=area('ny',(512,380,448,640),'#164963',ivory)
    d=ImageDraw.Draw(im)
    for i in range(57):
        x=random.randint(532,940);y=random.randint(406,1001)
        d.ellipse((x-3,y-3,x+3,y+3),'#e1d6b9')
    for i in range(4):
        y=409+i*64;w=64+i*34
        d.polygon([(736,y),(736+w,y+170),(736-w,y+170)],'#50897a',outline=ivory,width=6)
    for i in range(22):
        y=random.randint(465,761);x=736+random.randint(-1,1)*int((y-395)*.32*random.random())
        d.ellipse((x-10,y-10,x+10,y+10),random.choice(['#e05840',ivory,'#fbc34b']))
    txt((.04,.58,.96,.84),'1999',ivory,5);txt((.035,.83,.965,.97),'С Новым годом!',ivory,3)
    txt=area('event',(960,380,448,640),'#edcf86',red)
    for i,(a,sty) in enumerate([('ДОМ  КУЛЬТУРЫ',0),('«ОРБИТА»',4),('ЁЛКА',1),('ВО ДВОРЕ',0),('30 декабря',3),('в  16  часов',1),('ВХОД  СВОБОДНЫЙ',0)]):
        txt((.05,.03+i*.133,.95,.16+i*.133),a,red if i in (1,2,3) else ink,sty)
    txt=area('ad',(1408,380,320,420),paper,ink)
    for i,a in enumerate(['КУПЛЮ','лыжи','детские','с ботинками','т.  38-14-2']):
        txt((.07,.05+i*.17,.93,.21+i*.17),a,ink,1 if i<2 else 3)
    for i in range(7):d.line((1429+i*46,755,1429+i*46,800),ink,2)
    txt=area('ad2',(1728,380,320,420),'#e0dccc',ink)
    for i,a in enumerate(['РЕМОНТ','ТВ  •  ВИДЕО','с выездом','на дом','т.  72-64-3']):
        txt((.05,.04+i*.18,.95,.212+i*.18),a,blue,0 if i<2 else 2)
    panel('phone',1408,800,640,112,red,ivory,'ТЕЛЕФОН')
    panel('plate',1408,912,400,108,'#e3e2d9','#272625','О 381 КР  43',4)
    panel('route',1808,912,240,108,ivory,ink,'24',4)
    panel('street',0,1020,880,144,blue,ivory,'ул. СИРЕНЕВАЯ    8')
    panel('times',880,1020,640,144,ivory,red,'с 8 до 24')
    panel('bakery',1520,1020,528,144,ivory,red,'ХЛЕБ',1)
    panel('milk',0,1164,520,144,ivory,blue,'МОЛОКО',1)
    panel('groceries',520,1164,620,144,ivory,red,'БАКАЛЕЯ',1)
    panel('garage',1140,1164,580,144,'#405851',ivory,'ГСК  «Луч»',1)
    panel('apt',1720,1164,328,144,'#282423','#ffc976','17',1)
    for i in range(9):
        panel('floor'+str(i+1),i*132,1308,132,144,jade,ivory,str(i+1),4)
    panel('entry',1188,1308,860,144,blue,ivory,'1 ПОДЪЕЗД    кв. 1–36')
    for i,(n,txt) in enumerate([('bus_back','СОБЛЮДАЙ ДИСТАНЦИЮ'),('sale','ГАЗЕТЫ   •   ЖУРНАЛЫ'),('bread','СВЕЖИЙ  ХЛЕБ'),('ice','ОСТОРОЖНО, ГОЛОЛЁД'),('clock','МАГАЗИН  № 28'),('work','УЧАСТОК № 4'),('fires','ПОЖАРНЫЙ ПРОЕЗД'),('dump','ВЫВОЗ МУСОРА  7:00')]):
        panel(n,i%2*1024,1452+i//2*110,1024,110,ivory if i%3 else red,red if i%3 else ivory,txt)
    for i,n in enumerate(['12','14','16','18','19','20','7','9']):
        panel('no'+n,i*256,1892,256,156,'#4d3b2d',ivory,n,1)
    patina(im,.93).save(OUT/'signs.webp',quality=96)
    (ROOT/'source/signs.json').write_text(json.dumps(regions,indent=1))
if __name__=='__main__':signs();windows()
