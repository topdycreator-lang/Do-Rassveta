extends Control
## Logical canvas is 1600 × 900. The stock Godot stretch transform handles DPI.
const BODY=preload("res://assets/ui/OpenSans-Regular.ttf")
const MED=preload("res://assets/ui/OpenSans-Semibold.ttf")
const BOLD=preload("res://assets/ui/OpenSans-CondBold.ttf")
const SERIF=preload("res://assets/ui/LiberationSerif-Regular.ttf")
const ITALIC=preload("res://assets/ui/LiberationSerif-Italic.ttf")
const PHOTO=preload("res://assets/ui/final.png")
const INK=Color("203341")
const DARK=Color("0c1822")
const PAGE=Color("f0e6cf")
const PALE=Color("e7e8df")
const MUTED=Color("b3c4cd")
const GOLD=Color("fac17a")
const BRICK=Color("9b483a")
const JADE=Color("295553")
const WIDTH=1600.
const HEIGHT=900.
var game
var st
var hits=[]
var hover=Vector2(-600.,-600.)
var index=-1
var journal_tab=0
var pt=Vector2.ZERO
var knob=Vector2.ZERO
var base=Vector2(216,681)
var left=-1
var right=-1
var tap=-1
var press=""
var held=0.
var repeat_at=0.
var hover_command=""
var axis_t=0.
var focus_age=0.
var shade
var line_title=""
var signs={}
var hot_cache={}
var layout_time=0.
var pulse=0.
var seen_mode=""
var menu_alpha=1.
var labels
var paper
var no_input=0.
var heading=0.
var controller_t=0.
var logo
var info=""

func build(g):
	game=g
	st=g.story
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	signs=JSON.parse_string(FileAccess.get_file_as_string("res://assets/signs.json"))
	labels=g.lib.tex("labels")
	paper=g.lib.tex("paper_color")
	shade=GradientTexture2D.new()
	var grad=Gradient.new()
	grad.offsets=PackedFloat32Array([0.,.24,.48,.734,1.])
	grad.colors=PackedColorArray([Color(.014,.043,.073,.902),Color(.014,.043,.073,.71),Color(.014,.043,.073,.373),Color(.014,.043,.073,.078),Color(.014,.043,.073,.009)])
	shade.gradient=grad
	shade.fill_from=Vector2.ZERO
	shade.fill_to=Vector2(1.,0.)
	shade.width=512
	shade.height=4
	resized.connect(rescale)
	rescale()

func rescale():
	pt=(get_viewport_rect().size-Vector2(WIDTH,HEIGHT))*.5

func reset_focus():
	index=-1
	hits.clear()
	press=""
	tap=-1
	focus_age=0.
	no_input=.076
	if game and game.controller:index=0

func reset_touch():
	left=-1
	right=-1
	tap=-1
	knob=Vector2.ZERO
	base=Vector2(199,700)
	game.player.joy=Vector2.ZERO

func tick(dt):
	layout_time+=dt
	focus_age+=dt
	no_input=maxf(0.,no_input-dt)
	self_modulate.a=smoothstep(.609,1.,st.phone_curve) if game.mode=="puzzle" and st.page=="phone" and st.incoming_phone else 1.
	if game.controller and game.mode not in ["play","dialog"] and hits.size():
		axis_t-=dt
		var dir=game.player.stick(JOY_AXIS_LEFT_X,JOY_AXIS_LEFT_Y)
		if dir.length()>.47 and axis_t<=0.:
			cycle(Vector2(signf(dir.x),0.) if absf(dir.x)>absf(dir.y) else Vector2(0.,signf(dir.y)))
			axis_t=.274
		elif dir.length()<.3:axis_t=0.
	if press.begins_with("set/") and press.right(2)!="/0":
		held+=dt
		if held>=repeat_at:
			game.command(press)
			repeat_at=held+.112
	queue_redraw()

func at(pos):
	for i in range(hits.size()-1,-1,-1):
		if hits[i][0].has_point(pos) or (hits[i].size()>2 and hits[i][2].has_point(pos)):return hits[i][1]
	return ""

func activate():
	if game.mode in ["play","dialog","document"]:game.interact()
	elif hits.size()>0:
		game.command(hits[clampi(index,0,hits.size()-1)][1])

func cycle(dir:Vector2):
	if hits.is_empty():return
	if index<0 or index>=hits.size():index=0;return
	var c=hits[index][0].get_center()
	var best=-1
	var d=9999.
	for i in hits.size():
		if i==index:continue
		var delta=hits[i][0].get_center()-c
		var f=dir.dot(delta)
		if f<4.:continue
		var side=absf(dir.cross(delta))
		var cost=f+side*2.4+side*side/(f+20.)*.13
		if d>cost:
			best=i
			d=cost
	if best==-1:index=posmod(index+(-1 if dir.x<0. or dir.y<0. else 1),hits.size())
	else:index=best
	focus_age=0.
	hover=Vector2(-600,-600)
	game.sound.play("click",-29.,1.56)

