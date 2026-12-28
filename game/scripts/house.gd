extends Node3D
## The stair flights, the landings and the lift share finished-floor heights.
## The moving lift is inaccessible behind interlocked landing doors.
var sites
var game
var w
var floors=[]
var calls=[]
var screens=[]
var panels=[]
var car_pairs=[]
var car_barrier
var car_lamp
var shades=[]
var car_readout
var active_digit=1
var gates=[]
var shell
var flat
var doorway_lamp
var glow_ring
var lift
var lift_index=0
var destination=0
var from_height=0.
var lift_time=0.
var travel=0.
var riding=false
var openness=0.
var state="parked"
var motor
var call_delay=0.
var inside_key
var mail_key
var cut=0
var unlock=0.
var lamp_switch=false
var origin:Vector3
var landing_lights=[]
const UP=Vector3.UP
const F=Vector3(4,0,-27)
const FLAT=F+Vector3(0,12.,0)
const LIFT=F+Vector3(1.63,0,-10.655)
const WARM=Color("ffd393")
const GREEN=Color("f3ecb5")
const BASE=Vector3.ZERO
const LANDING=Vector3(1.63,0,-9.44)

func build(s):
	sites=s
	w=s.w
	game=s.game
	origin=F
	facade()
	lobby()
	for i in range(9):floor_at(i)
	mechanism()
	flat=preload("res://scripts/flat.gd").new()
	add_child(flat)
	flat.build(self)
	if "--open" in game.args:
		for k in ["entrance","vestibule","unit"]:
			sites.swing(k,F+Vector3(0,0,2) if k!="unit" else FLAT+Vector3(0,0,-8.),true,true)
		openness=1.
		state="ready"
		set_sliders()
		show_key()
	cull(game.camera.global_position)

func facade():
	w.place("Entrance",F)
	w.place("HomeBay",FLAT)
	for j in range(9):
		w.batch("RearWall",F+UP*3*j)
		shades.append(w.place("StairShade",F+UP*3*j))
		shades[j].cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in range(1,9):
		if i!=4:
			w.batch("Bay"+str(i%2),F+UP*3*i)
	w.place("Roof",F+UP*27)
	w.place("Rainpipe",F+Vector3(5.78,0,.025)).scale.y=1.8
	for k in [-1,1]:
		w.wall(F+Vector3(k*5.95,13.56,-5.946),Vector3(.17,27.158,11.934))
		w.wall(F+Vector3(k*1.33,1.244,.439),Vector3(.44,2.47,1.24))
		w.wall(F+Vector3(k*1.149,.379,1.324),Vector3(.095,.847,1.211))
		w.wall(F+Vector3(k*3.298,1.345,0),Vector3(5.384,2.691,.662))
	w.wall(F+Vector3(0,15.,-.129),Vector3(12.,24.,.252))
	w.wall(F+Vector3(0,2.377,.003),Vector3(1.249,.297,.4))
	w.wall(F+Vector3(0,13.356,-11.851),Vector3(12.011,27.44,.244))
	w.wall(F+Vector3(0,27,-6.),Vector3(12.,.23,12.))
	w.occlude(F+Vector3(-3.671,1.348,-3.13),Vector3(4.11,2.69,5.334))
	w.occlude(F+Vector3(3.671,1.348,-3.13),Vector3(4.11,2.69,5.334))
	w.occlude(F+Vector3(0,7.5,-3.31),Vector3(11.963,8.86,4.44))
	w.occlude(F+Vector3(0,20.9,-3.31),Vector3(11.963,11.71,4.44))
	doorway_lamp=w.omni(F+Vector3(0,2.122,1.243),WARM,6.4,4.07)
	w.street.halo(F+Vector3(0,2.309,.961),1.65,WARM,.65)
	glow_ring=w.omni(F+Vector3(.903,1.669,.521),Color("ff5a27"),.396,.125)
	sites.spot("notices","Прочитать объявления",F+Vector3(-2.487,1.528,.161),2.63,.679)
	sites.spot("code","Набрать код подъезда",F+Vector3(.894,1.483,.506),2.29,.378)
	sites.door("entrance","OuterDoor",F+Vector3(-.594,0,.012),1.189,2.227,.0,.16,"Открыть подъезд")

