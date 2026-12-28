extends Node3D
## The same anchors drive collision, focus / reach tests, the notebook and the route tests.
var game
var w
var anchors:Array=[]
var by_key={}
var doors={}
var store_interior
var pack
var markets=[]
var vehicles=[]
var garage_interior
var house=preload("res://scripts/house.gd").new()
var yard=preload("res://scripts/yard.gd").new()
var tree
var bulbs=[]
var decorations=[]
var last_zone=""
var counter_tick=0
const SHOP=Vector3(-5,0,35)
const OUTSIDE=Vector3(4,0,-27)
const GARAGE=Vector3(-35,0,-41)
const FIR=Vector3(-5,0,-4)
const WARM=Color("ffbe7e")
const COOL=Color("ffedcd")
const UP=Vector3.UP
const ONE=Vector3.ONE

func build(root):
	game=root
	w=game.world
	spot("schedule","Прочитать расписание",w.street.STOP+Vector3(2.096,1.565,-.76),3.13)
	spot("poster","Рассмотреть афишу",w.street.STOP+Vector3(2.89,1.42,.036),2.3)
	spot("phone","Снять трубку",w.street.PHONE+Vector3(-.19,1.68,.266),2.17)
	spot("press","Заглянуть в киоск",w.street.KIOSK+Vector3(-.46,1.628,1.63),2.42)
	market()
	add_child(yard)
	yard.build(self)
	add_child(house)
	house.build(self)
	w.finish_batches()

func spot(id:String,title:String,point:Vector3,reach:=2.54,radius:=.66,follow=null)->Dictionary:
	var s={"id":id,"title":title,"point":point,"reach":reach,"radius":radius,"follow":follow,"on":true}
	anchors.append(s)
	by_key[id]=s
	return s

func target(s):
	return s.point if s.follow==null else s.follow.to_global(s.point)

func door(id:String,model:String,pos:Vector3,width:float,height:float,base:=0.,thick:=.099,title:="Открыть дверь"):
	var n=StaticBody3D.new()
	n.name=id
	add_child(n)
	n.position=pos
	n.rotation.y=base
	var m=w.place(model,Vector3.ZERO,0,n)
	var shape=w.wall(Vector3(width*.5,height*.5,0),Vector3(width,height,thick),0,n)
	var focus=pos+Basis(UP,base)*Vector3(width*.68,1.18,0)
	var s=spot(id,title,focus,2.38,.745)
	var d={"id":id,"body":n,"leaf":m,"shape":shape,"base":base,"from":0.,"goal":0.,"angle":0.,"t":1.,"anchor":s,"closed_point":focus,"name":title,"width":width,"handle":null}
	doors[id]=d
	return d

func is_open(id:String):
	return doors.has(id) and absf(doors[id].goal)>.5

func swing(id:String,pos:Vector3,quiet:=false,force_open:=false):
	var d=doors[id]
	if d.t<.98 and not force_open:return false
	var rel=d.body.position
	var side=Basis(UP,-d.base)*(pos-rel)
	var opening=absf(d.goal)<.5 or force_open
	if not opening and abs(side.z)<.54 and side.x>-.16 and side.x<d.width+.23:
		game.hint("Чуть отойду от двери.")
		return false
	d.from=d.angle
	var stop_angle={"gate":1.489,"unit":1.455,"entrance":1.516,"vestibule":1.513,"shopdoor":1.524}.get(id,1.509)
	d.goal=(stop_angle if side.z>0 else -stop_angle) if opening else 0.
	d.t=0.
	if not quiet:
		game.sound.at("latch" if opening else "shut",d.closed_point,-6,14.,1.06 if opening else .91)
		if opening:game.sound.at("hinge",d.closed_point,-24.,12.,1.27)
		d.anchor.title="Закрыть дверь" if opening else d.name
	if quiet:
		d.t=1.
		apply_swing(d)
	return true