func handle(e):
	if game.mode=="puzzle" and st.page=="shoot" and game.sites.yard.shots.input(e):return
	if e is InputEventScreenTouch:
		var q=e.position-pt
		if e.pressed:
			if not game.mobile:
				game.mobile=true
				game.set_mode(game.mode)
				return
			game.controller=false
			if game.mode=="play":
				var cmd=at(q)
				if cmd!="":game.command(cmd);return
				if q.x<667. and left<0:
					base=q.clamp(Vector2(65.-pt.x,386.),Vector2(558.,819.+pt.y))
					left=e.index
					knob=(q-base).limit_length(92.)
					game.player.joy=knob/92.
				elif right<0:right=e.index
			elif game.mode=="dialog":
				if no_input<=0.:game.command("pause" if at(q)=="pause" else "skip")
			else:
				if no_input>0.:return
				tap=e.index
				press=at(q)
				held=0.
				repeat_at=.473
				hover=q
		else:
			if e.index==left:
				left=-1
				knob=Vector2.ZERO
				base=Vector2(199,700)
				game.player.joy=Vector2.ZERO
			if e.index==right:right=-1
			if e.index==tap:
				var cmd=press
				var ok=at(q)==cmd and held<.47
				tap=-1
				press=""
				hover=Vector2(-600.,-600.)
				if ok:game.command(cmd)
		return
	if e is InputEventScreenDrag:
		var p=e.position-pt
		if e.index==left:
			knob=(p-base).limit_length(92.)
			game.player.joy=knob/92.
		elif e.index==right and game.mode=="play" and game.ignore_look<=0.:
			game.player.turn(e.relative,true)
		elif e.index==tap:hover=p
		return
	if e is InputEventMouse and e.device==InputEvent.DEVICE_ID_EMULATION:return
	if e is InputEventMouseMotion:
		if e.relative.length_squared()>.15:
			game.controller=false
			index=-1
		if game.mode=="play":
			if game.ignore_look<=0.:game.player.turn(e.screen_relative)
		else:hover=e.position-pt
		return
	if e is InputEventMouseButton and e.button_index in [MOUSE_BUTTON_LEFT,MOUSE_BUTTON_RIGHT]:
		game.controller=false
		if not e.pressed:
			press=""
			return
		if game.mode=="play" and e.button_index==MOUSE_BUTTON_LEFT:
			game.interact()
			return
		if no_input>0.:return
		if e.button_index==MOUSE_BUTTON_RIGHT:game.back();return
		if game.mode=="dialog":game.interact();return
		hover=e.position-pt
		var cmd=at(hover)
		if cmd.begins_with("set/"):
			press=cmd
			held=0.
			repeat_at=.48
		game.command(cmd)
		return
	if e is InputEventJoypadMotion:
		if absf(e.axis_value)>.35:game.controller=true
		return
	if e is InputEventJoypadButton and e.pressed:
		game.controller=true
		match e.button_index:
			JOY_BUTTON_A:activate()
			JOY_BUTTON_X:game.open_journal()
			JOY_BUTTON_B:
				if game.mode=="play":game.command("duck")
				else:game.back()
			JOY_BUTTON_START:game.back()
			JOY_BUTTON_DPAD_UP:cycle(Vector2.UP)
			JOY_BUTTON_DPAD_DOWN:cycle(Vector2.DOWN)
			JOY_BUTTON_DPAD_LEFT:cycle(Vector2.LEFT)
			JOY_BUTTON_DPAD_RIGHT:cycle(Vector2.RIGHT)
		return
	if e is InputEventKey and e.pressed:
		var key=e.physical_keycode if e.physical_keycode else e.keycode
		if key==KEY_ESCAPE and not e.echo:game.back();return
		if game.mode=="play":
			if e.echo:return
			match key:
				KEY_E,KEY_SPACE:game.interact()
				KEY_TAB,KEY_J,KEY_M:game.open_journal()
				KEY_C,KEY_CTRL:game.command("duck")
				KEY_F:game.command("hint")
				KEY_F3:game.options.fps=1-game.options.fps
			return
		if game.mode=="journal" and key in [KEY_J,KEY_M,KEY_TAB]:
			if not e.echo:game.open_journal()
			return
		if game.mode=="puzzle" and st.page=="tester":
			if key>=KEY_1 and key<=KEY_6:
				if not e.echo:game.command("pick/"+str(3+key-KEY_1))
				return
			if key in [KEY_Q,KEY_W,KEY_E]:
				if not e.echo:game.command("pick/"+str([KEY_Q,KEY_W,KEY_E].find(key)))
				return
			if key in [KEY_ENTER,KEY_KP_ENTER] and index<0:
				if not e.echo:game.command("confirm")
				return
		if game.mode=="puzzle" and st.page in ["phone","code","lock"]:
			if key>=KEY_0 and key<=KEY_9:
				if not e.echo:st.press_code(str(key-KEY_0))
				return
			if key>=KEY_KP_0 and key<=KEY_KP_9:
				if not e.echo:st.press_code(str(key-KEY_KP_0))
				return
			if key==KEY_BACKSPACE:game.command("delete");return
			if key in [KEY_ENTER,KEY_KP_ENTER] and index<0:st.answer();return
		match key:
			KEY_ENTER,KEY_KP_ENTER,KEY_SPACE,KEY_E:
				if not e.echo:activate()
			KEY_UP,KEY_W:cycle(Vector2.UP)
			KEY_TAB,KEY_DOWN,KEY_S:cycle(Vector2.DOWN)
			KEY_LEFT,KEY_A:cycle(Vector2.LEFT)
			KEY_RIGHT,KEY_D:cycle(Vector2.RIGHT)

func txt(s,x,y,sz=25,col=PAGE,font=BODY,align=0):
	s=str(s)
	var off=0.
	if align!=0:
		var w=font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x
		off=w*(.5 if align==1 else 1.)
	draw_string(font,Vector2(roundf(x-off),roundf(y)),s,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,col)

