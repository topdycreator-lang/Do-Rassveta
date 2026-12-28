extends RefCounted
## Lev's workbench. The camera approaches an actual instrument, so the control
## positions on screen always follow the mesh and the current aspect ratio.
var g
var s
var st
var base
var tray
var cell
var cell_plug
var pointer
var lamps=[]
var taken=[]
var switches=[]
var original=[]
var attention=0.
var result_time=-1.
var meter=0.
var needle_speed=0.
var circuit=-1
var warmed=0.
var mounted=false
var mount_time=0.
var good_mask=0
var world_pt
const PAIRS=[[1,2],[2,3],[4,6]]
const GOOD=[2,3,4]
const NAMES=["жёлтая","синяя","красная"]
const DESK=Vector3(.774,1.4285,-5.375)
const HOME=Vector3(-.201,-.262,.085)

func build(yard):
	g=yard.game
	s=yard.sites
	st=g.story
	var w=yard.w
	var parent=yard.workshop
	var origin=s.GARAGE
	world_pt=origin+DESK
	base=w.place("Tester",world_pt,0,parent)
	pointer=w.place("MeterPointer",Vector3(-.295,.092,.1163),0.,base)
	pointer.rotation.z=.87
	cell=w.place("DryCell",origin+Vector3(-1.184,1.610,-2.899),1.436,parent)
	cell_plug=w.place("DryCell",HOME,0,base)
	cell_plug.visible=false
	tray=w.place("LampTray",origin+Vector3(-.003,1.030,-5.22),-.043,parent)
	yard.lamp_crate=tray
	s.spot("cell","Взять плоскую батарейку",cell.position+Vector3(.014,.02,0),2.13,.403)
	s.spot("tester","Осмотреть прибор",world_pt+Vector3(-.057,.029,.145),2.61,.64)
	s.spot("case","Осмотреть коробку",tray.position+Vector3(0,.098,.058),2.27,.308)
	for k in 3:
		var b=w.place("TestPush",Vector3(-.422+.127*k,-.129,.072),0,base)
		switches.append(b)
		var sample=w.place("TestBulb"+str(k),Vector3((k-1)*.166,.094,-.058),0,tray)
		sample.visible=false
		sample.rotation.z=[1.825,-1.47,.118][k]
		taken.append(sample)
	for k in 6:
		var pos=Vector3(-.009+.187*(k%3),.163-.274*floor(k/3.),.114)
		var lamp=w.place("TestBulb"+str(k%3),pos,0.,base)
		lamp.rotation.z=[.017,-1.763,2.025,-2.962,1.053,-.711][k]
		# Each hand-painted globe gets a different section of the chipped lacquer.
		for surf in lamp.mesh.get_surface_count():
			var m=lamp.mesh.surface_get_material(surf)
			if m.resource_name=="enamel":
				var paint=m.duplicate()
				paint.uv1_offset=Vector3(.191*k,.781*k,0)
				lamp.set_surface_override_material(surf,paint)
				if k+1 in GOOD:
					taken[k%3].set_surface_override_material(surf,paint)
					taken[k%3].rotation.z=lamp.rotation.z
		original.append(pos)
		lamps.append(lamp)
		if k+1 in GOOD:good_mask|=1<<k
	s.contact(parent,tray.position+Vector3.UP*.0017,Vector2(.646,.548),.59,6.)
	s.contact(parent,origin+Vector3(.774,1.032,-5.375),Vector2(1.295,.459),.72,6.)
	s.contact(parent,origin+Vector3(-1.187,1.565,-2.899),Vector2(.132,.126),.48)

func reset():
	attention=0.
	result_time=-1.
	meter=0.
	needle_speed=0.
	pointer.rotation.z=.87
	circuit=-1
	warmed=0.
	mount_time=0.
	var done=st.stage>=8 or st.notes.has("sorted")
	mounted=done or st.notes.has("attached")
	cell_plug.visible=mounted
	cell_plug.position=HOME
	cell.visible=not mounted and not st.notes.has("cell")
	tray.visible=st.stage<8
	for k in lamps.size():
		lamps[k].position=original[k]
		lamps[k].visible=not (done and k+1 in GOOD)
	for k in 3:
		switches[k].position.z=.072
		taken[k].visible=done