func lobby():
	w.place("Lobby",F,0,self,27.)
	w.wall(F+Vector3(0,-.043,-2.933),Vector3(3.188,.147,5.986))
	w.wall(F+Vector3(0,2.893,-2.933),Vector3(3.188,.231,5.942))
	for k in [-1,1]:
		w.wall(F+Vector3(k*1.602,1.342,-2.983),Vector3(.204,2.729,5.947))
		w.wall(F+Vector3(k*1.04,1.397,-1.729),Vector3(.939,2.834,.202))
	sites.door("vestibule","InsideDoor",F+Vector3(-.571,.032,-1.736),1.143,2.224,.0,.105,"Пройти в тамбур")
	w.wall(F+Vector3(-1.305,1.187,-3.954),Vector3(.369,1.74,2.66))
	w.wall(F+Vector3(1.35,.776,-3.716),Vector3(.295,1.586,1.577))
	w.place("BoxRack",F+Vector3(-1.451,0,-3.95),PI/2.,self,19.)
	sites.spot("mail","Проверить почтовые ящики",F+Vector3(-1.149,1.331,-4.561),2.484,1.178)
	sites.spot("paper","Прочитать записку соседей",F+Vector3(1.392,1.546,-3.74),2.034,.72)
	mail_key=w.place("PaperKey",F+Vector3(-1.152,1.292,-4.571),PI/2.,self,6.)
	mail_key.visible=false
	w.omni(F+Vector3(0,2.45,-3.84),GREEN,4.84,3.04,false,self)
	w.omni(F+Vector3(-.123,2.194,-.748),WARM,2.57,.858,false,self)
	sites.contact(self,F+Vector3(-1.48,.035,-3.85),Vector2(1.36,3.75),.702,3.)
	sites.contact(self,F+Vector3(1.449,.035,-3.78),Vector2(1.4,2.17),.73,3.)

