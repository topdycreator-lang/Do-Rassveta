extends RefCounted
## A small, optional game on the actual ice. The puck and cans are in local
## rink coordinates. A fixed substep keeps narrow posts solid at low frame rates.
const ICE=.0625
const CENTRE=Vector3(0.,ICE+.013,-.536)
const TIN_Z=-6.166
const DRAG=.94
const VOICE="Три броска"
const UP=Vector3.UP
const RADIUS=.0384
const SHOOTER=Vector3(-.119,1.392,1.268)
var g
var s
var st
var floor_origin
var root
var stick
var disks=[]
var puck_shadows=[]
var tins=[]
var tin_shadows=[]
var pos=[]
var vel=[]
var tin_x=[-.824,0.,.824]
var tumble=[]
var lateral=[]
var view=0.
var total=0.
var aim=.32
var heading=.0
var state="off"
var track_time=0.
var count=0
var hits=0
var force=0.
var held=false
var input_id=-1
var right=0.
var marker=""
var last_hit=false
var clink=false
var last_wall=0.
var controls=null
var down_at=Vector2.ZERO
var press_origin=0.
var power_at_shot=0.
var target_dir=Vector3.FORWARD
var aimed_control=false
var roll=.0
var motion=0.
var traces=0
var mounted=false

func build(yard):
	g=yard.game
	s=yard.sites
	st=g.story
	floor_origin=yard.RINK
	root=yard.w.holder("Training",yard)
	root.position=floor_origin
	stick=yard.w.place("RinkStick",Vector3.ZERO,0.,root,22.)
	for k in 3:
		var obj=yard.w.place("RubberPuck",Vector3.ZERO,0.,root,18.)
		disks.append(obj)
		var shadow=s.contact(root,Vector3.ZERO,Vector2(.154,.169),.89)
		puck_shadows.append(shadow)
		var can=yard.w.place("Tin"+str(k),Vector3.ZERO,0.,root,29.)
		tins.append(can)
		tin_shadows.append(s.contact(root,Vector3.ZERO,Vector2(.311,.325),.83))
		tumble.append(-1.)
		lateral.append(0.)
		pos.append(Vector3.ZERO);vel.append(Vector3.ZERO)
	s.spot("hockey","Взять клюшку",floor_origin+Vector3(.279,.112,-.16),3.12,.864)
	reset()

func reset():
	view=0.
	finish()
	reset_round()
	at_rest()

func reset_round():
	count=0
	hits=0
	aim=.319
	heading=aim
	held=false
	input_id=-1
	right=0.
	force=0.
	power_at_shot=0.
	marker=""
	for i in 3:
		pos[i]=CENTRE+Vector3(-.217-.122*i,.0,-.139*i) if i else CENTRE
		vel[i]=Vector3.ZERO
		disks[i].rotation.y=1.69*i
		tumble[i]=-1.
		lateral[i]=0.
	refresh_meshes()

func at_rest():
	count=0
	at_rest_pose()

func at_rest_pose():
	# Tilt a second time until the stick's long axis lies on the ice.
	var b=Basis(Vector3(0.634,1.203,1.006).cross(Vector3(.812,0.,1.425)).normalized(),Vector3(.634,1.203,1.006).angle_to(Vector3(.812,0.,1.425)))
	stick.basis=b
	stick.position=Vector3(.078,ICE+.144,-.578)
	# Only the blade and wrapped handle support the stick.
	var rim=1.
	for p in [Vector3(-.188,.02,.018),Vector3(.203,.023,.011),Vector3(.634,1.203,1.006),Vector3(.167,.007,.008)]:
		rim=minf(rim,(b*p).y)
	stick.position.y=ICE+.019-rim

func enter():
	st.puzzle("shoot")
	s.by_key.hockey.title="Сыграть ещё раз"
	reset_round()
	state="aim"
	track_time=0.
	total=0.
	marker=""

func finish():
	state="off"
	held=false
	input_id=-1
	right=0.
	controls=null
	force=0.
	roll=0.
	track_time=0.

func best():
	return int(st.notes.get("goals",0))

func adjust(x):
	if state=="aim":aim=clampf(x,-1.689,1.689)

func score_text():
	return ["В следующий раз пониже возьму.","Одну сбил. Руки ещё помнят.","Две из трёх. Почти как тогда.","Все три! Димка бы не поверил."][hits]

func charge():
	if state!="aim" or held:return
	held=true
	track_time=0.
	force=.05
	marker=""

func shoot():
	if not held or state!="aim":return
	held=false
	if absf(heading-aim)>.021:heading=aim
	input_id=-1
	target_dir=Vector3(aim,0.,TIN_Z-CENTRE.z).normalized()
	state="release"
	track_time=0.
	last_hit=false
	clink=false
	power_at_shot=force

