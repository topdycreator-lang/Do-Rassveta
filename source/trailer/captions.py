"""Theatrical and development title tracks for 9:16. Coordinates exclude the social UI.
Run with an output folder. Requires libass in the subsequent FFmpeg command."""
from pathlib import Path
import sys
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sans,Open Sans Semibold,64,&H00FCFAF9,&H00D5C2B0,&HC010100D,&HA00B0B09,0,0,0,0,100,100,0,0,1,1.3,1.8,5,0,0,0,1
Style: Tall,Open Sans Condensed,80,&H00F3F8FC,&H00D5C2B0,&H9110100D,&H80110B06,-1,0,0,0,100,100,0,0,1,1.2,2.4,5,0,0,0,1
Style: Book,Liberation Serif,132,&H00EFF6FA,&H00D5C2B0,&HAB0D0806,&H7B0F0A07,0,0,0,0,100,100,2,0,1,1.2,2.5,5,0,0,0,1
Style: Matte,Open Sans,50,&H00151210,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def tc(t):
    m,s=divmod(round(t*100),6000)
    return f'0:{m:02d}:{s//100:02d}.{s%100:02d}'
def bgr(color):return "&H"+color[4:]+color[2:4]+color[:2]+"&"
def event(a,b,text,x,y,style="Sans",size=None,track=None,color=None,fade=(106,94),rise=0,more="",layer=3):
    fx=(rf"\move({x},{y+rise},{x},{y},0,{min(688,int(610*(b-a)))})" if rise else rf"\pos({x},{y})")+rf"\fad({fade[0]},{fade[1]})"
    if size:fx+=rf"\fs{size}"
    if track!=None:fx+=rf"\fsp{track}"
    if color:fx+=r"\1c"+bgr(color)
    rows.append("Dialogue: %s,%s,%s,%s,,0,0,0,,{%s}%s"%(layer,tc(a),tc(b),style,fx+more,text))
def rect(a,b,x,y,w,h,alpha=90,blur=0,fade=(166,120),color="0B141F",radius=0):
    r=min(radius,int(min(w,h)*.5))
    p=f"m {r} 0 l {w-r} 0 b {w} 0 {w} 0 {w} {r} l {w} {h-r} b {w} {h} {w} {h} {w-r} {h} l {r} {h} b 0 {h} 0 {h} 0 {h-r} l 0 {r} b 0 0 0 0 {r} 0"
    event(a,b,p,x,y,"Matte",color=color,fade=fade,more=rf"\alpha&H{alpha:02X}&\blur{blur}\p1",layer=1)
def mist(a,b,cy,height,alpha=125,fade=(266,293)):
    rect(a,b,515,cy,1600,height,alpha,166,fade,"08111E")
def rule(a,b,x,y,width,fade=(190,165)):
    rect(a,b,x,y,width,3,12,0,fade,gold)
def caption(a,b,txt):
    # The semi-opaque backing follows the text, clear of the right-hand controls.
    f=(62,79)
    lines=txt.split("|")
    lengths=[sum(units(c) for c in line) for line in lines]
    fs=min(69,round(816/max(lengths)))
    width=round(max(lengths)*fs)+65
    cy=472 if a>35. else (1353 if len(lines)>1 else 1382)
    rect(a,b,495,cy,width,int(fs*(.98*len(lines)+.48)),73,1.55,f,"0A1118",13)
    event(a,b,r"\N".join(lines),495,cy-3,"Sans",fs,0,"FFF9EE",fade=f,more=r"\shad0.7\bord0.7")
def units(c):
    if c in " .,?!":return .211
    if c in "жмфшщюШЮЖМ":return .636
    if c in "гтзьлсй-":return .365
    if c in "СКПНДБАТЯОРВ":return .513
    return .452
gold="FFCB80"; milky="FFF7E9"
for development in [True,False]:
    rows=[header.rstrip("\n")]
    mist(0,3.98,345,495,111,(0,247))
    if development:
        event(0,3.977,"ЧТО СДЕЛАЛА",510,221,"Tall",70,6,milky,(60,212),14)
        event(.055,3.977,"«АСТРА 6.3»",510,328,"Book",144,2,gold,(96,209),18)
        event(.168,3.977,"ЗА 20 ЧАСОВ?",510,438,"Tall",90,4,milky,(134,207),22)
        rect(.16,3.97,506,1425,755,87,64,2,(186,228),"0B121B",10)
        event(.16,3.97,"ДО APK 0.9.1  ·  С ПЕРЕРЫВАМИ",506,1421,"Tall",49,2,milky,(199,222))
    else:
        event(0,3.96,"29  ДЕКАБРЯ  1998",510,237,"Tall",52,6,gold,(180,280),15)
        rule(.1,3.96,510,296,141)
        event(.2,3.96,"Я не был дома",510,371,"Book",106,1,milky,(255,269),15)
        event(.36,3.96,"шесть лет.",510,476,"Book",118,2,milky,(281,263),21,r"\i1")
    mist(4,5.98,1190,431,119,(130,186))
    event(4,5.98,"СИРЕНЕВАЯ",500,1121,"Book",110,4,milky,(159,168),14)
    if development:
        event(4.09,5.98,"29  ДЕКАБРЯ  1998     /     23:47",500,1223,"Tall",57,3,gold,(215,164),12)
    else:
        event(4.09,5.98,"ПОСЛЕДНИЙ АВТОБУС     /     23:47",500,1223,"Tall",54,2,gold,(186,164),12)
    for begin,end,text in [
      (6.079,7.89,"Сань? Сашка!"),
      (7.94,9.163,"Вот это да."),
      (9.17,11.22,"Сколько мы с тобой|не виделись?"),
      (12.945,14.905,"Алло? Сашенька!"),
      (14.929,16.344,"Ну как ты доехал?"),
      (16.386,18.438,"Я уж думала,|вас занесло."),
      (19.397,20.649,"Муха, стоять."),
      (20.693,21.749,"Свои же!"),
      (21.814,23.467,"С приездом, Александр."),
      (23.575,25.279,"Помнишь нашу ёлку?"),
      (32.579,34.939,"Свет у тебя на кухне вижу."),
      (35.198,38.151,"Из диспетчерской|весь наш двор виден.")
    ]:caption(begin,end,text)
    mist(38.56,42.84,399,565,109,(506,416))
    event(38.61,42.843,"ДО",495,267,"Book",98,10,gold,(507,326),14)
    for x in [323,663]:rule(38.881,42.818,x,268,140,(506,330))
    event(38.75,42.843,"РАССВЕТА",500,393,"Book",159,4,milky,(523,338),18,r"\blur0.69")
    event(39.1,42.831,"ИГРА ОТ ПЕРВОГО ЛИЦА",500,533,"Tall",49,6,gold,(491,325),20)
    mist(39.38,42.79,1381,229,95,(374,319))
    event(39.47,42.834,"ANDROID     /     WINDOWS",500,1356,"Sans",48,4,milky,(438,313),15)
    event(39.64,42.834,"GODOT 4     ×     BLENDER",500,1427,"Tall",40,4,gold,(393,315),13)
    (out/("challenge.ass" if development else "story.ass")).write_text("\n".join(rows)+"\n",encoding='utf-8')

