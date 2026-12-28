extends Node3D
## Apartment no. 17. Every switch and operator has a corresponding change in the room.
var game
var w
var sites
var lights=[]
var tv
var tv_light
var minute
var hour
var fruit
var leaves
var cup
var rocker
var status=false
var tv_on=false
var ghost=0.
var phone
var home_cable=preload("res://scripts/flex.gd").new()
var kettle
var tilt_time=0.
var tilt_dir=Vector3.RIGHT
var clouds=[]
var mist_time=0.
var elapsed=0.
var steam=0.
var phone_lift=0.
var phone_active=false
var stream
var fill=false
var shade
var hum
const UP=Vector3.UP
const O=Vector3(4,12,-27)
const TEA=Vector3(-1.478,.776,-1.756)
const POT=Vector3(.554,1.067,-2.244)
const RECEIVER=Vector3(-4.827,1.073,-5.36)

func build(h):
	game=h.game
	w=h.w
	sites=h.sites
	position=O
	for k in ["FlatShell","Cooking","Living","TeaTable"]:w.place(k,Vector3.ZERO,0.,self)
	var landline=w.place("Landline",Vector3(-4.827,.857,-5.276),0,self)
	phone=w.place("HomeReceiver",RECEIVER,0,self)
	home_cable.mount(w,landline,phone,Vector3(-.171,.046,-.034),Vector3(-.198,-.015,0),false)
	rocker=w.place("Rocker",Vector3(-1.639,1.365,-5.542),0.,self)
	fruit=w.place("FruitGift",Vector3(-1.639,.776,-1.468),0.,self)
	leaves=w.place("TeaLeaves",Vector3(-1.854,.776,-1.94),0.,self)
	cup=w.place("Poured",TEA,0.,self)
	kettle=w.place("Kettle",POT,0.,self)
	stream=w.place("Pouring",POT,0.,self)
	stream.visible=false
	tv=w.place("TVScreen",Vector3(-3.032,.941,-2.185),-PI*.5,self)
	tv_light=w.omni(Vector3(-3.146,1.,-2.204),Color("accbff"),3.6,1.58,false,self)
	minute=w.place("TimeFinger",Vector3(.574,2.094,-3.608),0.,self)
	hour=w.place("TimeFinger",Vector3(.574,2.094,-3.599),0.,self)
	hour.scale.y=.704
	fruit.visible=false
	leaves.visible=false
	cup.visible=false
	set_tv(false,true)
	lights.append(w.omni(Vector3(-.685,2.08,-1.885),Color("ffd68d"),4.81,3.4,false,self))
	lights.append(w.omni(Vector3(-4.142,1.932,-2.862),Color("ffca84"),5.83,3.3,false,self))
	lights.append(w.omni(Vector3(-1.274,2.37,-4.698),Color("ffd398"),3.66,2.,false,self))
	w.omni(Vector3(-.713,1.861,-.57),Color("8bb3de"),3.924,.61,false,self)
	w.omni(Vector3(-4.299,1.942,-.607),Color("789fc3"),4.276,.63,false,self)
	shade=w.lib.material("bulb")
	for i in range(4):
		var m=QuadMesh.new()
		m.size=Vector2(.143,.337)
		var sm=ShaderMaterial.new()
		sm.shader=preload("res://shaders/breath.gdshader")
		sm.set_shader_parameter("mist",game.lib.tex("snow_orm"))
		m.material=sm
		var g=MeshInstance3D.new()
		g.mesh=m
		g.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(g)
		clouds.append([g,sm])
		g.visible=false
	setup_bounds()
	light("--light" in game.args,true)
	if "--light" in game.args:
		fill=true
		steam=1.
		cup.visible=true
		leaves.visible=true
		fruit.visible=true
		set_tv(true,true)

