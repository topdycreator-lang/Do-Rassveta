"""Numbering, elevator markings, calendar and ephemera."""
from prints import *
random.seed(1970)
im=Image.new("RGB",(2048,2048),"#b0a18b")
d=ImageDraw.Draw(im)
ink='#282422'; dark='#22302f'; jade='#405a51'; paper='#efe6c7';red='#a32622'
for i in range(64):
    x=i%8*256;y=i//8*256
    if i<36:
        bg,fg=("#403124","#f7ce8c") if i%4 else ("#efe3c0","#2b2422")
        d.rectangle((x,y,x+255,y+255),bg)
        d.rounded_rectangle((x+9,y+14,x+246,y+241),18,outline=fg,width=6)
        center(d,(x+18,y+22,x+238,y+230),str(i+1),fg,1)
        continue
    if i<45:
        d.rectangle((x,y,x+255,y+255),ink)
        center(d,(x+15,y+15,x+241,y+238),str(i-35),'#ff721a',6)
        continue
    if i==45:
        d.rectangle((x,y,x+255,y+255),'#fdd132')
        d.polygon([(x+125,y+49),(x+85,y+139),(x+124,y+135),(x+104,y+199),(x+172,y+104),(x+128,y+111),(x+149,y+48)],ink)
        d.line((x+22,y+221,x+128,y+22,x+232,y+221,x+22,y+221),ink,width=9)
        continue
    if i==46:
        d.rectangle((x,y,x+255,y+255),paper)
        d.rectangle((x+5,y+5,x+249,y+65),red)
        center(d,(x+13,y+7,x+243,y+64),'ДЕКАБРЬ',paper)
        center(d,(x+15,y+64,x+241,y+195),'29',ink,1)
        center(d,(x+12,y+195,x+242,y+243),'ВТОРНИК',ink)
        continue
    if i==47:
        d.rectangle((x,y,x+255,y+255),'#f3dbc2')
        for j in range(12):
            a=j*math.pi/6;u=math.sin(a)*100;v=-math.cos(a)*100
            d.line((x+128+u*.84,y+128+v*.84,x+128+u,y+128+v),ink,5)
        continue
    lines=[['ЛИФТ','грузоподъёмность','320 кг','4 человека'],['ДЕЖУРНЫЙ','ДИСПЕТЧЕР','25-12-6'],['ШКОЛА № 6','СБОР','МАКУЛАТУРЫ','15 января'],['ПРОСЬБА','ДВЕРЬ','ЗАКРЫВАТЬ'],['Миша!','Санки у нас.','Забери!'],['ЖЭУ № 4','Горячей воды','30 декабря','не будет'],['ПРОДАМ','аккордеон','т. 13-26-9'],['СТОЙ!','НАПРЯЖЕНИЕ'],['КНИГИ','ДЛЯ ДЕТЕЙ'],['ФОТО','ЗА ЧАС'],['1998','ДОМАШНИЙ','АЛЬБОМ'],['17','ДЕПО'],['ВЫЗОВ'],['В  С'],['СЕТЬ'],['ПУСК']][i-48]
    bg,fg=(dark,paper) if i in [48,49,60,61,62,63] else (paper,ink)
    d.rectangle((x,y,x+255,y+255),bg)
    h=221/len(lines)
    for j,line in enumerate(lines):
        center(d,(x+13,y+14+h*j,x+243,y+11+h*(j+1)),line,fg if j or bg==dark else red,3 if i==52 else 0)
patina(im,.88).save(OUT/'blocks.webp',quality=95)

