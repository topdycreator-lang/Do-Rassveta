"""Dial inserts for both phones and a local test transmission. Printed from source."""
from prints import *
from math import sin,cos,pi,tau
S=1024
ink='#252317'; ivory='#ede4ce'; ruby='#602709'; blue='#253646'
im=Image.new("RGB",(S,S),ivory)
d=ImageDraw.Draw(im)
for j,s in enumerate(["1","2","3","4","5","6","7","8","9","0","С","↻","М","ЛИНИЯ","А","П"]):
    x=j%8*128;y=j//8*128
    d.rectangle((x,y,x+127,y+127),fill=ivory)
    center(d,(x+18,y+13,x+110,y+115),s,ink,4)
def serial(x,y,w,h,top,number,bg=ivory,fg=blue):
    d.rectangle((x,y,x+w-1,y+h-1),bg,outline=fg,width=4)
    d.rectangle((x+10,y+9,x+w-11,y+h-9),bg,outline=fg,width=2)
    if top:
        center(d,(x+15,y+14,x+w-15,y+h*.42),top,fg,4)
        center(d,(x+19,y+h*.46,x+w-19,y+h-19),number,fg,0)
    else:center(d,(x+14,y+12,x+w-14,y+h-12),number,fg,4)
serial(0,256,512,256,'ТЕЛЕФОН','  3-14-09  ',ivory,ruby)
serial(512,256,512,256,'МЕСТНАЯ СВЯЗЬ','1 ЖЕТОН  •  2 МИН', '#d2c7a6',blue)
serial(0,512,512,128,'','ОПУСТИТЕ ЖЕТОН','#c5b794')
serial(512,512,512,128,'','СДАЧА НЕ ВЫДАЁТСЯ','#ccb792')
serial(0,640,512,128,'','ПОЛЮС   61 Ц  285','#363632','#b6a57b')
serial(512,640,512,128,'','ГОСТ  9024-77','#ab9f87','#363632')
serial(0,768,256,256,'БАТАРЕЯ','4,5 В','#ccbe90','#6a2a19')
serial(256,768,256,256,'ТЕСТ','3,5 В','#d5d5c9','#233c3c')
serial(512,768,256,256,'БЛОК','БП-4','#6c8687','#ecdeb7')
serial(768,768,256,256,'КОНТРОЛЬ','ЛАМП','#d2c5a5','#543315')
patina(im,.67,False).save(OUT/'dials.webp',quality=97)
def signal():
    W,H=1280,960
    slate=Image.new("RGB",(W,H),'#535861')
    d=ImageDraw.Draw(slate)
    for i in range(-80,W,80):d.line((i,0,i,H),'#b2b1ab',3)
    for i in range(-80,H,80):d.line((0,i,W,i),'#b2b1ab',3)
    for x in range(0,W,80):
        for y in [0,H-48]:
            d.rectangle((x,y,x+80,y+48),'#f1e7db' if (x+y)//80%2 else '#29292a')
    for y in range(48,H-48,80):
        for x in [0,W-47]:d.rectangle((x,y,x+46,min(H-49,y+80)),'#ede1ca' if (x+y)//80%2 else '#121821')
    d.ellipse((220,60,1060,900),'#ede1cf','#0e1016',5)
    d.ellipse((229,69,1051,891),'#a6a8b1','#252737',3)
    # Alignment marks and the two side targets.
    for x in (132,W-132):
        for y in (159,H-159):
            d.ellipse((x-78,y-78,x+78,y+78),'#222226','#ddd7c3',5)
            for i in range(1,8):
                r=67-8*i
                d.ellipse((x-r,y-r,x+r,y+r),outline='#cbc2a8',width=2)
            d.line((x,y-75,x,y+75),'#dcd5bd',2)
            d.line((x-75,y,x+75,y),'#dcd5bd',2)
    palette=['#dcd8c7','#cfc352','#6abeb5','#4cac5f','#c571b2','#c94c41','#4265ac','#151521']
    d.rectangle((82,277,W-82,427),'#161720')
    for i,c in enumerate(palette):d.rectangle((88+i*138,284,88+(i+1)*138,420),c)
    d.rectangle((385,150,895,256),'#12151b')
    center(d,(404,166,874,240),'ПТЦ   4',ivory,6)
    d.rectangle((117,443,1163,527),'#dddccf')
    for i in range(10):
        for x in range(125+103*i,125+103*(i+1),22-2*i):d.rectangle((x,448,x+10-i,522),'#15151b')
    for j in range(12):
        c=round(239-j*20.8)
        d.rectangle((124+86*j,548,124+86*(j+1),636),(c,c,c))
    d.rectangle((370,653,910,765),'#12151b')
    center(d,(390,662,890,746),'СНЕЖСК',ivory,4)
    d.line((510,803,770,803),'#1a1b22',6)
    d.line((640,768,640,857),'#1a1b22',6)
    slate=slate.filter(ImageFilter.GaussianBlur(1.43))
    slate.save(OUT/'testcard.webp',quality=95)
if __name__=="__main__":signal()