func refresh():
	var here=st.stage==7
	var done=st.notes.has("sorted")
	s.by_key.cell.on=here and not st.notes.has("cell")
	s.by_key.tester.on=here and not done
	s.by_key.case.on=here
	s.by_key.case.title="Забрать лампочки" if done else "Осмотреть коробку"
	s.by_key.tester.title="Проверить лампочки" if mounted else ("Вставить батарейку" if st.notes.has("cell") else "Осмотреть прибор")

func active_goal():
	if st.notes.has("sorted"):return "case"
	if st.notes.has("examined") and not st.notes.has("cell"):return "cell"
	return "tester"

func goal_text():
	if st.notes.has("sorted"):return "Забрать три лампочки из коробки"
	if st.notes.has("attached"):return "Отобрать исправные лампочки"
	if st.notes.has("cell"):return "Вставить батарейку в прибор на верстаке"
	if st.notes.has("examined"):return "Найти батарейку в гараже"
	return "Осмотреть лампочки на верстаке"

func assist():
	match active_goal():
		"cell":return "Встань спиной к верстаку. На стеллаже справа, на двух книжках, стоит плоская жёлтая батарейка."
		"case":return "Подпись «Исправные». На верстаке, слева от прибора."
		_:return "У дальней стены на столе стоит прибор с шестью лампочками. Кнопки под шкалой проверяют по две сразу."

func use_part(id):
	if st.stage!=7:return
	var book=st.notes
	if id=="cell":
		if book.has("cell"):return
		g.player.interaction()
		g.player.collect(cell)
		g.sound.play("paper",-12.,1.24)
		book.cell=true
		g.hint("До декабря девяносто девятого. Ещё годная.")
	elif id=="case" and book.has("sorted"):
		if result_time>=0.:return
		g.sound.play("glass",-13.,1.132)
		g.player.interaction()
		g.player.collect(tray)
		st.advance(8)
		g.hint("По одной каждого цвета. Отнесу Льву Петровичу.")
		return
	elif not book.has("cell"):
		book.examined=true
		st.document("Куда делась батарейка?","«В коробку кладу только целые. Старые лампочки не выкидывай, пригодятся стёклышки! Батарейку вынул. Смотри на стеллаже, на справочниках».\n\nЛ. П.","ГАРАЖ 16   /   ЗАПИСКА У ПРИБОРА","tester_note")
	elif not book.has("sorted"):
		if not mounted:
			book.attached=true
			mounted=true
			cell_plug.visible=true
			mount_time=.722
			g.player.interaction(.79,"tester")
			g.player.action_contact=base.to_global(HOME)
			g.sound.play("latch",-14.,1.31)
		circuit=-1
		st.puzzle("tester")
		load_picks()
		book.examined=true
	refresh()
	g.goal_time=7.
	g.save_run()

func load_picks():
	st.chosen=[]
	for i in 6:
		if int(st.notes.get("checked",0)) & (1<<i):st.chosen.append(i+1)

func signature():
	var mask=0
	for k in st.chosen:mask|=1<<(k-1)
	return mask

func count_pair(pair):
	var n=0
	for a in PAIRS[pair]:
		if a in GOOD:n+=1
	return n