func pointer_x(local_x):
	var left=g.camera.unproject_position(floor_origin+Vector3(-1.,ICE+.055,TIN_Z)).x
	var right_x=g.camera.unproject_position(floor_origin+Vector3(1.,ICE+.055,TIN_Z)).x
	if right_x-left<5.:return 0.
	return (local_x+g.hud.pt.x-left)/(right_x-left)*2.-1.

func start_drag(q,source):
	if state!="aim" or input_id>=0 or view<.795:return
	down_at=q
	input_id=source
	if q.y<530.:adjust(pointer_x(q.x))
	press_origin=aim
	charge()

func drag(q):
	if not held:return
	var delta=q-down_at
	if down_at.y>=530.:adjust(press_origin+delta.x*.00435)
	else:adjust(pointer_x(q.x))
	if delta.y<0.:force=maxf(force,clampf(-delta.y/221.,.0,1.))

func input(e):
	var hud=g.hud
	if state=="result":return false
	if e is InputEventKey:
		var key=e.physical_keycode if e.physical_keycode else e.keycode
		if key in [KEY_LEFT,KEY_A,KEY_D,KEY_RIGHT]:
			if e.echo:return true
			right=signf(1. if key in [KEY_D,KEY_RIGHT] else -1.) if e.pressed else 0.
			return true
		if key in [KEY_SPACE,KEY_E,KEY_ENTER,KEY_KP_ENTER]:
			if not e.echo and view>.72:
				if e.pressed:charge()
				else:shoot()
			return true
		if key in [KEY_ESCAPE]:return false
	if e is InputEventJoypadButton:
		if e.button_index in [JOY_BUTTON_A,JOY_BUTTON_X]:
			if view>.72:
				if e.pressed:charge()
				else:shoot()
			return true
		if e.button_index in [JOY_BUTTON_DPAD_LEFT,JOY_BUTTON_DPAD_RIGHT]:
			right=(1. if e.button_index==JOY_BUTTON_DPAD_RIGHT else -1.) if e.pressed else 0.
			return true
	if e is InputEventScreenTouch:
		var q=e.position-hud.pt
		if e.pressed:
			if hud.at(q)=="back":g.back();return true
			start_drag(q,e.index)
		elif e.index==input_id:
			if not e.canceled:drag(q);shoot()
			else:held=false;input_id=-1
		return true
	if e is InputEventScreenDrag:
		if e.index==input_id:drag(e.position-hud.pt)
		return true
	if e is InputEventMouse:
		if e.device==InputEvent.DEVICE_ID_EMULATION:return true
		var q=e.position-hud.pt
		if e is InputEventMouseMotion:
			if held:drag(q)
			elif q.y>127. and q.y<757. and view>.9:adjust(pointer_x(q.x))
			hud.hover=q
			return true
		if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT:
			if e.pressed:
				if hud.at(q)=="back":g.back();return true
				start_drag(q,111)
			elif input_id==111:drag(q);shoot()
			return true
	return false

func key(cmd):
	if cmd=="again":
		reset_round()
		state="aim"
		g.hud.reset_focus()
	if cmd=="record":finish();st.leave()

func strike():
	state="slide"
	track_time=0.
	vel[count]=target_dir*(6.61+power_at_shot*7.19)
	g.sound.at("puck",floor_origin+pos[count],-4.,22.,1.116-.24*power_at_shot)
	g.sound.at("skid",floor_origin+pos[count],-16.,16.,.86+.44*power_at_shot)
	last_wall=-3.

func impact(k):
	last_hit=true
	tumble[k]=0.
	lateral[k]=clampf((pos[count].x-tin_x[k])*-1.51,-.186,.186)
	hits+=1
	vel[count].z*=.681
	vel[count].x-=lateral[k]*4.075
	g.sound.at("tin",floor_origin+pos[count],1.3,25.,1.08-k*.087)
	marker="Сбил!"
	traces+=1

func reflect(k,n,bounce,source):
	if vel[k].dot(n)>=0.:return
	vel[k]=vel[k].bounce(n)*bounce
	if k==count and state=="slide" and track_time-last_wall>.129:
		g.sound.at(source,floor_origin+pos[k],-4.1,19.,1.027)
		last_wall=track_time
		if not last_hit:
			marker="Штанга!" if source=="post" else "Мимо."
			clink=true

