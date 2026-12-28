extends Node3D
## Metres. North is -Z. The central avenue and courts are loaded continuously.
var game
var lib
var street=preload("res://scripts/street.gd").new()
var camera:Camera3D
var coll:StaticBody3D
var rooms:Array=[]
var pending:Dictionary={}
var batches:Array=[]
var occluders:Array=[]
var actors:Node3D
var decor:Node3D
var lamps:Array=[]
var draws:int=0
var clock:float=0
var room_pass:int=0
var last_visible:int=0
var level:int=2
var rand=RandomNumberGenerator.new()
const UP = Vector3.UP
const WARM = Color("ffba77")

func build(root):
	game=root
	lib=root.lib
	camera=root.camera
	rand.seed=9875
	coll=StaticBody3D.new()
	coll.name="Collision"
	add_child(coll)
	actors=holder("Live")
	decor=holder("Quarter")
	var ground=MeshInstance3D.new()
	var plane=PlaneMesh.new()
	plane.size=Vector2(330,260)
	plane.material=lib.material("snow").duplicate()
	plane.material.uv1_scale=Vector3(85,68,1)
	ground.mesh=plane
	decor.add_child(ground)
	wall(Vector3(0,-.3,0),Vector3(126,.6,155))
	# Four five-storey buildings and the two wings of number 8
	block(Vector3(-42,0,9),PI*.5,5,5,0,true)
	block(Vector3(42,0,9),-PI*.5,5,5,2,true)
	block(Vector3(-8,0,66),PI,5,6,0,true)
	block(Vector3(-26,0,-58),0,5,4,2,true)
	block(Vector3(-14,0,-27),0,9,2,0,true)
	block(Vector3(22,0,-27),0,9,2,0,true)
	# Distant skyline
	for x in [-108,-64,54,104]:
		block(Vector3(x,0,71),PI,5,4,0,false)
	for x in [-70,74]:
		block(Vector3(x,0,-17),PI*.5*sign(-x),7,6,2,false)
	block(Vector3(25,0,-77),0,9,5,0,false)
	for direction in [-1,1]:
		block(Vector3(84*direction,0,51),PI*.5*sign(-direction),5,5,0,false)
		block(Vector3(77*direction,0,40),0,5,4,2,false)
	add_child(street)
	street.build(self,ground)
	finish_batches()
	lighting()

func holder(title:String,parent=null)->Node3D:
	var n=Node3D.new()
	n.name=title
	(parent if parent else self).add_child(n)
	return n

func wall(pos:Vector3,size:Vector3,yaw:float=0,parent=null)->CollisionShape3D:
	var c=CollisionShape3D.new()
	var shape=BoxShape3D.new()
	shape.size=size
	c.shape=shape
	(parent if parent else coll).add_child(c)
	c.position=pos
	c.rotation.y=yaw
	return c

func occlude(pos:Vector3,size:Vector3,yaw:float=0):
	var c=OccluderInstance3D.new()
	var b=BoxOccluder3D.new()
	b.size=size
	c.occluder=b
	add_child(c)
	c.position=pos
	c.rotation.y=yaw
	occluders.append(c)

func place(key:String,pos:Vector3,yaw:float=0,parent=null,limit:float=0)->MeshInstance3D:
	var a=MeshInstance3D.new()
	a.name=key
	a.mesh=lib.meshes[key]
	a.position=pos
	a.rotation.y=yaw
	a.visibility_range_end=limit
	(parent if parent else decor).add_child(a)
	return a

func batch(key:String,pos:Vector3,yaw=0.,scale=Vector3.ONE,limit=0.,begin=0.,shadow=true,cell=28.):
	var id=[key,limit,begin,shadow,floor(pos.x/cell),floor(pos.z/cell)]
	if not pending.has(id):pending[id]=[]
	pending[id].append(Transform3D(Basis(UP,yaw).scaled_local(scale),pos))

func finish_batches():
	for id in pending:
		var obj=MultiMeshInstance3D.new()
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=lib.meshes[id[0]]
		mm.instance_count=pending[id].size()
		for i in mm.instance_count:mm.set_instance_transform(i,pending[id][i])
		obj.multimesh=mm
		obj.name=id[0]
		obj.visibility_range_end=id[1]
		obj.visibility_range_begin=id[2]
		if not id[3]:obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		decor.add_child(obj)
		batches.append(obj)
	pending.clear()