func paragraph(s,x,y,w,sz,col,font=BODY,h=1.39,center=false):
	var line=""
	var ypos=y
	for para in str(s).split("\n"):
		for word in para.split(" "):
			var next=word if line=="" else line+" "+word
			if line!="" and font.get_string_size(next,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x>w:
				txt(line,x,ypos,sz,col,font,1 if center else 0)
				ypos+=roundi(sz*h)
				line=word
			else:line=next
		txt(line,x,ypos,sz,col,font,1 if center else 0)
		line=""
		ypos+=roundi(sz*h)
	return ypos

func box(x,y,w,h,col):
	draw_rect(Rect2(x,y,w,h),col)

func border(x,y,w,h,col,t=1.):
	draw_rect(Rect2(x,y,w,h),col,false,t,true)

func roundbox(x,y,w,h,r,col):
	var style=StyleBoxFlat.new()
	style.bg_color=col
	style.set_corner_radius_all(r)
	draw_style_box(style,Rect2(x,y,w,h))

func rule(x,y,x2,y2,c,t=1.):
	draw_line(Vector2(x,y),Vector2(x2,y2),c,t,true)

func star(x,y,r,col):
	for j in range(4):
		var v=Vector2.from_angle(j*PI*.25)*r
		var p=Vector2(x,y)
		draw_line(p+v,p-v,col,1.8,true)

func active(rect,cmd):
	var k=hits.size()
	hits.append([rect,cmd])
	return rect.has_point(hover) or index==k or (press==cmd and not cmd.is_empty())

func button(x,y,w,h,cmd,text,style=0,sz=25):
	var hot=active(Rect2(x,y,w,h),cmd)
	var bg=[Color("f5e9cd"),Color("162d3a"),Color(.07,.12,.17,.69),Color(.13,.25,.29,.083),JADE][style]
	var fg=[DARK,PAGE,PALE,INK,PAGE][style]
	if hot:
		bg=GOLD if style!=3 else Color("d5c6a6")
		fg=DARK
	roundbox(x,y,w,h,5,bg)
	if style==2 and not hot:border(x+2,y+2,w-4,h-4,Color(.84,.88,.89,.181),1.3)
	if style==3 and not hot:border(x+1,y+1,w-2,h-2,Color(INK,.215),1.1)
	txt(text,x+w*.5,y+h*.5+sz*.327,sz,fg,MED,1)

func full(col):
	box(-pt.x,-pt.y,WIDTH+2*pt.x,HEIGHT+2*pt.y,col)

func card(x,y,w,h):
	roundbox(x+9,y+14,w,h,6,Color(.006,.02,.035,.46))
	roundbox(x,y,w,h,4,PAGE)
	draw_texture_rect(paper,Rect2(x,y,w,h),false,Color(1,1,1,.243))
	border(x+11,y+11,w-22,h-22,Color(INK,.297),1.3)

func sign_image(k,x,y,w,h):
	var uv=signs[k]
	draw_texture_rect_region(game.lib.tex("signs"),Rect2(x,y,w,h),Rect2(uv[0]*2048.,uv[1]*2048.,uv[2]*2048.,uv[3]*2048.))

func title_menu():
	draw_texture_rect(shade,Rect2(-pt.x,-pt.y,WIDTH+2*pt.x,HEIGHT+2*pt.y),false)
	var is_title=game.mode=="title"
	if not is_title:full(Color(.005,.021,.043,.513))
	var x=112.
	if is_title:
		txt("С И Р Е Н Е В А Я     /     1 9 9 8",x+5,148,21,GOLD,MED)
		rule(x+6,178,x+404,178,Color(PAGE,.486),1.2)
		star(x+422,178,8.2,GOLD)
		txt("До",x,281,112,PAGE,SERIF)
		txt("рассвета",x,378,126,PAGE,SERIF)
		txt("29 декабря, последний автобус",x+4,438,30,MUTED,ITALIC)
	else:
		txt("Д О   Р А С С В Е Т А",x+1,132,20,GOLD,MED)
		txt("Пауза",x-3,234,86,PAGE,SERIF)
		paragraph(st.active_task(),x,298,588,29,PALE,MED)
	var y=508 if is_title else 381
	var items=[]
	if is_title:
		if not game.saved.is_empty():items.append(["continue","Продолжить"])
		items.append(["go","Новая игра"])
	else:
		items.append(["back","Продолжить"])
		items.append(["save","Сохранить" if game.save_feedback<=0. else "Сохранено"])
	items.append(["settings","Настройки"])
	items.append(["help","Управление"])
	if is_title and not OS.has_feature("mobile"):items.append(["quit","Выйти"])
	if not is_title:items.append(["title","В главное меню"])
	for i in items.size():
		var el=items[i]
		var hot=active(Rect2(x-3,y,446,59),el[0])
		if hot or i==0:
			roundbox(x,y,401,56,5,(GOLD if hot else PAGE))
			txt(el[1],x+24,y+38,28,INK,MED)
			rule(x+343,y+28,x+372,y+28,INK,1.8)
			rule(x+363,y+20,x+372,y+28,INK,1.8)
			rule(x+363,y+36,x+372,y+28,INK,1.8)
		else:txt(el[1],x+23,y+38,27,PALE,MED)
		y+=66
	txt("23  :  47",1489,788,54,PAGE,SERIF,2)
	rule(1328,806,1489,806,Color(PAGE,.65))
	txt("Д Е К А Б Р Ь",1489,841,20,GOLD,MED,2)
	if game.mode=="pause" and game.hint_time>0. and game.save_feedback>0.:txt("Игра сохранена",x,798,20,GOLD)


func settings():
	full(Color(.012,.041,.067,.72))
	roundbox(244,61,1112,782,9,Color(.039,.092,.127,.937))
	txt("Настройки",304,150,60,PAGE,SERIF)
	txt("Д О   Р А С С В Е Т А",1295,136,18,MUTED,MED,2)
	rule(305,176,1295,176,Color(PALE,.27))
	var i=0
	for list in [[["quality","Графика",1],["dynamic","Адаптивное разрешение",0],["fps","Счётчик кадров",0],["smoothing","Оптика камеры",0],["hud","Задача на экране",0]],[["fov","Угол обзора",1],["sensitivity","Чувствительность",5],["motion","Камера при ходьбе",5],["master","Общая громкость",5],["speech","Голоса",5]]]:
		var x=306.+i*521.
		var y=218.
		for item in list:
			var key=item[0]
			var value=game.options[key]
			txt(item[1],x,y,23,MUTED,MED)
			if item[2]!=0:
				button(x,y+16,76,52,"set/"+key+"/-"+str(item[2]),"−",2,29)
				button(x+376,y+16,76,52,"set/"+key+"/"+str(item[2]),"+",2,29)
				var label=["Низкая","Средняя","Ультра"][value] if key=="quality" else str(value)+("°" if key=="fov" else " %")
				txt(label,x+227,y+51,27,PAGE,MED,1)
			else:
				button(x,y+16,452,52,"set/"+key+"/0","Вкл." if value else "Выкл.",4 if value else 2)
			y+=104.
		i+=1
	rule(305,729,1295,729,Color(PALE,.24))
	txt("Изменения сохранятся при выходе.",306,789,20,MUTED)
	button(1016,752,273,61,"back","Готово")

func help():
	full(Color(.006,.025,.044,.768))
	card(320,99,960,702)
	txt("Управление",388,196,57,INK,SERIF)
	var lines
	if game.mobile and not game.controller:
		lines=[["Ходьба","Двигай пальцем слева"],["Осмотреться","Проведи справа"],["Взаимодействие","Круглая кнопка «Действие»"],["Бег и приседание","Кнопки справа, повтор для отмены"],["Задачи и подсказки","Кнопка «Блокнот» вверху"],["Следующая реплика","Коснись экрана"]]
	elif game.controller:
		lines=[["Ходьба и обзор","Левый и правый стики"],["Действие и реплики","A"],["Бег и приседание","LB и B"],["Задачи и подсказки","X"],["Меню","Крестовина, A, B"],["Пауза","Start"]]
	else:
		lines=[["Ходьба и обзор","W A S D   /   мышь или стрелки"],["Действие и реплики","E, пробел или щелчок мыши"],["Бег и приседание","Держи Shift   /   нажми C"],["Блокнот и карта","Tab или J"],["Подсказать путь","F"],["Пауза и возврат","Esc"]]
	for i in lines.size():
		var y=267.+i*68.
		rule(389,y-36,1211,y-36,Color(INK,.163))
		txt(lines[i][0],390,y,26,INK,MED)
		txt(lines[i][1],730,y,25,JADE)
	txt("Игра сохраняется автоматически.",389,738,25,BRICK,ITALIC)
	button(953,697,255,64,"back","Понятно",1)

func confirm():
	full(Color(.006,.023,.038,.741))
	card(404,242,792,416)
	txt("Начать сначала?",800,348,56,INK,SERIF,1)
	paragraph("Текущее сохранение будет заменено.",800,422,650,28,INK,BODY,1.42,true)
	button(481,526,295,68,"back","Назад",3)
	button(810,526,303,68,"yes","Начать",1)

func touch_button(x,y,r,action,caption,on=false):
	var a=active(Rect2(x-r-4,y-r-4,r*2+8,r*2+8),action)
	draw_circle(Vector2(x,y),r,Color(.042,.069,.112,.49 if on or a else .299),true,-1,true)
	draw_arc(Vector2(x,y),r-2.,0.,TAU,64,GOLD if on else Color(PAGE,.634),2.3,true)
	txt(caption,x,y+7,22,GOLD if on else PALE,MED,1)

func inputs():
	draw_circle(base,103.,Color(.02,.047,.068,.212),true,-1.,true)
	draw_arc(base,103.,0.,TAU,64,Color(PALE,.446),2.,true)
	draw_circle(base+knob,42.,Color(PALE,.421),true,-1.,true)
	draw_arc(base+knob,43.,0.,TAU,48,Color(PALE,.628),1.7,true)
	touch_button(1438,657,87,"interact","Действие",not game.target.is_empty())
	touch_button(1269,739,62,"run","Бег",game.player.touch_run)
	touch_button(1463,473,63,"duck","Сесть",game.player.duck)
	button(1284,41,161,61,"journal","Блокнот",2,24)
	button(1466,41,85,61,"pause","II",2,26)

func tiny_text(s,x,y,sz=23,fg=PAGE,align=1):
	txt(s,x+1,y+2,sz,Color(.005,.008,.014,.9),MED,align)
	txt(s,x,y,sz,fg,MED,align)

func gameplay():
	var hud=game.options.hud>0
	if game.mobile:inputs()
	if hud and st.stage<18 and game.sites.house.flat.tilt_time<=0.:
		var title=st.active_task()
		var w=MED.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,24).x
		var verbose=game.goal_time>0. or game.session<12.
		var h=88 if verbose else 54
		var x=49
		var y=45
		roundbox(x,y,w+68,h,5,Color(.033,.073,.104,.789 if verbose else .638))
		box(x,y,4,h,GOLD)
		if verbose:txt("С Е Й Ч А С",x+25,y+29,16,GOLD,MED)
		txt(title,x+25,y+h-19,24,PALE,MED)
		if not game.mobile:
			tiny_text("X   Блокнот" if game.controller else "Tab   Блокнот",1539,78,22,PALE,2)
	if game.options.fps:
		tiny_text("%d FPS    •    %d %%" % [int(game.avg_fps),roundi(game.scale_limit*100.)],1538,142,22,GOLD,2)
	if st.show_dir>0. and st.stage<18:direction()
	var busy=game.sites.yard.shots.view>.0 or game.sites.house.flat.tilt_time>0. or st.phone_curve>.0 or game.sites.yard.tester.attention>.01 or game.sites.yard.tester.result_time>=0. or game.sites.house.flat.phone_lift>.0 or game.player.action_time>.017 or game.sites.house.riding
	var action=not game.target.is_empty() and not busy
	if not busy:
		draw_circle(Vector2(800,450),4.5 if action else 3.2,Color(DARK,.532),true,-1.,true)
		draw_circle(Vector2(800,450),3.1 if action else 2.,GOLD if action else Color(PALE,.873),true,-1.,true)
	if action:
		draw_arc(Vector2(800,450),10.,0.,TAU,24,Color(PALE,.83),1.6,true)
		var cmd=game.target.title
		var input="" if game.mobile else "A" if game.controller else "E"
		var wd=MED.get_string_size(cmd,HORIZONTAL_ALIGNMENT_LEFT,-1,26).x+51+(0 if input=="" else 53)
		roundbox(800.-wd*.5,499,wd,62,6,Color(.027,.056,.084,.817))
		var x=800.-wd*.5+22
		if input!="":
			roundbox(x-4,511,39,38,5,PAGE)
			txt(input,x+15,539,23,INK,MED,1)
			x+=54
		txt(cmd,x,540,26,PALE,MED)
	if game.hint_time>0.:
		var long=game.hint_text.length()>72
		var width=886 if game.mobile else 991
		roundbox(800-width*.5,710 if long else 771,width,126 if long else 67,7,Color(.013,.034,.063,.832))
		paragraph(game.hint_text,800,749 if long else 813,width-55,24,PAGE,MED,1.326,true)
	elif game.session<8.6 and game.elapsed<8.7:
		if game.elapsed<4.417:
			tiny_text("29 декабря 1998    ·    23:47",800,748,29,PALE)
			tiny_text("Улица Сиреневая",800,800,31,GOLD)
		elif not game.mobile:tiny_text("W A S D   —   идти        Мышь   —   осмотреться        E   —   действие",800,810,22,PALE)
		else:tiny_text("Левый палец — идти. Правый — смотреть.",800,804,24)
	elif game.player.duck and not game.mobile:tiny_text("Присев",71,817,21,GOLD,0)
	if game.session<1.24:full(Color(.015,.031,.046,1.-smoothstep(.026,1.24,game.session)))

