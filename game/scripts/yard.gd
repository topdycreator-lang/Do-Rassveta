extends Node3D
## The courtyards are organised around the entrance to the rink and the lit path west.
var sites
var game
var w
var lamp_crate
var shots=preload("res://scripts/shootout.gd").new()
var tester=preload("res://scripts/tester.gd").new()
var workshop
var room_light
var glow
var lit=false
var light_amount=0.
var tree_glints=[]
var vehicles=[]
var snow_keeper
var switch_lamps=[]
var last_level=-1
var t=0.
var mitten
const UP=Vector3.UP
const ONE=Vector3.ONE
const RINK=Vector3(-19,0,-3)

func build(s):
	sites=s
	game=s.game
	w=game.world
	parking()
	playground()
	hockey()
	garage()
	holiday()
	services()
	if "--light" in game.args:illuminate(true,true)
	if "--open" in game.args:sites.swing("gate",sites.GARAGE+Vector3(0,0,1),true,true)

func parking():
	var idx=0
	for c in w.street.layout.cars:
		var id=str(int(c[0]))
		var pos=Vector3(c[1],0,c[2])
		var yaw=deg_to_rad(c[3])
		var near=w.place("Car"+id,pos,yaw,self)
		var far=w.place("CarFar"+id,pos,yaw,self)
		far.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		vehicles.append([near,far])
		for i in near.mesh.get_surface_count():
			var m=near.mesh.surface_get_material(i)
			if m.resource_name=="plates":
				var plate=m.duplicate()
				plate.uv1_offset=Vector3(float(idx%4)/4.,floor(idx/4.)/8.,0.)
				near.set_surface_override_material(i,plate)
		var sh=sites.contact(self,pos+UP*.013,Vector2(2.476,5.36),.83,4.)
		sh.rotation.y=yaw
		w.wall(pos+UP*.687,Vector3(1.652,1.42,4.365),yaw)
		idx+=1

func prop(id:String,pt:Vector3,sz:Vector3,yaw=0.,ao=.48):
	var n=w.place(id,pt,yaw,self,48.)
	if sz.y>0:
		w.wall(pt+UP*sz.y*.5,sz,yaw)
		var sh=sites.contact(self,pt+UP*.012,Vector2(sz.x+.74,sz.z+.71),ao,3.)
		sh.rotation.y=yaw
	return n

func playground():
	var swings=Vector3(5.26,0,10.34)
	prop("Swing",swings,Vector3.ZERO,-.17)
	for dir in [-1,1]:
		w.wall(swings+Basis(UP,-.17)*Vector3(dir*1.88,1.2,0),Vector3(.19,2.43,1.77),-.17)
		w.wall(swings+Basis(UP,-.17)*Vector3(dir*.81,.51,.15),Vector3(.72,1.04,.465),-.17)
	var slide=Vector3(14.67,0,3.39)
	prop("Slide",slide,Vector3(1.02,2.36,1.36),-.34)
	w.wall(slide+Basis(UP,-.34)*Vector3(0,.644,1.034),Vector3(.968,1.289,5.52),-.34)
	var sand=Vector3(12.9,0,14.81)
	prop("Sand",sand,Vector3(2.763,.533,2.763),.043)
	w.place("Shovel",sand+Vector3(-1.484,-.016,.767),1.214,self,22.)
	sites.spot("shovel","Поднять лопатку",sand+Vector3(-1.638,.1,.76),2.559,.42)
	prop("Snowman",Vector3(1.12,0,3.55),Vector3(.944,1.99,.943),-.47)
	var sled=Vector3(.26,0,4.73)
	prop("Sledge",sled,Vector3(.452,.318,1.029),.51)
	sites.spot("sled","Осмотреть санки",sled+UP*.31,2.758,.64)
	for pair in [[-9.,.5,1.36],[-1.,-9.47,0.],[2.93,15.3,-.21],[16.7,10.,-1.57],[13.5,18.,3.01],[30.2,42.,0],[-39.,8.,1.57],[38.,8.,-1.57],[-17.61,-13.286,PI],[-17.7,7.,0.],[-3.15,-25.,-.17],[9.56,-25.,.13],[-39.3,31.,1.57]]:
		var pt=Vector3(pair[0],0,pair[1])
		prop("Bench",pt,Vector3(2.024,.955,.593),pair[2])
		if pair[0]>0.:
			prop("Bin",pt+Basis(UP,pair[2])*Vector3(1.585,0,0),Vector3(.544,.83,.496),pair[2])
	for x in [2.58,5.58,8.58,11.58,14.58,17.58]:
		if x!=11.58:rail(Vector3(x,0,20.),0)
	for i in 5:
		if i!=1:rail(Vector3(19.01,0,.5+i*3.),PI/2)

