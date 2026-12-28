import random,math
from prints import *
random.seed(1988)
size=256
im=Image.new('RGB',(2048,2048),'#ddd6be')
d=ImageDraw.Draw(im)
ivory='#fff0cd';blue='#244464';red='#b63827';dark='#42291c';jade='#176957';amber='#eed068';ink='#1a212a'
items=[
('ЧАЙ','ЧЁРНЫЙ • 50 г',red,ivory,'boat'),('ЧАЙ','ЗЕЛЁНЫЙ • 50 г',jade,ivory,'boat'),('ЧАЙ','ЧЁРНЫЙ • 50 г',blue,amber,'leaf'),('МОЛОКО','2,5%   •   1 л',ivory,blue,'drop'),('КЕФИР','СВЕЖИЙ',ivory,jade,'drop'),('МАСЛО','СЛИВОЧНОЕ',amber,blue,'flower'),('САХАР','ПЕСОК',ivory,red,'cubes'),('СОЛЬ','ПОВАРЕННАЯ',blue,ivory,'cubes'),
('РИС','1 кг',jade,amber,'leaf'),('ПШЕНО','1 кг',red,amber,'leaf'),('МУКА','ВЫСШИЙ СОРТ',ivory,red,'leaf'),('ХЛОПЬЯ','ОВСЯНЫЕ',blue,ivory,'sun'),('ПЕЧЕНЬЕ','К ЧАЮ',amber,red,'flower'),('СУШКИ','ВАНИЛЬНЫЕ',red,ivory,'sun'),('КАКАО','100 г',dark,ivory,'drop'),('КИСЕЛЬ','КЛЮКВЕННЫЙ',ivory,red,'flower'),
('БАЙКАЛ','ЛИМОНАД',jade,ivory,'sun'),('СОК','ЯБЛОЧНЫЙ',ivory,jade,'leaf'),('МОРС','ВИШНЯ',red,amber,'drop'),('МОЛОКО','СГУЩЁННОЕ',blue,ivory,'drop'),('ШПРОТЫ','В МАСЛЕ',dark,amber,'boat'),('ГОРОХ','ЗЕЛЁНЫЙ',jade,ivory,'leaf'),('КИЛЬКА','В ТОМАТЕ',red,ivory,'boat'),('КОФЕ','ВОСТОЧНЫЙ',amber,dark,'sun'),
('ВЕСТИ','29 ДЕКАБРЯ',ivory,ink,'text'),('СПОРТ','ДО СИХ ПОР!',red,ivory,'text'),('ОГОНЁК','№ 12 • 1998',blue,ivory,'text'),('ДОСУГ','КАССЕТЫ',jade,ivory,'text'),('ПИСЬМА','НЕ ЗАБУДЬ',ivory,blue,'text'),('ПРОГРАММА','1 — 7 ЯНВАРЯ',amber,red,'text'),('ГОРИЗОНТ','КИНО И ТВ',red,ivory,'text'),('ВЕЧЕР','ВЫПУСК № 45',ivory,ink,'text')]
for n,(t,sub,bg,fg,sym) in enumerate(items):
    x=n%8*256;y=n//8*256
    def rect(a,b,c,e,col):d.rectangle((x+a,y+b,x+c,y+e),col)
    def poly(points,col):d.polygon([(x+a,y+b) for a,b in points],col)
    def circle(cx,cy,r,col):d.ellipse((x+cx-r,y+cy-r,x+cx+r,y+cy+r),col)
    rect(0,0,255,255,bg)
    for f in (6,12):d.rectangle((x+f,y+f,x+255-f,y+255-f),outline=fg,width=2)
    rect(14,16,242,66,fg)
    center(d,(x+16,y+17,x+240,y+65),t,bg,1 if n<24 else 0)
    center(d,(x+13,y+203,x+243,y+237),sub,fg,0)
    if sym=='boat':
        circle(125,137,62,fg);circle(125,137,57,bg)
        poly([(64,163),(189,163),(161,183),(92,183)],fg)
        poly([(122,155),(122,86),(72,155)],fg);poly([(130,155),(178,155),(130,97)],fg)
        poly([(121,93),(121,77),(160,84)],amber)
    elif sym=='cubes':
        for i in range(3):
            u=73+i*55;v=125+i%2*26
            poly([(u-26,v),(u,v-30),(u+26,v),(u,v+30)],fg)
    elif sym=='text':
        for i in range(9):
            for j in range(3):
                a=21+j*74;rect(a,78+13*i,a+random.randint(41,69),84+13*i,fg)
        rect(24,94,158,187,fg);circle(92,140,35,bg)
    elif sym=='drop':
        circle(127,148,43,fg);poly([(84,146),(127,77),(170,146)],fg);circle(109,151,7,bg)
    else:
        for j in range(10):
            a=j*.6283
            circle(128+39*math.sin(a),136+39*math.cos(a),18 if sym!='sun' else 8,fg)
        circle(128,136,29,fg);circle(128,136,19,bg)
for n in range(32,64):
    x=n%8*256;y=n//8*256
    if n<41:text=str(n-31)
    elif n==41:text='0'
    elif n==42:text='В'
    elif n==43:text='С'
    elif n==44:text='17'
    elif n<50:text=['16','18','19','20','21'][n-45]
    else:text=['ЛУЧ','12','14','16','18','ЛЁД','4','3','1:0','1:2','2:1','88','8','№ 8'][n-50]
    bg=ink if n<44 else dark if n<50 else '#293b40'
    fg=ivory if n<44 else amber if n<50 else '#ffefdd'
    d.rectangle((x,y,x+255,y+255),bg)
    d.rectangle((x+8,y+8,x+247,y+247),outline=fg,width=4)
    center(d,(x+16,y+16,x+240,y+240),text,fg,6 if n<44 else 1 if n<50 else 0)
patina(im,.77).save(OUT/'labels.webp',quality=94)