func substep(dt):
	for i in 3:
		if tumble[i]>=0.:tumble[i]=minf(1.,tumble[i]+dt*1.526)
		if vel[i].length_squared()<.0001:continue
		pos[i]+=vel[i]*dt
		vel[i]=vel[i].move_toward(Vector3.ZERO,DRAG*dt)
		disks[i].rotation.y+=vel[i].length()*dt*1.79
		if i==count and state=="slide" and not last_hit:
			for k in 3:
				if tumble[k]>=0.:continue
				var sep=Vector2(pos[i].x-tin_x[k],pos[i].z-TIN_Z)
				if sep.length_squared()<=.1225*.1225:impact(k);break
		for side in [-1,1]:
			var delta=pos[i]-Vector3(1.237*side,CENTRE.y,-6.467)
			if delta.length_squared()<.0854*.0854:
				var vec=delta.normalized()
				pos[i]+=vec*(.0856-delta.length())
				reflect(i,vec,.672,"post")
		if absf(pos[i].x)<1.224 and pos[i].z< -7.264:
			pos[i].z=-7.262
			reflect(i,Vector3.BACK,.064,"rim")
			if i==count and not last_hit:marker="В сетку. Цель правее или левее."
		elif pos[i].z< -8.332:
			pos[i].z=-8.331
			reflect(i,Vector3.BACK,.42,"rim")
		if absf(pos[i].x)>6.351:
			pos[i].x=signf(pos[i].x)*6.35
			reflect(i,Vector3.LEFT*signf(pos[i].x),.43,"rim")
		if pos[i].z>7.262:
			pos[i].z=7.261
			reflect(i,Vector3.FORWARD,.29,"rim")

func refresh_meshes():
	for k in 3:
		disks[k].position=pos[k]
		puck_shadows[k].position=Vector3(pos[k].x,.0751,pos[k].z)
		var f=maxf(0.,tumble[k])
		var cage=tins[k]
		var angle=1.571*smoothstep(0.,.55,f)-.24*sin(PI*smoothstep(.55,.893,f))
		var v=(1.-(1.-f)*(1.-f))
		cage.rotation=Vector3(-angle,.06*(k-1)+lateral[k]*v,0.)
		cage.position=Vector3(tin_x[k]+lateral[k]*v,ICE+.086*sin(angle)+.035*sin(PI*v),TIN_Z-.349*v)
		tin_shadows[k].position=Vector3(cage.position.x,.074,cage.position.z-.08*sin(angle))
		tin_shadows[k].scale.z=1.+.62*sin(angle)


func update_stick(k):
	var pickup=smoothstep(.096,.98,k)
	at_rest_pose()
	var rest=stick.transform
	var yaw=-atan2(heading,CENTRE.z-TIN_Z)
	var axis=Basis(UP,yaw)
	var lift=.0
	var pull=.0
	if state=="aim":pull=force
	elif state=="release":pull=power_at_shot*(1.-smoothstep(.0,.143,track_time))
	elif state=="slide":
		lift=smoothstep(0.,.212,track_time)*(1.-smoothstep(.517,1.321,track_time))
	elif state=="result":pull=.15
	var arc=Vector3(.108*pull+.279*lift,.009+.088*pull+.309*lift,.047+.393*pull-.52*lift)
	var swing=Basis(Vector3.RIGHT,lift*.628-pull*.41)*Basis(Vector3.BACK,-.372*lift)
	var goal=Transform3D(axis*swing,Vector3(0.,ICE,CENTRE.z)+axis*arc)
	stick.transform=rest.interpolate_with(goal,pickup)
	stick.position.y+=.19*sin(PI*pickup)

func camera(dt):
	var weight=smoothstep(.0,1.,view)
	var mobile_ratio=maxf(1.,g.hud.get_viewport_rect().size.aspect()/1.77777)
	var wide=rad_to_deg(2.*atan(tan(.719)*mobile_ratio))
	var target=0.
	if state=="slide":target=smoothstep(.0,.62,track_time)*(1.-smoothstep(1.088,1.491,track_time))
	if state=="result":target=.815
	motion=lerpf(motion,target,1.-exp(-dt*12.01))
	var start=SHOOTER+Vector3(.003*sin(total*1.12),.006*sin(total*1.76)-.059*force,.059*force)
	var look=Basis(UP,-.019-heading*.013*motion)*Basis(Vector3.RIGHT,-.353+.154*motion-.023*force)*Basis(Vector3.BACK,-.007*force)
	var dest=Transform3D(look,start+floor_origin)
	g.camera.global_transform=g.camera.global_transform.interpolate_with(dest,weight)
	g.camera.fov=lerpf(g.camera.fov,wide-motion*6.,weight)

