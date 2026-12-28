extends RefCounted
## A second player-free pass over the real collision world. It logs contact positions,
## not only route control points, so that curved avoidance and stopping are covered.
var g
var crew=[]
var count=0
var contacts={}
var monitor
var elapsed=0.
var previous={}
var travelled={}
var air={}
var toe_max=0.
var toe_min=99.
var hit_count=0
var requests=0

func begin(root):
	g=root
	monitor=PhysicsShapeQueryParameters3D.new()
	monitor.collision_mask=1
	monitor.shape=CapsuleShape3D.new()
	for actor in g.people.actors:crew.append([actor.key,actor.node,.197,1.52])
	crew.append(["mouha",g.people.dog,.131,.51])
	for row in crew:
		previous[row[0]]=row[1].position
		travelled[row[0]]=0.
		air[row[0]]=Vector2(12.,-12.)

func check():
	count+=1
	var space=g.get_world_3d().direct_space_state
	for row in crew:
		var id=row[0]
		var at=row[1].global_position
		travelled[id]+=previous[id].distance_to(at)
		previous[id]=at
		var ray=PhysicsRayQueryParameters3D.create(at+Vector3.UP*.28,at-Vector3.UP*.51,1)
		var below=space.intersect_ray(ray)
		requests+=1
		var delta=at.y-below.position.y if below else 10.
		air[id]=Vector2(minf(delta,air[id].x),maxf(delta,air[id].y))
		monitor.shape.radius=row[2]
		monitor.shape.height=row[3]
		monitor.transform=Transform3D(Basis.IDENTITY,at+Vector3.UP*(row[3]*.5+.082))
		var hits=space.intersect_shape(monitor,4)
		requests+=1
		if id=="mouha":
			for forward in [-.237,.352]:
				monitor.transform=Transform3D(Basis.IDENTITY,at+Vector3.UP*.391+row[1].basis.z*forward)
				hits+=space.intersect_shape(monitor,4)
				requests+=1
		for h in hits:
			var body=h.collider
			var shape=body.shape_owner_get_owner(body.shape_find_owner(h.shape))
			var key=id+" "+str(shape.global_position)
			if not contacts.has(key):
				contacts[key]=0
				print("TOUCH ",key," actor ",at," obstacle ",shape.get_parent().name," ",shape.shape.get_class()," size ",shape.shape.get("size"))
			contacts[key]+=1
			hit_count+=1
	for chain in g.people.paws:
		var dist=chain[2].global_position.y-.032
		toe_min=minf(toe_min,dist)
		toe_max=maxf(toe_max,dist)

func report(runner):
	print("PATHS samples=",count," queries=",requests," touched=",hit_count," obstacles=",contacts," paths=",travelled," ground=",air," paws=",toe_min," to ",toe_max)
	runner.verify(hit_count==0,"solid obstacle on a walking route")
	for row in crew:
		var id=row[0]
		runner.verify(air[id].x>-.042 and air[id].y<.046,"walking height "+id)
		runner.verify(travelled[id]>2.5,"stationary "+id)
	runner.verify(toe_min>-.017 and toe_max<.1,"paw contact")

