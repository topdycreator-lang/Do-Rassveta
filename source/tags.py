from prints import *
rows=Image.new('RGB',(1024,1024),'#eee4c1')
d=ImageDraw.Draw(rows)
for n in range(32):
    x=n%4*256;y=n//4*128
    cost=['6–40','5–80','8–10','4–20','3–65','6–80','5–00','1–25','7–20','3–45','4–80','4–30','2–60','2–10','5–50','1–80','3–50','7–40','4–50','8–60','12–50','4–10','3–46','19–20'][n%24]
    d.rectangle((x+7,y+6,x+248,y+122),outline='#8d5139',width=3)
    center(d,(x+11,y+9,x+242,y+112),cost,'#2f2a41',3)
patina(rows,.75).save(OUT/'price.webp',quality=96)