func direction():
	var s=st.sites.by_key.get(st.objective_id())
	if s==null:return
	var rel=st.sites.target(s)-game.player.position
	var ang=angle_difference(game.player.aim,atan2(-rel.x,-rel.z))
	var screen=Vector2(800,176)
	var v=Vector2.UP.rotated(-ang)
	var a=v.orthogonal()
	draw_circle(screen,33,Color(DARK,.716))
	draw_colored_polygon(PackedVector2Array([screen+v*21.,screen-v*16.+a*11.,screen-v*9.,screen-v*16.-a*11.]),GOLD)
	tiny_text(str(roundi(rel.length()))+" м",800,241,22,PALE)

func subtitles():
	var h=154 if st.line.length()>57 else 122
	var top=823-h
	roundbox(277,top,1046,h,8,Color(.014,.034,.051,.852))
	txt(st.NAMES.get(st.speaker,""),800,top+39,24,GOLD,MED,1)
	paragraph(st.line,800,top+83,971,30,PALE,BODY,1.31,true)
	if game.mobile:button(1462,46,85,61,"pause","II",2,26)
	tiny_text("Коснись экрана" if game.mobile else "A   Дальше" if game.controller else "E   Дальше",1507,824,20,PALE,2)

func finale():
	full(Color(.012,.035,.057,.687))
	star(800,138,18,GOLD)
	rule(557,138,751,138,Color(GOLD,.625))
	rule(849,138,1043,138,Color(GOLD,.625))
	txt("До утра",800,289,103,PAGE,SERIF,1)
	txt("На кухне оставлю свет. С работы наш дом хорошо видно.",800,378,34,PALE,ITALIC,1)
	txt("С И Р Е Н Е В А Я      /      1 9 9 8",800,462,19,MUTED,MED,1)
	txt("Воспоминаний найдено  %d из %d" % [st.count(),st.MEMORIES.size()],800,538,26,PAGE,MED,1)
	button(463,636,332,74,"back","Ещё погулять",0,25)
	button(813,636,322,74,"title","Главное меню",2,25)
	txt("Конец истории",800,805,24,MUTED,ITALIC,1)