func floor_at(i):
	var pt=F+UP*(i*3)
	var h=w.holder("Floor_"+str(i+1),self)
	floors.append(h)
	w.place("Landing",pt,0,h)
	w.place("Units" if i>0 else "Passage",pt,0,h)
	w.place("Portal",pt+LANDING,0,h)
	var monitor=w.place("Indicator1",pt+LANDING+Vector3(0,2.477,.221),0,h)
	screens.append(monitor)
	w.place("Storey"+str(i+1),pt+Vector3(-1.184,1.669,-11.659),0,h)
	w.place("Storey"+str(i+1),pt+Vector3(-2.518,1.442,-5.928),PI,h)
	w.place("Storey"+str(i+1),pt+Vector3(.819,1.915,-9.219),0,h)
	var lamp=w.omni(pt+Vector3(-.28,2.467,-7.84),WARM if i%2==0 else GREEN,6.51,3.741,false,h)
	var stairlight=w.omni(pt+Vector3(-4.427,2.532,-9.886),Color("c1d3d7") if i%2 else WARM,4.88,1.46,false,h)
	landing_lights.append([lamp,stairlight])
	var call=pt+LANDING+Vector3(.808,1.223,.237)
	calls.append(w.place("CallKey",call,0,h))
	sites.spot("call"+str(i),"Вызвать лифт",call+Vector3(0,0,.024),2.681,.934)
	for r in [[0.,-6.559,11.963,1.606],[1.65,-8.399,8.702,2.11],[-1.069,-10.653,3.273,2.422],[4.344,-10.653,3.313,2.422]]:
		w.wall(pt+Vector3(r[0],-.059,r[1]),Vector3(r[2],.178,r[3]))
	var c=0. if i==0 else -.711
	var x=1.5 if i==0 else .586
	for k in [-1,1]:
		var edge=c+x*k
		w.wall(pt+Vector3((edge+6.*k)*.5,1.453,-5.759),Vector3(absf(6.*k-edge),3.,.196))
		w.wall(pt+LANDING+Vector3(.987*k,1.428,-1.163),Vector3(.179,3.15,2.367))
		w.wall(pt+LANDING+Vector3(.816*k,1.413,.054),Vector3(.515,3.014,.264))
	w.wall(pt+LANDING+Vector3(0,2.564,0),Vector3(1.147,.819,.356))
	var slides=[]
	for k in [-1,1]:
		slides.append(w.place("LiftSlide",pt+LANDING+Vector3(k*.281,0,.012),0,h))
	panels.append(slides)
	gates.append(w.wall(pt+LANDING+Vector3(0,1.109,0),Vector3(1.179,2.212,.198)))
	for j in range(4):
		var x0=[-.711,2.325,4.928,-4.731][j]
		var yaw=PI
		var pos=pt+Vector3(x0+.555,.033,-5.841)
		if i==0 and j==0:
			pos=pt+Vector3(5.844,.033,-7.515)
			yaw=-PI*.5
		var base=Basis(UP,yaw)
		w.place("Arch",pos,yaw,h)
		var num=i*4+j+1
		var leaf
		if num==17:
			var d=sites.door("unit","UnitDoor0",pos,1.11,2.146,yaw,.16,"Открыть квартиру № 17")
			leaf=d.leaf
			d.handle=w.place("Lever",Vector3(.942,1.106,0),0,d.body)
		else:
			leaf=w.place("UnitDoor"+str(1+num%4),pos,yaw,h)
			if j==0 and i>0:w.wall(pos+base*Vector3(.556,1.08,0),Vector3(1.179,2.196,.22),yaw)
		w.place("Number"+str(num),Vector3(.559,1.821,.108),0,leaf)
		sites.contact(h,pos+base*Vector3(.556,.002,.042),Vector2(1.812,.916),.702,4.).rotation.y=yaw
	if i<8:stairs(pt,h)
	if i==0 or i==8:
		w.place("StairCap"+str(1 if i==8 else 0),pt,0,h)
		if i==0:
			w.wall(pt+Vector3(-4.334,.656,-11.061),Vector3(3.21,1.361,1.599))
			w.wall(pt+Vector3(-5.114,.239,-9.358),Vector3(1.52,.444,1.654))
		else:
			w.wall(pt+Vector3(-5.105,.493,-7.444),Vector3(1.693,1.016,.071))
			w.wall(pt+Vector3(-4.301,.5,-8.884),Vector3(.085,1.03,2.999))
	if i==8:w.wall(pt+Vector3(-2.67,1.49,-9.537),Vector3(.145,3.,4.35))

func stairs(pt:Vector3,h):
	w.place("Flight",pt,0,h)
	w.wall(pt+Vector3(-4.327,1.404,-11.052),Vector3(3.27,.197,1.647))
	w.wall(pt+Vector3(-2.67,1.491,-9.537),Vector3(.151,3.,4.35))
	var ang=atan2(1.5,2.89)
	var length=Vector2(2.89,1.5).length()
	for side in [-1,1]:
		var start=0. if side<0 else 1.5
		var xc=-4.327+side*.81
		var rot=-side*ang
		var floor_shape=w.wall(pt+Vector3(xc,start+.695,-8.799),Vector3(1.591,.173,length+.084))
		floor_shape.rotation.x=rot
		var rail=w.wall(pt+Vector3(xc-side*.72,start+1.22,-8.799),Vector3(.081,.97,length-.061))
		rail.rotation.x=rot