func apply_swing(d):
	var u=smoothstep(.351,1.,d.t)
	d.angle=lerp(d.from,d.goal,u)
	d.body.rotation.y=d.base+d.angle
	var at=d.body.to_global(Vector3(d.width*.78,1.18,0))
	d.anchor.point=at.lerp(d.closed_point,.11)
	if d.handle:d.handle.rotation.z=.33*sin(smoothstep(.09,.76,d.t)*PI)
	d.anchor.title="Закрыть дверь" if absf(d.goal)>.5 else d.name

func closest(camera:Camera3D)->Dictionary:
	var eye=camera.global_position
	var f=-camera.global_basis.z
	var best:Dictionary={}
	var score=4.6
	for s in anchors:
		if not s.on:continue
		var pt=target(s)
		var v:Vector3=pt-eye
		var l=v.length()
		if l>s.reach or l<.02:continue
		var ahead=f.dot(v)
		if ahead/l<.545:continue
		var miss=sqrt(maxf(0.,l*l-ahead*ahead))
		if miss>s.radius+.096*l:continue
		var rank=miss/(.52+s.radius)+l*.12+(1.-ahead/l)*.72
		if rank>=score:continue
		var q=PhysicsRayQueryParameters3D.create(eye,pt,1)
		var hit=get_world_3d().direct_space_state.intersect_ray(q)
		if not hit.is_empty() and hit.position.distance_to(pt)>.44:
			if not doors.has(s.id) or hit.collider!=doors[s.id].body:continue
		best=s
		score=rank
	return best

func market():
	w.place("Market",SHOP,0,null,95.)
	w.wall(SHOP+Vector3(0,-.032,0),Vector3(18.96,.111,10.03))
	w.wall(SHOP+Vector3(0,1.69,-4.918),Vector3(19.,3.42,.24))
	w.occlude(SHOP+Vector3(0,1.62,-4.93),Vector3(18.8,3.18,.12))
	w.wall(SHOP+Vector3(0,3.56,0),Vector3(19.,.34,10.27))
	for s in [-1,1]:
		w.wall(SHOP+Vector3(s*9.347,1.76,0),Vector3(.319,3.51,10.))
		w.occlude(SHOP+Vector3(s*9.34,1.58,0),Vector3(.22,3.13,9.68))
		w.wall(SHOP+Vector3(s*5.05,1.7,4.94),Vector3(8.86,3.43,.32))
		w.wall(SHOP+Vector3(s*1.04,.644,5.464),Vector3(.108,1.292,.887))
		w.wall(SHOP+Vector3(s*5.31,.383,4.611),Vector3(2.21,.78,.31))
	door("shopdoor","ShopDoor",SHOP+Vector3(-.62,0,4.94),1.243,2.399)
	store_interior=w.holder("Inside28",self)
	var inside=store_interior
	contact(inside,SHOP+Vector3(4.226,.027,-.41),Vector2(2.8,6.174),.75,7.)
	contact(inside,SHOP+Vector3(-2.72,.027,0),Vector2(6.84,2.7),.81,7.)
	contact(inside,SHOP+Vector3(0,.026,-4.416),Vector2(24.,2.423),.79,6.)
	for s in [-1,1]:contact(inside,SHOP+Vector3(s*8.79,.026,-2.),Vector2(2.44,11),.77,6.)
	for x in [4.124,4.265]:
		for z in range(3):contact(inside,SHOP+Vector3(x,1.003,-.3+z*.133),Vector2(.195,.193),.71)
	contact(inside,SHOP+Vector3(4.226,1.003,-1.329),Vector2(1.01,1.07),.73,4.)
	for i in range(7):
		var pt=SHOP+Vector3((i-3)*2.517,0,-4.38)
		w.place("Shelf"+str([1,0,2,3,4,1,3][i]),pt,0,inside)
		w.wall(pt+Vector3.UP*1.2,Vector3(2.47,2.443,.688))
		if i==1:spot("tea","Рассмотреть пачки чая",pt+Vector3(.0865,1.623,.33),2.91,.897)
	for i in range(2):
		var at=SHOP+Vector3(-8.678,0,-2.+2.72*i)
		w.place("Breads" if i==0 else "Shelf1",at,PI*.5,inside)
		w.wall(at+UP*1.1,Vector3(.88,2.22,2.6))
		if i==0:spot("bread","Подойти к хлебной полке",at+Vector3(.47,1.33,0))
		var shelf=SHOP+Vector3(8.811,0,-2.01+i*2.72)
		w.place("Shelf"+str(2+i),shelf,-PI*.5,inside)
		w.wall(shelf+UP*1.13,Vector3(.66,2.29,2.54))
	# Collectible in front of the shelf, just inside its lip.
	pack=w.place("TeaPacket",SHOP+Vector3(-4.9475,1.626,-4.208),0,inside,7.4)
	w.place("Register",SHOP+Vector3(4.226,0,-.41),0,inside)
	w.wall(SHOP+Vector3(4.226,.506,-.41),Vector3(1.174,1.012,4.956))
	spot("cash","Поговорить с Лидой",SHOP+Vector3(4.44,1.391,-.61),3.1,.96)
	for i in [-1,1]:
		for j in [0,1]:
			w.place("Shelf"+str(2+j),SHOP+Vector3(-3.977+2.46*j,0,.303*i),0 if i==1 else PI,inside)
	w.wall(SHOP+Vector3(-2.72,1.16,0),Vector3(4.932,2.33,1.185))
	w.occlude(SHOP+Vector3(-2.72,1.064,0),Vector3(4.77,2.076,.8))
	for x in [-5.6,1.96,6.21]:
		for z in [-2.43,2.]:
			var h=w.omni(SHOP+Vector3(x,2.69,z),Color("ffeac5") if x!=1.96 else Color("f8ffdb"),6.72,3.66,false,inside)
			h.omni_attenuation=1.35
			markets.append(h)
	w.omni(SHOP+Vector3(0,2.636,5.716),WARM,5.,3.47)
	w.street.halo(SHOP+Vector3(0,2.832,5.82),2.42,WARM,.91)
	w.place("Bin",SHOP+Vector3(2.673,0,5.535))
	w.wall(SHOP+Vector3(2.673,.383,5.535),Vector3(.55,.823,.473))