func rail(pt,yaw):
	w.batch("Fence",pt,yaw,ONE,53.)
	w.wall(pt+UP*.427,Vector3(3.,.85,.138),yaw)

func hockey():
	shots.build(self)
	w.place("Rink",RINK,0,self,75.)
	for k in [-1,1]:
		w.wall(RINK+Vector3(0,.657,k*8.443),Vector3(13.15,1.309,.251))
		w.wall(RINK+Vector3(0,.691,k*6.924),Vector3(2.53,1.367,1.04))
		w.wall(RINK+Vector3(6.465,.648,k*5.0),Vector3(.226,1.31,7.058))
		for i in 4:w.batch("Bank"+str(i%3),RINK+Vector3(4.519-i*3.,0,8.85*k),0,Vector3(1.081,.92,1.),41.)
	w.wall(RINK+Vector3(-6.465,.648,0),Vector3(.22,1.31,17.07))
	w.wall(RINK+UP*.008,Vector3(12.84,.108,16.91))
	w.wall(RINK+Vector3(6.54,.014,0),Vector3(.48,.036,2.987)).rotation.z=-.196
	var board=RINK+Vector3(7.076,0,-2.532)
	prop("Scores",board,Vector3(2.048,2.396,.26),PI/2.)
	sites.spot("scores","Рассмотреть вырезку о финале",board+Vector3(.186,1.61,0),3.27,1.114)
	w.omni(board+Vector3(.962,2.64,.126),Color("ffe6b8"),4.56,2.21)
	sites.spot("rink","Вспомнить тот матч",RINK+Vector3(0,.948,-6.39),3.63,1.048)

func garage():
	var p=sites.GARAGE
	for i in range(5):
		var at=p+Vector3((i-2)*3.861,0,0)
		w.place("Garage"+str(i),at,0,self,86.)
		if i!=2:
			w.wall(at+Vector3(0,1.49,-3.01),Vector3(3.856,3.,6.186))
			w.occlude(at+Vector3(0,1.39,-3.01),Vector3(3.84,2.734,5.95))
			w.batch("Bank"+str(i%3),at+Vector3(0,0,.47),0.,Vector3(1.25,.74,.97),39.)
	w.place("GarageSign",p+Vector3(0,3.223,-.21),0,self)
	sites.door("gate","GarageGate",p+Vector3(-1.552,0,0),1.549,2.524,0.,.161,"Отпереть гараж № 16")
	w.wall(p+Vector3(.768,1.23,0),Vector3(1.553,2.519,.138))
	w.wall(p+Vector3(0,1.358,-6.015),Vector3(3.8,2.771,.182))
	w.wall(p+Vector3(0,.028,-3.04),Vector3(3.8,.106,6.046))
	w.wall(p+Vector3(-.764,.022,.091),Vector3(1.548,.042,.42)).rotation.x=.276
	w.wall(p+Vector3(0,2.689,-3.065),Vector3(3.851,.315,6.521))
	for k in [-1,1]:w.wall(p+Vector3(1.752*k,1.39,-3.002),Vector3(.397,2.793,6.083))
	w.omni(p+Vector3(0,2.31,.84),Color("ffd49f"),6.46,3.21)
	w.street.halo(p+Vector3(0,2.39,.344),2.16,Color("ffba77"),1.1)
	workshop=w.holder("Tools",self)
	w.place("Workbench",p,0,workshop)
	tester.build(self)
	w.wall(p+Vector3(0,.641,-5.421),Vector3(2.967,1.16,1.111))
	w.wall(p+Vector3(1.056,.527,-3.53),Vector3(.677,.842,.69))
	w.wall(p+Vector3(-1.318,1.154,-2.79),Vector3(.527,2.355,2.115))
	sites.spot("tools","Осмотреть верстак",p+Vector3(-.772,1.271,-5.039),2.04,.43)
	room_light=w.omni(p+Vector3(-.229,2.174,-3.958),Color("ffda9c"),5.76,3.41,false,workshop)
	sites.contact(workshop,p+Vector3(0,.091,-5.4),Vector2(4.,2.424),.92,5.)
	sites.contact(workshop,p+Vector3(-1.415,.091,-2.79),Vector2(1.897,3.72),.87,4.)