func mechanism():
	w.place("Shaft",LIFT,0,self,19.)
	lift=StaticBody3D.new()
	add_child(lift)
	lift.name="Cabin"
	lift.position=LIFT
	w.place("LiftBox",BASE,0,lift,26.)
	w.wall(Vector3(0,-.034,0),Vector3(1.913,.151,2.098),0,lift)
	w.wall(Vector3(0,2.305,0),Vector3(1.844,.158,2.081),0,lift)
	w.wall(Vector3(0,1.164,-.986),Vector3(1.815,2.311,.118),0,lift)
	for k in [-1,1]:
		w.wall(Vector3(.866*k,1.159,0),Vector3(.145,2.277,2.031),0,lift)
		w.wall(Vector3(.695*k,1.159,.989),Vector3(.341,2.26,.098),0,lift)
	car_lamp=w.omni(Vector3(.033,2.01,-.057),Color("ffefcd"),2.808,1.492,false,lift)
	car_barrier=w.wall(Vector3(0,1.108,1.071),Vector3(1.116,2.151,.06),0,lift)
	for i in 2:
		var pair=[]
		for side in [-1,1]:
			pair.append(w.place("CarLeaf"+str(i*2+(1 if side>0 else 0)),Vector3(side*(.136+.271*i),0,1.077-.04*i),0,lift,18.))
		car_pairs.append(pair)
	car_readout=w.place("Indicator1",Vector3(.0,2.194,.879),PI,lift,6.)
	car_readout.scale=Vector3(.529,.526,1)
	inside_key=w.place("StatusDot",Vector3(.663,1.152,.406),-PI/2,lift,5.)
	inside_key.visible=false
	sites.spot("panel","Выбрать этаж",Vector3(.677,1.334,.475),2.438,1.081,lift)
	sites.by_key.panel.on=false
	set_sliders()

func show_key():
	mail_key.visible=true

func set_sliders():
	var x=smoothstep(.0,1.,openness) if state!="moving" else .0
	for k in 2:
		for j in 2:
			car_pairs[k][j].position.x=(j*2-1)*(.136+.271*k+x*(.542-.271*k))
	car_barrier.disabled=x>.814
	var floor_no=clampi(roundi((lift.position.y-LIFT.y)/3.)+1,1,9)
	if active_digit!=floor_no:
		active_digit=floor_no
		var digit=game.lib.meshes["Indicator"+str(floor_no)]
		car_readout.mesh=digit
		for screen in screens:screen.mesh=digit
	for i in range(9):
		var open=openness if lift_index==i and state!="moving" else .0
		var gap=.281+smoothstep(.0,1.,open)*.561
		for j in 2:panels[i][j].position.x=LIFT.x+(j*2-1)*gap
		gates[i].disabled=open>.734


func in_lift(pt):
	var v=pt-lift.global_position
	return absf(v.x)<.802 and v.z>-.958 and v.z<1.087 and v.y>=-.223 and v.y<2.34

func pose_lift(index,open=false):
	lift_index=clampi(index,0,8)
	destination=lift_index
	lift.position=LIFT+UP*3.*lift_index
	openness=1. if open else 0.
	state="ready" if open else "parked"
	riding=false
	lift_time=0.
	call_delay=0.
	inside_key.visible=false
	if is_instance_valid(motor):motor.stop();motor.queue_free()
	set_sliders()

func call_lift(i:int,board=false):
	if state not in ["parked","ready"]:
		game.hint("Лифт уже едет.")
		return false
	if i<0 or i>8:return false
	if not board and in_lift(game.player.position):
		game.hint("Кнопки справа, на стенке кабины.")
		return false
	if board and not in_lift(game.player.position):return false
	if board and game.player.position.z>LIFT.z+.672:
		game.hint("Надо отойти от дверей.")
		return false
	if board and i==lift_index:
		game.hint("Я уже на этом этаже.")
		return false
	game.sound.play("button",-12.,.993)
	destination=i
	call_delay=.32
	riding=board
	lift_time=0.
	if riding:
		game.player.movement_locked=true
		game.player.stop_input()
		inside_key.visible=true
		inside_key.position=Vector3(.675,1.162+floor(i/3.)*.104,.479+(i%3-1)*.089)
	if i==lift_index:
		if openness<.95:begin_open()
		else:game.hint("Двери открыты.")
	elif openness>.015:
		state="closing"
		game.sound.at("eclose",lift.position+UP,-6.)
	else:begin_travel()
	return true