func _draw():
	if not game:return
	hits=[]
	draw_set_transform(pt)
	match game.mode:
		"title","pause":title_menu()
		"play":gameplay()
		"dialog":subtitles()
		"settings":settings()
		"help":help()
		"confirm":confirm()
		"journal":journal()
		"document":document()
		"puzzle":puzzle()
		"end":finale()




func journal():
	full(Color(.013,.032,.052,.687))
	card(172,57,1256,784)
	for i in range(3):
		button(229+i*290,102,272,63,"tab"+str(i),["Записи","План района","Вспомнилось"][i],1 if journal_tab==i else 3)
	button(1195,102,176,63,"back","Закрыть",3)
	rule(230,191,1372,191,Color(INK,.27))
	if journal_tab==0:
		for j in range(13):rule(235,278+j*36,1365,278+j*36,Color(.131,.333,.459,.099))
		txt("29 декабря 1998",234,247,28,BRICK,ITALIC)
		txt(clock_time(),1361,247,31,JADE,MED,2)
		paragraph(st.active_task(),234,328,1078,41,INK,SERIF,1.26)
		txt("В карманах",236,444,25,JADE,MED)
		paragraph(st.bag(),236,493,1080,33,INK,ITALIC)
		var log="Сошёл с последнего автобуса. Шесть лет не был дома. Мама, наверное, в ночную."
		if st.stage>=1:log="Димка дал жетон. Телефон депо — номера трёх автобусов подряд, по времени отправления."
		if st.notes.has("schedule") and st.stage<2:log="Расписание на остановке     № 6 в 23:56     /     № 24 в 23:47     /     № 13 в 23:50"
		if st.stage>=2:log="Мама на смене в депо до пяти. Просила взять чёрного чаю с корабликом. У Льва Петровича узнать код от подъезда."
		if st.stage>=5:log="Запасные лампочки в гараже № 16, кооператив «Луч». Замок открывается счётом того самого финала."
		if st.stage>=6:log="«Луч» — «Орбита»     /     По периодам  1 : 0,  1 : 2,  2 : 1. Для замка нужно по две цифры на команду."
		if st.stage==7:log="В гараже старый прибор Льва Петровича. Нужно найти по одной исправной лампочке каждого цвета и забрать коробку со стола."
		if st.stage>=8:log="Лев Петрович вынул вилку. Жёлтая лампа стоит слева от синей. Синяя — между двумя другими."
		if st.stage>=9:log="Сиреневая, дом 8, квартира 17. Код — номер дома и сразу квартира. Ключ мама оставила в нашем ящике."
		if st.stage>=11:log="Ящик 17. Ключ с красной ниткой. Пятый этаж. Надо согреться, сделать чай и перезвонить в депо."
		if st.stage>=17:log="Мама видит наш свет из диспетчерской. Надо оставить ей мандарин."
		paragraph(log,235,576,1066,28,INK,BODY,1.37)
		button(231,713,406,70,"hint","Подсказать путь",4)
		txt("Указатель появится на 36 секунд",685,757,23,JADE,BODY)
	elif journal_tab==1:map_view()
	else:
		txt("Шесть мелочей из детства",234,257,42,INK,SERIF)
		txt("%d  /  6" % st.count(),1356,252,25,BRICK,MED,2)
		var i=0
		for k in st.MEMORIES:
			var x=234+(i%2)*583
			var y=333+floor(i/2.)*162
			var revealed=st.notes.has(k)
			txt("%02d" % (i+1),x,y,21,BRICK,BOLD)
			txt(st.MEMORIES[k][0] if revealed else "Ещё не найдено",x+52,y,28,INK if revealed else JADE,MED)
			var clue=["Киоск у остановки","Хлебный отдел","У снеговика","На льду у ворот","Верстак Льва Петровича","У телефона в комнате"][i]
			paragraph(st.MEMORIES[k][1] if revealed else clue,x+52,y+38,473,20,INK if revealed else Color(INK,.66),BODY,1.27)
			i+=1