func services():
	var pt=Vector3(27.38,0,-16.4)
	w.place("Enclosure",pt,0,self,55.)
	w.wall(pt+Vector3(0,.931,-1.551),Vector3(6.926,1.90,.18))
	for s in [-1,1]:
		w.wall(pt+Vector3(3.396*s,.912,0),Vector3(.173,1.84,3.367))
	for i in 4:
		prop("Skip",pt+Vector3(-2.17+i*1.39,.09,-.42+.11*sin(i*21.)),Vector3(1.177,1.256,1.168),.08*sin(i*31.47))
	for i in range(9):
		var base=Vector3(-19.2+i*3.86,0,-52.56)
		w.batch("Garage"+str([1,0,3,1,4,0,1,3,0][i]),base,0.,ONE,74.,0.,false)
	w.wall(Vector3(-3.74,1.428,-55.574),Vector3(34.78,2.99,6.15))
	w.occlude(Vector3(-3.74,1.398,-55.58),Vector3(34.66,2.78,5.99))

func holiday():
	var pt=sites.FIR
	w.place("Fir",pt,0,self,78.)
	w.place("Festoon",pt,0,self,78.)
	glow=w.lib.material("festoon")
	w.wall(pt+UP*2.517,Vector3(2.3,5.024,2.317))
	sites.contact(self,pt+UP*.017,Vector2(5.,5.),.87)
	var panel=pt+Vector3(0,0,1.76)
	for j in 3:
		var lamp=w.place("LampGlass"+str([1,2,0][j]),panel+Vector3(.228*(j-1),.893,.223),0,self,20.)
		switch_lamps.append(lamp)
	prop("Splices",panel,Vector3(.91,1.15,.25))
	sites.spot("tree","Осмотреть гирлянду",panel+Vector3(0,.88,.16),2.662,.97)
	for i in 3:
		var g=w.holder("Glass",self)
		g.position=pt+Vector3(1.56*cos(i*2.2),1.29+i*.97,1.56*sin(i*2.2))
		var col=[Color("ff7352"),Color("ffd288"),Color("7eb7ff")][i]
		w.omni(Vector3.ZERO,col,4.75,1.81,false,g)
		w.street.halo(Vector3.ZERO,2.49,col,.43,g)
		tree_glints.append(g)
	illuminate(false,true)

func illuminate(on,instant:=false):
	lit=on
	for lamp in switch_lamps:lamp.visible=lit
	if instant:
		light_amount=1. if lit else 0.
		update_light()
	sites.by_key.tree.title="Полюбоваться ёлкой" if on else "Осмотреть гирлянду"

func update_light():
	glow.set_shader_parameter("brightness",.073+light_amount*4.47)
	for g in tree_glints:
		g.visible=light_amount>.008
		g.get_child(0).light_energy=1.8*light_amount

func tick(dt):
	t+=dt
	if last_level!=w.level:
		last_level=w.level
		for v in vehicles:
			var lim=[12.,19.,29.][w.level]
			v[0].visibility_range_end=lim
			v[1].visibility_range_begin=lim
			v[1].visibility_range_end=[39.,55.,73.][w.level]
	if light_amount!=(1. if lit else 0.):
		light_amount=move_toward(light_amount,1. if lit else 0.,dt*3.)
		update_light()
	var proximity=game.camera.global_position.distance_to(sites.GARAGE)
	workshop.visible=proximity<17.
	room_light.shadow_enabled=proximity<7.5 and w.level>0