func begin_travel():
	from_height=lift.position.y
	state="moving"
	lift_time=0.
	travel=2.06+absf(destination-lift_index)*1.88
	openness=0.
	set_sliders()
	motor=game.sound.at("moving",Vector3(0,.44,0),-11.,12.,1.,true,lift)

func begin_open():
	state="opening"
	lift_time=0.
	game.sound.at("eopen",lift.position+UP,-8.)

func physics(dt):
	if call_delay>0.:
		call_delay=maxf(0.,call_delay-dt)
		calls[destination].position.z=F.z+LANDING.z+.237-.019*sin(PI*call_delay/.32)
	if state in ["parked","ready"]:return
	lift_time+=dt
	match state:
		"opening":
			openness=clampf(lift_time/1.553,0.,1.)
			set_sliders()
			if openness>=1.:
				state="ready"
				inside_key.visible=false
				if riding:
					game.player.movement_locked=false
					riding=false
					game.hint(str(lift_index+1)+" этаж")
					game.save_run()
		"closing":
			openness=1.-clampf(lift_time/1.474,0.,1.)
			set_sliders()
			if openness<=0.:begin_travel()
		"moving":
			var u=clampf(lift_time/travel,0.,1.)
			var ramp=.963/travel
			var x=(.5*u*u/ramp if u<ramp else 1.-ramp-.5*(1.-u)*(1.-u)/ramp if u>1.-ramp else u-.5*ramp)/(1.-ramp)
			lift.position.y=lerpf(from_height,destination*3.,x)
			if riding:
				game.player.position.y=lift.position.y+.048
				game.player.last_height=game.player.position.y
				game.player.drop=0.
			set_sliders()
			if u>=1.:
				if is_instance_valid(motor):motor.stop();motor.queue_free()
				lift_index=destination
				begin_open()

func cull(eye):
	var delta=eye-F
	var inside=absf(delta.x)<6.12 and delta.z<.128 and delta.z>-12.063
	var in_car=in_lift(eye)
	var sealed=in_car and openness<=.001 and state in ["moving","closing","parked"]
	var apartment=inside and delta.z>-5.58 and absf(delta.y-13.5)<1.53
	car_lamp.visible=in_car or (openness>.01 and (eye-lift.position).length()<8.1)
	for i in range(9):
		var active=(absf(delta.y-1.51-i*3.)<(6.11 if w.level else 4.68) and inside) or (not inside and ((i==0 and delta.z>-.1 and delta.length()<18.) or (delta.z<-11.93 and delta.length()<25. and absf(delta.y-1.51-i*3.)<7.1)))
		active=active and not sealed
		floors[i].visible=active
		shades[i].visible=not active
		var nearby=active and absf(delta.y-i*3.-1.384)<2.06
		landing_lights[i][0].visible=nearby and (not apartment or delta.z<-3.76)
		landing_lights[i][1].visible=nearby and not apartment
		var shadow=nearby and w.level>=1 and not apartment and not in_car
		landing_lights[i][0].shadow_enabled=shadow and delta.x>-3.89
		landing_lights[i][1].shadow_enabled=shadow and delta.x<-2.61
	doorway_lamp.shadow_enabled=w.level>0 and delta.length()<8.49 and not inside
	if flat:flat.visible=(delta.length()<39. and delta.z>=-.24) or (inside and absf(delta.y-13.5)<3.74 and not sealed)
	sites.by_key.panel.on=in_lift(eye) and state=="ready"

func zone(pt):
	var v=pt-F
	if v.z>0. or v.z<-12. or absf(v.x)>6.:return "street"
	if in_lift(pt):return "lift"
	if v.z>-5.796 and v.y>11.89 and v.y<14.96:return "flat"
	return "hall"

func tick(dt):
	cut+=1
	flat.tick(dt)
	unlock=move_toward(unlock,0.,dt)
	glow_ring.light_color=Color("74fe8b") if unlock>.0 else Color("ff572a")
	if cut%3==1 or state=="moving":cull(game.camera.global_position)

