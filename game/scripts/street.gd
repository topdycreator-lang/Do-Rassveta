extends Node3D
var w
var bus
var tyres=[]
var leaves=[]
var cab_lights=[]
var street_lights=[]
var flurry:MultiMeshInstance3D
var snow_shader:ShaderMaterial
var receiver
var booth
var cable=preload("res://scripts/flex.gd").new()
var ground_material
var ground_mask
var layout
var near_trees=[]
var trees_by_key={}
var driver_clock=0.
var lit_pass=0
var audio_bus
var silent=false
var old=-1
const WARM=Color("ffbd79")
const COLD=Color("daefff")
const ZERO=Vector3.ZERO
const ONE=Vector3.ONE
const STOP=Vector3(-30.3,0,49.43)
const PHONE=Vector3(-24.5,0,47.4)
const KIOSK=Vector3(-20.5,0,45.25)

func build(world,terrain):
	w=world
	layout=JSON.parse_string(FileAccess.get_file_as_string("res://assets/layout.json"))
	var sm=ShaderMaterial.new()
	sm.shader=preload("res://shaders/ground.gdshader")
	for k in {"mask_map":"street_mask","snow":"snow_color","ice":"ice_color","street":"asphalt_color","slush":"slush_color","powder":"snow_normal","rut":"ice_normal","wet":"asphalt_orm","glitter":"snow_orm"}.keys():
		var file={"mask_map":"street_mask","snow":"snow_color","ice":"ice_color","street":"asphalt_color","slush":"slush_color","powder":"snow_normal","rut":"ice_normal","wet":"asphalt_orm","glitter":"snow_orm"}[k]
		sm.set_shader_parameter(k,w.lib.tex(file))
	ground_mask=w.lib.tex("street_mask").get_image()
	terrain.mesh.material=sm
	ground_material=sm
	w.place("Stop",STOP)
	w.wall(STOP+Vector3(0,.062,-.224),Vector3(6.131,.205,1.719))
	w.wall(STOP+Vector3(0,.05,.764),Vector3(5.622,.067,.404)).rotation.x=.436
	w.wall(STOP+Vector3(0,1.38,-.899),Vector3(5.75,2.75,.22))
	w.wall(STOP+Vector3(-.882,.339,-.39),Vector3(2.1,.68,.53))
	for side in [-1,1]:w.wall(STOP+Vector3(2.8*side,1.39,-.12),Vector3(.16,2.73,1.46))
	w.omni(STOP+Vector3(.857,2.297,.406),Color("f1ffd7"),4.7,2.17)
	booth=w.place("Phone",PHONE,-.34)
	w.wall(PHONE+Vector3(0,1.21,-.058),Vector3(1,2.4,.71),-.34)
	receiver=w.place("Handset",PHONE+Basis(Vector3.UP,-.34)*Vector3(-.183,1.674,.27),-.34)
	cable.mount(w,booth,receiver,Vector3(-.269,1.356,.197),Vector3(0,-.209,.026),true)
	w.omni(PHONE+Vector3(-.12,2.115,.357),WARM,2.52,.83)
	w.place("Kiosk",KIOSK,-.25)
	w.wall(KIOSK+Vector3(0,1.477,0),Vector3(3.61,2.95,2.85),-.25)
	w.occlude(KIOSK+Vector3(0,1.21,-.21),Vector3(3.2,2.23,2.14),-.25)
	w.omni(KIOSK+Vector3(-.542,1.82,1.845),WARM,5.9,3.21)
	for x in [-33.8,-26.59]:
		w.place("Bin",Vector3(x,0,49.86))
		w.wall(Vector3(x,.423,49.86),Vector3(.556,.85,.497))
	for i in range(-20,20):
		var x=i*3.+1.5
		for side in [52.46,60.95]:
			if side<55 and (abs(x-30)<3 or abs(x+37)<3.3):continue
			w.batch("Curb",Vector3(x,0,side),0,ONE,41.)
			if side>55 or (abs(x+30.)>6.8 and abs(x+20)>2.):
				w.batch("Bank"+str(w.rand.randi()%3),Vector3(x,0,side+(.44 if side>55 else -.426)),0,Vector3(1.13,w.rand.randf_range(.47,1.25),1.),51.,0.,false)
		for side in [-40.88,40.88]:
			if abs(x-8)<31. and int(abs(x))%6==1:w.batch("Bank"+str(i%2+1),Vector3(side,0,x),PI/2,Vector3(1.4,.77,.8),48.)
	for i in range(7):
		for side in [51.84,61.51]:
			var pt=Vector3(-55.8+i*20,0,side)
			if side>56:pt.x+=6.
			streetlight(pt,0 if side<56 else PI,i%2==1 and side>56)
			if i<6:w.batch("Wire",pt+Vector3.UP*6.92,0,ONE,77.,0.,false)
	for pt in [Vector3(-15.31,0,32.3),Vector3(15,0,30),Vector3(-20,0,16),Vector3(-27,0,-11),Vector3(13,0,6),Vector3(.79,0,-4.1),Vector3(-6,0,-16.8),Vector3(14,0,-18),Vector3(30,0,-2),Vector3(-30,0,-37),Vector3(36,0,-32),Vector3(18,0,40.6)]:
		streetlight(pt,.26 if pt.x<0 else -.63,int(absf(pt.x))%4==2)
	for row in layout.trees:
		var pt=Vector3(row[1],0,row[2])
		plant(int(row[0]),pt,deg_to_rad(row[3]),row[4])
	for i in range(12):
		var x=-39.2+i*7.3
		w.batch("Brush",Vector3(x,0,62.4),0,ONE,46.)
		if absf(x+5.)>2.3 and absf(x+20.5)>2.5:w.batch("Brush",Vector3(x,0,43.68),0,ONE,46.)
	w.wall(Vector3(0,2,75.2),Vector3(122,4,.56))
	w.wall(Vector3(0,2,-75.1),Vector3(122,4,.56))
	for side in [-1,1]:w.wall(Vector3(60.2*side,2,0),Vector3(.56,4,151))
	# The road remains on the far side of the low snowbound pedestrian rail.
	w.wall(Vector3(0,1.21,52.76),Vector3(121,2.52,.09))
	var fall=MultiMesh.new()
	fall.transform_format=MultiMesh.TRANSFORM_3D
	var flake=QuadMesh.new()
	flake.size=Vector2(.043,.043)
	snow_shader=ShaderMaterial.new()
	snow_shader.shader=preload("res://shaders/snow.gdshader")
	flake.material=snow_shader
	fall.mesh=flake
	fall.instance_count=4352
	for i in fall.instance_count:
		var loc=Vector3(w.rand.randf_range(-12.,12.),w.rand.randf_range(-6.5,6.5),w.rand.randf_range(-12.,12.))
		fall.set_instance_transform(i,Transform3D(Basis.IDENTITY,loc))
	flurry=MultiMeshInstance3D.new()
	flurry.multimesh=fall
	flurry.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flurry.ignore_occlusion_culling=true
	flurry.extra_cull_margin=162.
	add_child(flurry)
	for side in [-1,1]:
		for i in range(3):
			var x=side*(71+i*13)
			w.batch("Lamp",Vector3(x,0,51.84),0,ONE,88.,0.,false)
			halo(Vector3(x,7.346,53.85),5.,WARM,.84)
		for i in range(4):
			var pos=Vector3(side*(61+i*4.6),0,49.7)
			plant(i%2,pos,.2*i,1.)
	spawn_bus()