func setup_bounds():
	w.wall(O+Vector3(-2.41,-.052,-2.991),Vector3(7.113,.18,5.696))
	w.wall(O+Vector3(-2.408,2.829,-2.962),Vector3(7.155,.183,5.815))
	w.wall(O+Vector3(1.093,1.409,-2.982),Vector3(.153,2.833,5.691))
	w.wall(O+Vector3(-2.369,1.409,-2.071),Vector3(.153,2.824,3.766))
	w.wall(O+Vector3(-2.369,1.409,-5.449),Vector3(.152,2.827,.637))
	for b in [[.482,-3.712,1.258],[-1.965,-3.712,.872]]:
		w.wall(O+Vector3(b[0],1.409,b[1]),Vector3(b[2],2.838,.173))
	for b in [[.71,-1.58,.697,1.127,2.23],[.653,-3.183,.851,1.832,.78],[-1.776,-1.633,.964,.783,1.463],[-1.732,-2.743,.495,1.028,.509],[-5.328,-2.297,1.037,1.029,2.536],[-2.761,-2.017,.624,1.293,1.96],[-4.34,-5.309,2.419,.874,.542],[-4.134,-.369,1.89,.872,.336],[-.71,-.369,1.747,.87,.298],[.758,-5.119,.488,1.973,.718]]:
		w.wall(O+Vector3(b[0],b[3]*.5,b[1]),Vector3(b[2],b[3],b[4]))
		sites.contact(self,Vector3(b[0],.046,b[1]),Vector2(b[2]+.715,b[4]+.721),.413,4.)
	w.wall(O+Vector3(-4.34,1.849,-5.371),Vector3(2.433,.879,.465))
	for b in [[-1.475,-1.756,.246,.259],[-1.954,-1.629,.236,.237],[-1.817,-1.286,.36,.35]]:
		sites.contact(self,Vector3(b[0],.777,b[1]),Vector2(b[2],b[3]),.437)
	sites.spot("switch","Включить свет",O+Vector3(-1.639,1.365,-5.508),2.167,.584)
	sites.spot("kettle","Поставить чайник",O+POT+Vector3(-.053,.183,.011),1.937,.547)
	sites.spot("cup","Заварить чай",O+TEA+UP*.103,1.858,.49)
	sites.spot("window","Выглянуть во двор",O+Vector3(-.721,1.662,-.341),1.895,.818)
	sites.spot("landline","Позвонить маме",O+RECEIVER,2.346,.614)
	sites.spot("album","Открыть семейный альбом",O+Vector3(-3.61,.933,-5.123),1.934,.426)
	sites.spot("tv","Включить телевизор",O+Vector3(-3.09,.98,-2.058),2.153,.486)
	sites.spot("fruit","Оставить маме мандарины",O+TEA+Vector3(-.204,.1,.29),2.13,.647)
	sites.by_key.fruit.on=false
	sites.spot("coat","Осмотреть пальто",O+Vector3(.516,1.46,-5.13),1.61,.48)

func light(value:bool,instant:=false):
	status=value
	sites.by_key.switch.title="Погасить свет" if value else "Включить свет"
	if instant:
		ghost=float(value)
		lighting()
	else:game.sound.at("switch",O+Vector3(-1.639,1.365,-5.508),-6.)

func lighting():
	shade.set_shader_parameter("brightness",.097+2.81*ghost)
	for j in range(3):
		lights[j].visible=ghost>.014
		lights[j].light_energy=ghost*[2.514,2.567,1.633][j]
	rocker.rotation.x=lerpf(-.25,.25,ghost)

func set_tv(on:bool,quiet=false):
	tv_on=on
	tv.visible=on
	tv_light.visible=on
	if sites.by_key.has("tv"):sites.by_key.tv.title="Выключить телевизор" if on else "Включить телевизор"
	if is_instance_valid(hum):hum.stop();hum.queue_free()
	if not quiet:
		game.sound.play("snap",-12.)
		if on:hum=game.sound.at("hiss",O+tv.position,-23.,6.,1.,true)