func clock_time():
	var mins=1427+int(game.elapsed/60.)
	return "%02d:%02d" % [int(mins/60.)%24,mins%60]

func map_pt(x,z):
	return Vector2(520+x*4.26,495+z*4.316)
func map_view():
	var bg=Color("d5cfb6")
	box(226,222,598,561,bg)
	for i in range(20):
		rule(228+30*i,225,228+30*i,781,Color(JADE,.084))
		if i<19:rule(228,225+30*i,822,225+30*i,Color(JADE,.084))
	border(226,222,598,561,Color(INK,.338))
	for a in [[-48.,9.,12.,60.],[48.,9.,12.,60.],[-26.,-63.,48.,12.],[4.,-33.,60.,12.],[-35.,-44.,19.,6.],[-4.,-56.,35.,6.],[-5.,35.,19.,10.],[-30.,49.,6.,2.],[-20.,45.,4.,3.],[-19.,-3.,13.,17.]]:
		var dim=Vector2(a[2],a[3])*4.26
		var origin=map_pt(a[0],a[1])-dim*.5
		draw_rect(Rect2(origin,dim),Color(INK,.27))
		draw_rect(Rect2(origin,dim),Color(INK,.74),false,1.47)
	for k in [-1,1]:rule(248,737+16*k,809,737+16*k,Color(INK,.421),3.)
	for seg in [[-30,28,30,28],[-30,-20,30,-20],[-30,28,-30,-39],[30,28,30,-20]]:
		draw_line(map_pt(seg[0],seg[1]),map_pt(seg[2],seg[3]),Color(JADE,.313),10,true)
	txt("С",782,267,23,INK,MED,1)
	rule(782,277,782,320,INK,2.)
	rule(776,290,782,277,INK,2.)
	rule(782,277,788,290,INK,2.)
	txt("Остановка",284,708,20,INK,MED)
	txt("Продукты",556,665,20,INK,MED)
	txt("Каток",413,429,19,INK,MED)
	txt("Ёлка",490,451,20,JADE,MED)
	txt("Дом № 8",552,360,22,INK,MED)
	txt("Гаражи",314,288,21,INK,MED)
	txt("С И Р Е Н Е В А Я",491,745,19,INK,MED)
	var dest=st.sites.by_key[st.objective_id()]
	var goal=st.sites.target(dest)
	var g=map_pt(goal.x,goal.z)
	draw_circle(g,15,Color(BRICK,.27))
	draw_circle(g,6,BRICK)
	var me=map_pt(game.player.position.x,game.player.position.z)
	var v=Vector2.UP.rotated(-game.player.aim)
	draw_circle(me,10,PAGE)
	draw_circle(me,7,JADE)
	draw_colored_polygon(PackedVector2Array([me+v*25.,me+v*10.+v.orthogonal()*6.,me+v*10.-v.orthogonal()*6.]),JADE)
	txt("Мой район",865,279,43,INK,SERIF)
	txt("Я здесь",908,335,23,JADE,MED)
	draw_circle(Vector2(877,326),7,JADE)
	txt("Куда идти",909,380,23,BRICK,MED)
	draw_circle(Vector2(877,372),7,BRICK)
	paragraph(st.active_task(),864,447,459,27,INK,MED,1.34)
	paragraph(st.TIPS[st.stage],864,555,472,21,INK,BODY,1.32)
	button(862,712,430,61,"hint","Показать направление",4,23)

func document():
	full(Color(.007,.023,.042,.692))
	card(378,71,844,758)
	txt(st.doc_meta,441,151,20,BRICK,MED)
	rule(441,177,1158,177,Color(INK,.327))
	match st.page:
		"schedule":
			sign_image("schedule",607,196,386,483)
		"poster":
			sign_image("event",483,210,298,435)
			paragraph(st.doc_body,811,311,303,28,INK,SERIF,1.41)
		"scores":
			txt("Кубок двора",800,250,51,INK,SERIF,1)
			draw_texture_rect(PHOTO,Rect2(506,277,588,250),false,Color(.928,.854,.702))
			txt("«Луч»     —     «Орбита»",800,574,32,BRICK,MED,1)
			txt("1 : 0          1 : 2          2 : 1",800,628,33,INK,MED,1)
			txt("На замке нужен итоговый счёт.",800,666,25,JADE,ITALIC,1)
			txt("На льду клюшка. Можно сыграть на меткость.",800,692,20,JADE,BODY,1)
		_:
			txt(st.doc_title,447,267,49,INK,SERIF)
			var written=st.page=="letter"
			if written:
				for i in range(8):rule(446,370+i*44,1154,370+i*44,Color(.167,.328,.5,.145),1.2)
			paragraph(st.doc_body,448,352,692,32 if written else 30,Color("385573") if written else INK,ITALIC if written else SERIF,1.388)
	button(658,708,284,66,"back","Взять ключ" if st.page=="letter" else "Закрыть",1)

func puzzle():
	if st.page=="shoot":
		game.sites.yard.shots.overlay(self)
		return
	if st.page=="tester":
		draw_tester()
		return
	full(Color(.011,.025,.04,.69))
	card(232,66,1136,768)
	var name={"phone":"Телефон-автомат","code":"Домофон","lock":"Замок гаража","coins":"Мелочь на чай","tea":"Бакалея","tree":"Гирлянда","mail":"Почтовые ящики","elevator":"Выбор этажа","photo":"Снимок у катка"}.get(st.page,"")
	txt(name,297,167,52,INK,SERIF)
	button(1114,115,185,65,"back","Отойти",3,24)
	rule(298,205,1298,205,Color(INK,.256))
	match st.page:
		"phone","lock","code":keypad()
		"tea":pick_tea()
		"coins":payment()
		"photo":fragments()
		"tree":coloured()
		"mail":post()
		"elevator":lift_keys()
	if st.flash!="":
		txt(st.flash,800,783,24,BRICK,MED,1)