func halo(at:Vector3,magnitude:float,hue:Color,glow:float,parent=null):
	var q=QuadMesh.new()
	q.size=Vector2(magnitude,magnitude)
	var sm=ShaderMaterial.new()
	sm.shader=preload("res://shaders/halo.gdshader")
	sm.set_shader_parameter("energy",glow)
	sm.set_shader_parameter("tint",Vector3(hue.r,hue.g,hue.b))
	q.material=sm
	var node=MeshInstance3D.new()
	node.mesh=q
	node.position=at
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end=75.
	(parent if parent else self).add_child(node)

func streetlight(pt:Vector3,yaw:float,blue:bool):
	w.batch("Lamp",pt,yaw)
	w.wall(pt+Vector3.UP*3.45,Vector3(.25,6.89,.25))
	var at=pt+Basis(Vector3.UP,yaw)*Vector3(0,7.346,2.017)
	var bulb=SpotLight3D.new()
	bulb.position=at
	bulb.rotation.x=-PI*.5
	bulb.spot_range=16.1
	bulb.spot_angle=61.
	bulb.spot_angle_attenuation=.48
	bulb.spot_attenuation=1.47
	bulb.light_energy=11.8 if blue else 17.25
	bulb.light_color=COLD if blue else WARM
	bulb.light_specular=.85
	bulb.shadow_blur=1.57
	bulb.shadow_bias=.054
	bulb.distance_fade_enabled=true
	bulb.distance_fade_begin=30.
	bulb.distance_fade_length=13.
	add_child(bulb)
	street_lights.append(bulb)
	halo(at,6.23,bulb.light_color,1.55)