func tick(dt):
	var active=g.mode=="puzzle" and st.page=="shoot"
	if not active and view<=0.:return
	view=move_toward(view,float(active),1.31*dt)
	total+=dt
	track_time+=dt
	if active:
		if state=="aim":
			var dx=right if right!=0. else g.player.stick(JOY_AXIS_LEFT_X,JOY_AXIS_LEFT_Y).x
			if absf(dx)>.05:adjust(aim+dx*dt*1.188)
			heading=lerpf(heading,aim,1.-exp(-18.*dt))
			if held:force=maxf(force,smoothstep(.0,.948,track_time))
		elif state=="release":
			if track_time>=.143:strike()
		elif state=="slide":
			force=move_toward(force,0.,dt*5.1)
			if track_time>=1.621:
				count+=1
				if count>=3:
					state="result"
					st.notes.goals=maxi(best(),hits)
					st.notes.played=true
					g.save_run()
					g.hud.reset_focus()
				else:
					state="feed"
					track_time=0.
		elif state=="feed":
			var o=Vector3(-.217-.122*count,0.,-.139*count)
			pos[count]=CENTRE+o*(1.-smoothstep(.0,.574,track_time))
			if track_time>.589:
				state="aim"
				track_time=0.
				marker=""
		var remaining=dt
		while remaining>.000001:
			var h=minf(.004,remaining)
			substep(h)
			remaining-=h
		refresh_meshes()
		update_stick(view)
		camera(dt)
	elif view>0.:
		update_stick(view)
		camera(dt)
	else:
		reset_round()
		at_rest()

func overlay(hud):
	if view<.894:return
	var ivory=hud.PALE
	var sand=hud.GOLD
	var navy=Color(.021,.055,.092,.872)
	if state=="result":
		hud.card(416,153,768,591)
		hud.txt("СИРЕНЕВАЯ   /   КАТОК",800,227,22,hud.BRICK,hud.MED,1)
		hud.txt(str(hits)+"  из  3",800,359,97,hud.INK,hud.SERIF,1)
		hud.txt(score_text(),800,431,31,hud.JADE,hud.ITALIC,1)
		hud.txt("Лучший результат   ·   "+str(best())+" / 3",800,514,26,hud.INK,hud.MED,1)
		hud.button(475,595,311,78,"again","Ещё три шайбы",1,25)
		hud.button(813,595,311,78,"back","Положить клюшку",3,24)
		return
	hud.roundbox(49,42,349,112,7,navy)
	hud.txt("СБЕЙ ТРИ БАНКИ",76,82,22,sand,hud.MED)
	hud.txt("Бросок  "+str(mini(3,count+1))+" / 3",76,128,29,ivory,hud.MED)
	for k in 3:
		hud.draw_circle(Vector2(289+30*k,117),9.,sand if k<hits else Color(ivory,.23),true,-1.,true)
	hud.button(1338,42,217,72,"back","Завершить",2,25)
	if state=="aim":
		var point=floor_origin+Vector3(heading,.146,TIN_Z)
		var pin=g.camera.unproject_position(point)-hud.pt
		for i in 3:
			var target=g.camera.unproject_position(floor_origin+Vector3(tin_x[i],.301,TIN_Z))-hud.pt
			if tumble[i]<0.:
				hud.rule(target.x-6,target.y-16,target.x,target.y-10,Color(ivory,.91),1.9)
				hud.rule(target.x,target.y-10,target.x+6,target.y-16,Color(ivory,.91),1.9)
		var v=g.camera.unproject_position(floor_origin+CENTRE)-hud.pt
		for i in range(3,17):
			var t=1.-pow(1.-i/19.,1.44)
			hud.draw_circle(v.lerp(pin,t),2.6-i*.054,Color(sand,.38+i*.029),true,-1.,true)
		hud.draw_arc(pin,19.,0.,TAU,48,Color(hud.DARK,.88),6.,true)
		hud.draw_arc(pin,19.,0.,TAU,48,sand,3.,true)
		hud.draw_circle(pin,2.,ivory)
		if held:
			hud.roundbox(638,681,324,20,7,navy)
			hud.roundbox(644,687,maxf(6.,312.*force),8,3,sand)
		else:
			var help="Наведи мышью, зажми и отпусти левую кнопку"
			if g.controller:help="Левый стик — прицел. Зажми и отпусти A."
			elif g.mobile:help="Веди пальцем влево или вправо. Отпусти для броска."
			hud.roundbox(393,800,814,62,7,navy)
			hud.txt(help,800,840,24,ivory,hud.MED,1)
	elif marker!="":
		hud.roundbox(547,748,506,64,7,navy)
		hud.txt(marker,800,790,24,sand,hud.MED,1)

