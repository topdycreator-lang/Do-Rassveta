"""Weathered plates, with serials local to this fictional district."""
from prints import *
ink="#282527"
im=Image.new("RGB",(2048,1024),"#c5c4b9")
d=ImageDraw.Draw(im)
random.seed(290)
for i in range(32):
    x,y=(i%4)*512,i//4*128
    d.rounded_rectangle((x+5,y+5,x+505,y+122),10,fill=random.choice(["#d7d6cb","#eee7d8","#e2dbcb"]),outline=ink,width=6)
    d.line((x+395,y+5,x+395,y+122),ink,width=4)
    letter=lambda:random.choice("АВЕКМНОРСТУХ")
    center(d,(x+19,y+17,x+386,y+109),f"{letter()} {random.randrange(101,998)} {letter()}{letter()}",ink)
    center(d,(x+403,y+10,x+498,y+83),"31",ink)
    center(d,(x+407,y+83,x+462,y+113),"RUS",ink)
    for j,c in enumerate(["#f7f0e1","#284375","#9c3633"]):d.rectangle((x+464,y+86+j*7,x+492,y+93+j*7),c)
    for k in [16,492]:d.ellipse((x+k-4,y+60,x+k+4,y+68),fill=ink)
patina(im,1.46).save(OUT/'plates.webp',quality=95)