func plant(k:int,at:Vector3,yaw:float,h:float):
	w.wall(at+Vector3.UP*1.4,Vector3(.342,2.8,.342)*minf(h,1.16))
	var near=w.place("Tree"+str(k),at,yaw)
	var far=w.place("DistantTree"+str(k),at,yaw)
	near.scale=Vector3.ONE*h
	far.scale=near.scale
	far.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var end=25. if k==2 else 34.
	near.visibility_range_end=end
	far.visibility_range_begin=end
	far.visibility_range_end=86.
	near_trees.append([near,far,k])
	
func spawn_bus():
	bus=w.holder("Last24",self)
	bus.position=Vector3(-31,0,54.67)
	w.place("Bus",ZERO,0,bus)
	for x in [2.714,-2.766]:
		for s in [-1,1]:
			var tyre=w.place("BusTyre",Vector3(x,.489,.969*s),0.,bus,72.)
			if s<0:tyre.scale.z=-1.
			tyres.append(tyre)
	for d in [-4.113,4.113]:
		for i in [-1,1]:
			var a=w.holder("FoldingDoor",bus)
			a.position=Vector3(d+i*.568,0,-1.225)
			w.place("BusDoor",Vector3(-.283*i,0,0),0,a)
			leaves.append([a,i])
	for side in [-1,1]:
		var light=w.omni(Vector3(4.931,.861,side*.959),Color("ff421c"),2.73,.96,false,bus)
		cab_lights.append(light)
		halo(Vector3(4.928,.791,.959*side),1.97,Color("ff4015"),1.85,bus)
		var head=SpotLight3D.new()
		head.position=Vector3(-4.86,1.09,side*.836)
		head.rotation=Vector3(-.179,PI*.5,0.)
		head.spot_angle=36
		head.spot_range=15.
		head.light_energy=11.
		head.light_color=Color("ffe7b6")
		bus.add_child(head)
	w.omni(Vector3(-.758,2.164,0),WARM,5.2,3.2,false,bus)

func ground_type(pt:Vector3)->String:
	var c=ground_mask.get_pixel(clampi(int((pt.x/160.+.5)*2048.),0,2047),clampi(int((pt.z/160.+.5)*2048.),0,2047))
	if c.g>.48:return "asphalt"
	if c.r>.46 or c.b>.49:return "ice"
	return "snow"

func adapt(level:int):
	flurry.multimesh.visible_instance_count=[1330,2820,4352][level]
	for t in near_trees:
		var lim=[17.,25.,34.][level]-(6 if t[2]==2 else 0)
		t[0].visibility_range_end=lim
		t[1].visibility_range_begin=lim
		t[1].visibility_range_end=[61.,75.,93.][level]

func tick(dt:float,active:bool,outside:bool):
	cable.update()
	var cam=w.camera
	snow_shader.set_shader_parameter("origin",cam.global_position)
	flurry.visible=outside
	if old!=w.level:
		old=w.level
		adapt(old)
	if active:driver_clock+=dt
	if bus.visible:
		var door=1.-smoothstep(.23,1.2,driver_clock)
		for leaf in leaves:leaf[0].rotation.y=leaf[1]*door*1.48
		var s=maxf(0.,driver_clock-1.46)
		bus.position.x=-31.-(minf(s,6.)**2)*.865-maxf(0.,s-6.)*10.38
		for wheel in tyres:wheel.rotation.z=(-31.-bus.position.x)/.489
		bus.position.y=.0
		ground_material.set_shader_parameter("vehicle",bus.position.x)
		if bus.position.x < -111.:bus.visible=false
	lit_pass+=1
	if lit_pass%12==1:
		var pos=cam.global_position
		street_lights.sort_custom(func(a,b):return a.position.distance_squared_to(pos)<b.position.distance_squared_to(pos))
		for i in street_lights.size():
			var bulb=street_lights[i]
			var near=bulb.position.distance_squared_to(pos)<340.
			bulb.shadow_enabled=(i<w.level and near and outside)
			bulb.visible=bulb.position.distance_squared_to(pos)<1970.