func keypad():
	var a=st.page
	var len={"phone":5,"lock":4,"code":3}[a]
	var x=895.
	var y=337.
	roundbox(x-14,233,417,88,5,INK)
	var display=""
	for k in range(len):display+=(st.keypad[k] if st.keypad.length()>k else "–")+"  "
	txt(display.strip_edges(),x+194,295,43,GOLD,MED,1)
	for i in range(12):
		var d=str(i+1) if i<9 else ["С","0","←"][i-9]
		var cmd="delete" if i==11 else "reset" if i==9 else "num/"+d
		button(x+i%3*133,y+floor(i/3.)*74,123,65,cmd,d,3,31)
	button(x,646,389,74,"confirm",{"phone":"Набрать","code":"Вызов","lock":"Проверить"}[a],1)
	if a=="phone":
		paragraph("Номер депо",310,295,521,37,JADE,MED)
		paragraph("«Три номера, от раннего к позднему».",310,352,496,30,INK,ITALIC,1.36)
		if st.notes.has("schedule"):
			txt("ПОСЛЕДНИЕ АВТОБУСЫ",308,483,21,BRICK,MED)
			for j in range(3):
				txt(["№ 6","№ 24","№ 13"][j],310,543+j*57,29,INK,MED)
				txt(["23:56","23:47","23:50"][j],673,543+j*57,29,JADE,MED,2)
				rule(311,554+j*57,672,554+j*57,Color(INK,.194))
		else:paragraph("Расписание осталось на стенке остановки.",309,522,468,29,BRICK,BODY)
	elif a=="lock":
		txt("ГСК «Луч»   /   № 16",310,296,33,JADE,MED)
		paragraph("Сколько забил «Луч»? А «Орбита»? По две цифры на команду.",310,371,477,28,INK,BODY)
		txt("По периодам",310,564,27,BRICK,MED)
		txt("1 : 0     /     1 : 2     /     2 : 1",310,628,32,INK,MED)
	else:
		sign_image("street",304,282,484,79)
		paragraph("Сначала номер дома, сразу за ним — квартира.",305,439,499,32,INK,SERIF,1.39)
		paragraph("«Ящик наш, семнадцатый, помнишь?»",305,597,474,30,BRICK,ITALIC)


func pick_tea():
	txt("«Чёрного, Саш. С корабликом на пачке».",800,284,35,JADE,ITALIC,1)
	for i in range(3):
		var k=[2,0,1][i]
		var x=323.+i*329
		var a=active(Rect2(x,325,294,371),"pick/"+str(k))
		roundbox(x,325,294,371,5,Color(INK,.138 if a else .056))
		draw_texture_rect_region(labels,Rect2(x+41,352,212,255),Rect2(256*k,0,256,256))
		txt("Выбрать",x+147,663,27,BRICK if a else INK,MED,1)
		if a:border(x,325,294,371,BRICK,3.)

func payment():
	txt("Пачка чая      6,40 руб.",310,280,37,JADE,MED)
	txt("На прилавке  "+st.amount(st.total())+" руб.",1286,280,32,INK,MED,2)
	rule(310,309,1285,309,Color(INK,.21))
	for i in st.COINS.size():
		var value=st.COINS[i]
		var x=410.+i%5*197
		var y=413.+floor(i/5.)*145
		var radius=64. if value>=100 else 56.
		var a=active(Rect2(x-79,y-69,158,138),"pick/"+str(i))
		if st.chosen.has(i):
			draw_circle(Vector2(x,y),radius+9,JADE,true,-1,true)
		var c=Color("c0b6a1") if value>=100 or value==5 else Color("c39b57")
		if a:c=c.lightened(.29)
		draw_circle(Vector2(x+3,y+4),radius,Color(DARK,.34),true,-1,true)
		draw_circle(Vector2(x,y),radius,c,true,-1,true)
		draw_arc(Vector2(x,y),radius-6,0,TAU,48,Color("776950"),1.5,true)
		draw_arc(Vector2(x,y),radius-2,0,TAU,48,PAGE,2.,true)
		var amount=int(value/100) if value>=100 else value
		txt(str(amount),x,y+6,47,INK,SERIF,1)
		txt("руб." if value>=100 else "коп.",x,y+32,18,INK,MED,1)
	button(342,660,287,70,"reset","Убрать все",3)
	button(867,660,399,70,"confirm","Заплатить",1)

func fragments():
	txt("Выбери два фрагмента, чтобы поменять их местами.",800,266,26,INK,MED,1)
	var dim=Vector2(248.,206.)
	var size0=Vector2(PHOTO.get_width()/3.,PHOTO.get_height()/2.)
	for i in 6:
		var x=422+(i%3)*(dim.x+6)
		var y=302+floor(i/3.)*(dim.y+6)
		var j=st.photo[i]
		var region=Rect2(Vector2((j%3)*size0.x,floor(j/3.)*size0.y),size0)
		var box0=Rect2(Vector2(x,y),dim)
		var a=active(box0,"pick/"+str(i))
		draw_texture_rect_region(PHOTO,box0,region,Color(1.,.897,.713) if a or i==st.picked else Color(.854,.799,.672))
		if i==st.picked or a:draw_rect(box0,GOLD if i!=st.picked else BRICK,false,5.)
	txt("Когда снимок сложится, можно будет прочитать оборот.",800,769,24,JADE,ITALIC,1)