func zone(pos:Vector3)->String:
	if pos.x> -14.43 and pos.x<4.42 and pos.z<39.971 and pos.z>30.04:return "shop"
	if absf(pos.x-GARAGE.x)<1.77 and pos.z<GARAGE.z and pos.z>GARAGE.z-6.09:return "workshop"
	return house.zone(pos)

func tick(dt:float):
	for d in doors.values():
		if d.t<1.:
			d.t=minf(1.,d.t+dt*1.52)
			apply_swing(d)
	yard.tick(dt)
	house.tick(dt)
	counter_tick+=1
	if counter_tick%6==1:
		var eye=game.camera.global_position
		store_interior.visible=eye.distance_to(SHOP)<36. and eye.z>29.
		for light in markets:
			light.shadow_enabled=store_interior.visible and w.level>0 and absf(light.position.x-eye.x)<3.79 and absf(light.position.z-eye.z)<2.25 and eye.z<41.
			light.light_energy=3.49 if eye.z<41. or eye.z>26. else 0.
func contact(parent,pt:Vector3,size:Vector2,amount=.6,shape=2.):
	var geo=MeshInstance3D.new()
	var m=PlaneMesh.new()
	m.size=size
	var shade=ShaderMaterial.new()
	shade.shader=preload("res://shaders/contact.gdshader")
	shade.set_shader_parameter("density",amount)
	shade.set_shader_parameter("shape",shape)
	m.material=shade
	geo.mesh=m
	geo.position=pt
	geo.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	geo.visibility_range_end=25.
	parent.add_child(geo)
	return geo