func press(cmd):
	if not cmd.begins_with("pick/") and not cmd in ["confirm","reset","reveal"]:return
	st.flash=""
	if cmd.begins_with("pick/"):
		var i=int(cmd.trim_prefix("pick/"))
		if i<0 or i>8:return
		if i<3:
			circuit=i
			warmed=.071
			st.notes["test"+str(i)]=count_pair(i)
			g.sound.play("button",-8.,.917+.069*i)
			g.sound.play("click",-16.,1.028)
		else:
			var number=i-2
			if number in st.chosen:st.chosen.erase(number)
			else:
				st.chosen.erase((number-1+3)%6+1)
				st.chosen.append(number)
			st.notes.checked=signature()
			g.sound.play("glass",-15.,1.+.037*i)
	elif cmd=="reset":
		st.notes.checked=0
		st.chosen.clear()
		g.sound.play("paper",-18.)
	elif cmd=="reveal":
		st.hints_taken+=1
		if not st.notes.has("test1"):st.flash="Нажми «2 + 3» и посмотри на стрелку."
		elif not st.notes.has("test0"):st.flash="Сравни показания «1 + 2» и «2 + 3»."
		else:st.flash="№ 2 и № 3 целые. Из жёлтых нужна нижняя."
	elif cmd=="confirm":
		var any_read=false
		for i in 3:
			if st.notes.has("test"+str(i)):any_read=true
		if not any_read:
			st.flash="Сначала нажми кнопку под шкалой."
		elif st.chosen.size()!=3:st.flash="Нужно по одной лампочке каждого цвета."
		elif signature()!=good_mask:
			st.reject("В этой тройке есть перегоревшая.")
		else:
			st.notes.sorted=true
			result_time=0.
			st.leave()
			refresh()
			g.new_goal()
			g.sound.play("glass",-11.,1.28)
			g.player.aim_at(tray.position+Vector3.UP*.05)
			g.save_run()

func tick(dt):
	var active=g.mode=="puzzle" and st.page=="tester"
	if attention<=0. and not active and not base.get_parent().visible:return
	attention=move_toward(attention,float(active),dt*1.52)
	if attention>0.:
		var k=smoothstep(.0,1.,attention)
		var dist=1.179
		var vp=g.hud.get_viewport_rect().size
		var fov=rad_to_deg(2.*atan(.5*vp.x/(875.*(dist-.08))))
		var dest=Transform3D(Basis.IDENTITY,world_pt+Vector3(-.272,0.,dist))
		g.camera.global_transform=g.camera.global_transform.interpolate_with(dest,k)
		g.camera.fov=lerpf(g.camera.fov,fov,k)
	if not active:circuit=-1
	warmed=maxf(warmed-dt,0.)
	var target=float(count_pair(circuit)) if circuit>=0 and warmed<=0. else 0.
	# Very slightly underdamped moving coil with a short return overshoot.
	var remaining=dt
	while remaining>.00001:
		var h=minf(.012,remaining)
		needle_speed+=((target-meter)*302.-needle_speed*22.2)*h
		meter+=needle_speed*h
		remaining-=h
	pointer.rotation.z=.87*(1.-clampf(meter,-.028,2.033))
	if mount_time>0.:
		mount_time=move_toward(mount_time,0.,dt)
		var k=smoothstep(.0,.68,mount_time)
		cell_plug.position=HOME+Vector3(-.099*k,.146*sin(PI*k)-.028*k,.302*k)
	for i in 3:
		switches[i].position.z=move_toward(switches[i].position.z,.05 if circuit==i else .072,.31*dt)
	if result_time>=0.:
		result_time+=dt
		for i in 3:
			var k=GOOD[i]-1
			var a=smoothstep(0.,.578,result_time-i*.261)
			var to=base.to_local(taken[k%3].global_position)
			var side=smoothstep(.193,.892,a)
			var finish=smoothstep(.742,1.,a)
			var point=original[k].lerp(to,side)
			point.y=lerpf(lerpf(original[k].y,-.014,smoothstep(.1,.72,a)),to.y,finish)
			point.z=lerpf(lerpf(original[k].z,.452,smoothstep(0.,.31,a)),to.z,smoothstep(.679,1.,a))
			lamps[k].position=point
			lamps[k].visible=a<1.
			taken[k%3].visible=a>=1.
		if result_time>=1.12:
			result_time=-1.
			g.sound.play("glass",-15.,.921)
			g.hint("Остальные оставлю Льву Петровичу.")