func coloured():
	txt("Вилка вынута. Расставь лампы слева направо.",800,267,30,INK,SERIF,1)
	txt("Жёлтая левее синей. Синяя стоит между двумя другими.",800,319,25,JADE,MED,1)
	var colors=[Color("ad3927"),Color("d6972c"),Color("316da0")]
	var names=["Красная","Жёлтая","Синяя"]
	for i in 3:
		var x=525.+i*275
		draw_circle(Vector2(x,436),67,INK,true,-1,true)
		draw_circle(Vector2(x,436),54,Color("14222b"),true,-1,true)
		if st.chosen.size()>i:
			var k=st.chosen[i]
			draw_circle(Vector2(x,435),48,colors[k],true,-1,true)
			draw_circle(Vector2(x-13,417),12,Color(PAGE,.423),true,-1,true)
			txt(names[k],x,472,18,PAGE,MED,1)
		else:txt(i+1,x,450,39,MUTED,SERIF,1)
		var a=active(Rect2(x-118,548,236,72),"pick/"+str(i))
		roundbox(x-118,548,236,72,6,colors[i] if not st.chosen.has(i) else Color(INK,.119))
		if a:border(x-118,548,236,72,INK,2.)
		txt(names[i],x,592,25,INK if st.chosen.has(i) or i==1 else PAGE,MED,1)
	button(405,663,256,65,"reset","Снять лампы",3)
	button(889,663,299,65,"confirm","Проверить",1)

func post():
	txt("Ключ на красной нитке. Наш ящик — семнадцатый.",800,265,29,JADE,ITALIC,1)
	for i in range(36):
		var x=363+(i%6)*148
		var y=302+floor(i/6.)*73
		var a=active(Rect2(x,y,139,65),"pick/"+str(i+1))
		roundbox(x,y,139,65,4,GOLD if a else [Color("526965"),Color("607472"),Color("697b72")][i%3])
		box(x+14,y+10,92,7,DARK)
		if i in [0,2,7,9,10,13,16,24,26,33,34]:box(x+21,y+12,77,10,PAGE)
		draw_circle(Vector2(x+112,y+41),11,INK)
		rule(x+112,y+35,x+112,y+47,GOLD,2.)
		txt("%02d"%(i+1),x+18,y+52,26,DARK if a else PAGE,MED)
		if i==16:rule(x+68,y+19,x+88,y+45,Color("f75a41"),5.)

func lift_keys():
	txt("Ул. Сиреневая, 8",325,302,37,INK,SERIF)
	paragraph("В кабине не более четырёх человек.",327,379,374,26,JADE,MED,1.326)
	txt("Сейчас",327,525,22,BRICK,MED)
	txt(str(st.house.lift_index+1)+" этаж",327,618,79,INK,SERIF)
	for i in range(9):
		var x=753+(i%3)*176
		var y=564-floor(i/3.)*149
		button(x,y,153,122,"pick/"+str(i),str(i+1),4 if st.house.lift_index==i else 1,39)


func draw_tester():
	var machine=game.sites.yard.tester
	if machine.attention<.784:return
	card(46,66,469,767)
	txt("ЗАПИСИ ЛЬВА ПЕТРОВИЧА",84,123,20,BRICK,MED)
	txt("Проверка ламп",81,179,46,INK,SERIF)
	rule(84,202,479,202,Color(INK,.31))
	paragraph("Каждая кнопка под шкалой проверяет две лампочки. Стрелка показывает, сколько из них исправны.",85,247,393,24,INK,BODY,1.34)
	for i in 3:
		var y=411+43*i
		var reading=st.notes.get("test"+str(i),-1)
		var sel=machine.circuit==i
		txt("№ %d  +  № %d" % machine.PAIRS[i],86,y,24,JADE if sel else INK,MED)
		rule(253,y-8,367,y-8,Color(INK,.24),1.2)
		txt("…" if sel and (machine.warmed>0. or abs(machine.needle_speed)>.61) else (str(int(reading)) if reading>=0 else "—"),457,y,28,BRICK if sel else INK,MED,2)
	rule(84,530,479,530,Color(INK,.31))
	paragraph("Выбери по одной целой лампочке каждого цвета.",85,573,391,26,INK,ITALIC,1.3)
	for i in 9:
		var key=i<3
		var obj=machine.switches[i] if key else machine.lamps[i-3]
		var at=obj.to_global(Vector3(0.,0.,.031 if key else .082))
		var p=game.camera.unproject_position(at)-pt
		var r=51. if key else 78.
		var rect=Rect2(p-Vector2(r,r),Vector2(r+r,r+r))
		var on=active(rect,"pick/"+str(i))
		var pin=machine.base.to_global(Vector3(obj.position.x,obj.position.y+(.096 if key else -.119),.055))
		var xy=game.camera.unproject_position(pin)-pt
		var sz=Vector2(52. if key else 67.,48.)
		var paper_tag=Rect2(xy-sz,sz*2.)
		hits[-1].append(paper_tag)
		on=on or paper_tag.has_point(hover)
		var chosen=i==machine.circuit if key else st.chosen.has(i-2)
		if on or chosen:
			draw_arc(p,r-3.,0.,TAU,54,Color(DARK,.66),7.,true)
			draw_arc(p,r-3.,0.,TAU,54,GOLD if chosen else PAGE,3.8,true)
		if chosen and not key:
			var dot=p+Vector2(49,-58)
			draw_circle(dot,19.,JADE,true,-1.,true)
			draw_arc(dot,19.,0.,TAU,32,PAGE,2.,true)
			rule(dot.x-9,dot.y,dot.x-2,dot.y+7,Color.WHITE,3.)
			rule(dot.x-2,dot.y+7,dot.x+10,dot.y-7,Color.WHITE,3.)
	button(84,642,393,69,"confirm","В коробку   ·   "+str(st.chosen.size())+" / 3",4,24)
	button(84,730,180,61,"reveal","Подсказка",3,22)
	button(276,730,201,61,"back","Отойти",3,22)
	var info=st.flash
	if info=="" and not game.mobile and not game.controller:info="Q  W  E   Проверить        1 – 6   Выбрать        Enter   В коробку"
	if info!="":
		var width=MED.get_string_size(info,HORIZONTAL_ALIGNMENT_LEFT,-1,24).x+51
		roundbox(1037.-width*.5,798,width,62,7,Color(.02,.05,.077,.882))
		txt(info,1037,838,24,GOLD if st.flash!="" else PALE,MED,1)