func omni(pos:Vector3,tone:Color,r:float,power:float,shadows:=false,parent=null)->OmniLight3D:
	var n=OmniLight3D.new()
	n.position=pos
	n.light_color=tone
	n.omni_range=r
	n.omni_attenuation=1.3
	n.light_energy=power
	n.shadow_enabled=shadows
	n.shadow_blur=1.35
	n.distance_fade_enabled=true
	n.distance_fade_begin=maxf(r*2.,17.)
	n.distance_fade_length=9.
	(parent if parent else self).add_child(n)
	return n

func block(origin:Vector3,yaw:float,floors:int,count:int,style:int,real:bool):
	var basis=Basis(UP,yaw)
	var width=count*12.
	if real:
		wall(origin+basis*Vector3(0.,floors*1.5,-6),Vector3(width,floors*3.,12),yaw)
		occlude(origin+basis*Vector3(0.,floors*1.5,-6),Vector3(width-.4,floors*3.-.4,5.5),yaw)
	for side in [0,1] if real else [0]:
		var angle=yaw+side*PI
		var b=Basis(UP,angle)
		var off=origin+basis*Vector3(0,0,-12*side)
		for i in count:
			var mid=(i+.5)*12-width/2
			var section=off+b*Vector3(mid,0,0)
			for j in floors:
				var apt=section+UP*3*j
				var k=style+(1 if i%2==1 and j>0 else 0)
				if real and side==0 and j<5 and (j+i+style)%3!=0:
					batch("OpenBay"+str(k),apt,angle)
					add_room(apt+b*Vector3(-4.5,0,0),angle,(i+2*j+style)%4)
				else:
					batch(("Bay" if real and side==0 and j<5 else "FarBay")+str(k),apt,angle,Vector3.ONE,0.,0.,real)
				if real and side==0 and j>0 and rand.randf()<.24:
					batch("Cooler",apt+b*Vector3(2.951,1.27,0),angle,Vector3.ONE,45.)
			if side==0:
				batch("Roof",section+UP*floors*3,angle,Vector3.ONE,0.,0.,false)
			if real and side==0:
				batch("Rainpipe",section+b*Vector3(5.83,0,0),angle,Vector3(1,floors/5.,1),69.)
				batch("Decay"+str(i%3),section,angle,Vector3.ONE,47.)
				if floors==5:
					var pt=section+b*Vector3(-1.5,.0,.315)
					batch("DoorBay",pt,angle)
					omni(pt+b*Vector3(0,2.12,.79),WARM,5.,2.4)
					wall(pt,Vector3(3.,2.8,.68),angle)
	if real:
		for side in [-1,1]:
			for j in floors:
				batch("Endwall",origin+basis*Vector3(side*width/2,j*3.,-6),yaw+PI*.5*side)

func add_room(origin:Vector3,yaw:float,k:int):
	var shade=place("RoomShade",origin,yaw)
	shade.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	rooms.append({"at":origin+UP*1.65,"out":Basis(UP,yaw)*Vector3.BACK,"index":k,"shade":shade,"room":null,"visible":false})

func room_lod(force:=false):
	if not camera:return
	var at=camera.global_position
	var eye=-camera.global_basis.z
	var vis=0
	var dist=[17.,25.,33.][level]
	var i=0
	for r in rooms:
		i+=1
		var delta=r.at-at
		var l=delta.length()
		var show:bool=l<dist+(2.2 if r.visible else 0.) and delta.dot(r.out)<-.18 and delta.dot(eye)>0.
		if show:
			var crossdir=r.out.cross(UP)*.89
			show=camera.is_position_in_frustum(r.at) or camera.is_position_in_frustum(r.at+crossdir) or camera.is_position_in_frustum(r.at-crossdir)
		if show and (force or not r.visible or (room_pass+i)%4==0):
			var query=PhysicsRayQueryParameters3D.create(at,r.at+r.out*.18,1)
			query.collide_with_areas=false
			show=get_world_3d().direct_space_state.intersect_ray(query).is_empty()
		if show!=r.visible:
			if show and r.room==null:
				r.room=place("Room"+str(r.index),r.shade.position,r.shade.rotation.y)
				r.room.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			r.shade.visible=not show
			r.visible=show
			if r.room:r.room.visible=show
		if show:vis+=1
	room_pass+=1
	last_visible=vis

func lighting():
	pass

func _physics_process(dt):
	clock+=dt
	room_lod()