func pour():
	leaves.visible=true
	fill=true
	tilt_time=3.58
	var horizontal=-game.camera.global_basis.x
	horizontal.y=0.
	tilt_dir=horizontal.normalized()
	if tilt_dir.x<.18:tilt_dir=Vector3(.32,0,signf(tilt_dir.z)*.946).normalized()
	
func tick(dt):
	if not visible:return
	elapsed+=dt
	if ghost!=float(status):
		ghost=move_toward(ghost,float(status),dt*6.6)
		lighting()
	var eye=game.camera.global_position-O
	for j in 3:
		var v=lights[j]
		v.shadow_enabled=(w.level>0 and ghost>.02 and v.position.distance_squared_to(eye)<7.749 and (j==1 if eye.x<-2.352 else j==0 if eye.z>-3.7 else j==2))
	var minute_of_hour=47.+game.elapsed/60.
	minute.rotation.z=-TAU*minute_of_hour/60.
	hour.rotation.z=-TAU*(11.+minute_of_hour/60.)/12.
	if tv_on:tv_light.light_energy=1.42+.096*sin(elapsed*7.9)+.059*sin(elapsed*2.11)
	phone_lift=move_toward(phone_lift,float(phone_active),dt*1.72)
	var f=smoothstep(.22,1.,phone_lift)
	var at_ear=game.camera.global_transform*Transform3D(Basis(Vector3.BACK,1.24)*Basis(Vector3.RIGHT,-.21),Vector3(-.222,-.101,-.203))
	var rest=Transform3D(Basis(),RECEIVER)
	var goal=global_transform.affine_inverse()*at_ear
	phone.transform=rest.interpolate_with(goal,f)
	phone.position+=Vector3(.0,.049,.218)*sin(PI*f)
	home_cable.update()
	if tilt_time>0.:
		tilt_time=maxf(0.,tilt_time-dt)
		var u=3.58-tilt_time
		var mix=smoothstep(.23,1.116,u)*(1.-smoothstep(2.494,3.328,u))
		var displacement=tilt_dir*.372+UP*.269
		kettle.position=POT.lerp(TEA+displacement,mix)+(UP*.143+tilt_dir*.374)*sin(mix*PI)
		kettle.rotation.y=atan2(-tilt_dir.x,-tilt_dir.z)*mix
		kettle.rotation.x=.794*smoothstep(.861,1.441,u)*(1.-smoothstep(2.216,2.821,u))
		if u>=1.299 and not stream.visible and u<1.589:game.sound.at("pour",TEA+O,-9.,6.5)
		stream.visible=u>=1.299 and u<=2.443
		if stream.visible:
			var start=kettle.position+kettle.basis*Vector3(0,.208,.218)
			var end=TEA+UP*lerpf(.047,.088,smoothstep(1.31,2.448,u))
			var y=(start-end).normalized()
			var z=y.cross(Vector3.RIGHT).normalized()
			stream.transform=Transform3D(Basis(y.cross(z),y*start.distance_to(end),z),end)
		if u>1.374:
			cup.visible=true
			cup.position.y=TEA.y-.039*(1.-smoothstep(1.374,2.409,u))
	mist_time+=dt
	if steam>0.:
		for i in clouds.size():
			var row=clouds[i]
			var g=row[0]
			var u=fmod(.7*mist_time+i*.25,1.)
			g.visible=true
			g.position=(TEA+UP*.181 if fill and cup.visible else kettle.position+kettle.basis*Vector3(.0,.216,.218))+Vector3(.034*sin(mist_time*2.+i),u*.258,.026*cos(u*5.+i))
			g.basis=game.camera.global_basis.scaled(Vector3.ONE*(.527+u*.52))
			row[1].set_shader_parameter("breath",.237*steam*sin(u*PI))
	else:
		for row in clouds:row[0].visible=false
