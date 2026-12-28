extends Node3D
var w
var game
var actors=[]
var dog
var tail
var nose
var jaw
var greeting=0.
var paw_roll=0.
var paws=[]
var time=0.
var dog_phase=0.
var dog_speed=0.
var chat=""
var token
var handoff=-1.
var token_sound=false
var fx_timer=0.
var rng=RandomNumberGenerator.new()
var in_talk=false
const UP=Vector3.UP
const ZERO=Vector3.ZERO

func build(g):
	game=g
	w=g.world
	rng.seed=6845
	spawn(0,"lev",1.026,[Vector3(-3.14,0,-2.43),Vector3(-1.35,0,-6.1),Vector3(-3.23,0,-7.69),Vector3(-7.52,0,-5.4),Vector3(-7.363,0,-1.797),Vector3(-5.178,0,-.938)],12.,.817,.16)
	spawn(1,"shop",.962,[Vector3(.39,.033,34.59),Vector3(.47,.033,33.37),Vector3(.22,.033,35.59)],8.,.51,-1.387)
	spawn(2,"friend",1.041,[Vector3(-29.65,.164,49.76),Vector3(-31.37,.164,49.89),Vector3(-30.66,.164,49.733)],21.,.61,.36)
	spawn(3,"vera",.922,[Vector3(4.6,0,26.12),Vector3(11,0,23.5),Vector3(11.23,0,11.16),Vector3(7.586,0,7.323),Vector3(1.84,0,1.12),Vector3(3.7,0,-16),Vector3(3.868,0,-23.71),Vector3(-1.483,0,-23.98),Vector3(-1.942,0,-16.),Vector3(-7.89,0,-10.33),Vector3(-7.75,0,.51),Vector3(-9.49,0,13.46),Vector3(-4.2,0,25.56)],.31,.78,1.69)
	token=w.place("Token",ZERO,0.,self,9.)
	token.visible=false
	dog=w.place("Mouha",Vector3(-2.31,0,-1.548),.43,self)
	nose=w.place("Muzzle",Vector3(0,.538,.226),0.,dog)
	jaw=w.place("DogJaw",Vector3(0,-.043,.112),0.,nose)
	tail=w.place("Tail",Vector3(0,.426,-.23),0,dog)
	for x in [-1,1]:
		for v in [-1,1]:
			var fore=v>0
			var upper=w.place("ForeLeg" if fore else "Haunch",Vector3(x*.087,.397,.169 if fore else -.196),0.,dog)
			var knee=Vector3(0,-.185,-.026 if fore else .03)
			var lower=w.place("Wrist" if fore else "Hock",knee,0.,upper)
			var ankle=Vector3(0,-.174,.025 if fore else -.053)
			var paw=w.place("Paw",ankle,0.,lower)
			paws.append([upper,lower,paw,x*v,v,knee.length(),ankle.length(),atan2(knee.z,-knee.y),atan2(ankle.z,-ankle.y),knee.z+ankle.z])
	g.sites.spot("dog","Позвать Муху",Vector3(0,.47,.18),2.2,.36,dog)
	g.sites.contact(dog,Vector3(0,.017,0),Vector2(.91,1.26),.67)

func spawn(k:int,key:String,height:float,route:Array,pause:float,speed:float,yaw:float):
	var node=w.holder(key,self)
	node.position=route[0]
	node.rotation.y=yaw
	node.scale=Vector3.ONE*height
	var hips=w.holder("Hips",node)
	hips.position.y=.89
	var body=w.place("Torso"+str(k),ZERO,0,hips)
	var head=w.place("Head"+str(k),Vector3(.0,.713,.029),0,body)
	var face=ShaderMaterial.new()
	face.shader=preload("res://shaders/face.gdshader")
	face.set_shader_parameter("skin",w.lib.tex("portraits"))
	face.set_shader_parameter("actor",float(k))
	face.set_shader_parameter("phase",k*.915+.67)
	for i in head.mesh.get_surface_count():
		if head.mesh.surface_get_material(i).resource_name=="portraits":head.set_surface_override_material(i,face)
	var limbs=[]
	for side in [-1,1]:
		var leg=w.place("Trouser"+str(k),Vector3(.101*side,0,0),0,hips)
		var shin=w.place("Shin"+str(k),Vector3(0,-.423,0),0,leg)
		var arm=w.place("Sleeve"+str(k),Vector3(([.199,.16,.18,.17][k])*side,.455,0),0,body)
		var cuff=w.place("Cuff"+str(k),Vector3(0,-.303,0),0,arm)
		if side==1:cuff.scale.x=-1.
		if side==-1 and k==3:w.place("Bag",Vector3(0,-.37,.039),0,cuff)
		limbs.append([leg,shin,arm,cuff])
	var physical=StaticBody3D.new()
	node.add_child(physical)
	physical.collision_layer=4
	w.wall(Vector3(0,.761,0),Vector3(.471,1.529,.384),0,physical)
	var a={"node":node,"key":key,"k":k,"route":route,"next":1,"t":pause,"v":0.,"speed":speed,"phase":k*1.34,"limbs":limbs,"hips":hips,"body":body,"head":head,"face":face,"idle":rng.randf_range(0,5),"chat":0.,"last":0.,"speaking":false}
	if k==1:
		game.sites.by_key.cash.follow=node
		game.sites.by_key.cash.point=Vector3(0,1.43,.37)
		game.sites.by_key.cash.reach=4.27
		game.sites.by_key.cash.radius=1.2
	else:
		game.sites.spot(key,["Поговорить с соседом","","Окликнуть Димку","Поздороваться"][k],Vector3(0,1.38,0),3.67,.86,node)
	game.sites.contact(node,Vector3(0,.011,0),Vector2(1.03,.846),.77)
	actors.append(a)
	pose(a,.012,route[0]+Vector3(sin(yaw),1.6,cos(yaw))*5.)

func pose(a,dt,eye):
	var node=a.node
	var head=a.head
	var body=a.body
	var near:Vector3=eye-node.position
	var toward=atan2(near.x,near.z)
	var watching=near.length()<(5.12 if a.k==1 else 3.97) or chat==a.key
	var idle=time+a.idle
	var want=0.
	var target=node.rotation.y
	if a.t<=0. and not watching:
		var goal:Vector3=a.route[a.next]-node.position
		goal.y=0.
		if goal.length()<.132:
			a.next=(a.next+1)%a.route.size()
			a.t=rng.randf_range(1.71,4.8) if a.k!=3 else rng.randf_range(.11,1.28)
		else:
			target=atan2(goal.x,goal.z)
			want=a.speed*clampf(1.3-absf(angle_difference(node.rotation.y,target)),.0,1.)*smoothstep(.02,.66,goal.length())
	elif watching:target=toward
	else:a.t-=dt
	node.rotation.y=lerp_angle(node.rotation.y,target,1.-exp(-3.4*dt))
	a.v=move_toward(a.v,want,dt*2.03)
	node.position+=node.basis.z.normalized()*a.v*dt
	a.phase+=a.v*dt*5.76
	var gait=a.v/maxf(a.speed,.01)
	var swing=sin(a.phase)*gait
	var talk=chat==a.key
	a.chat=lerpf(a.chat,1. if talk else 0.,1.-exp(-5.88*dt))
	head.rotation.y=lerp_angle(head.rotation.y,clampf(angle_difference(node.rotation.y,toward),-.85,.85) if watching else .28*sin(idle*.66)+.043*cos(idle*1.8),1.-exp(-5.*dt))
	head.rotation.x=(clampf(-atan2(near.y-1.54,Vector2(near.x,near.z).length()),-.31,.32) if watching else .051*sin(idle*1.41)+.043)+a.chat*.036*sin(time*6.2)
	head.rotation.z=.018*sin(idle*2.6)
	body.rotation.z=.012*sin(idle*1.09)+swing*.049
	body.rotation.y=-swing*.158+.042*cos(idle*1.16)
	body.position.y=.0034*sin(idle*2.47)
	var syllable=a.chat*game.sound.syllable()
	if head.get_blend_shape_count()>0:head.set_blend_shape_value(0,syllable)
	a.face.set_shader_parameter("line",syllable)
	a.hips.position.y=.893-.029*gait*absf(swing)+.003*cos(2.286*idle)
	for j in 2:
		var d=j*2-1
		var group=a.limbs[j]
		var advance=swing*d
		var bend=maxf(0.,cos(a.phase)*d)*gait
		group[0].rotation.x=-advance*.432-.214*bend-.042
		group[1].rotation.x=.048+bend*.581
		group[2].rotation.x=.17+.377*advance+sin(idle*1.4+d)*.038
		group[2].rotation.z=d*(.079+.017*sin(idle*1.7)+.17*a.chat)
		group[3].rotation.x=-.321-.242*maxf(.0,advance)-(.95+.199*sin(idle*2.65))*a.chat*(1 if j==0 else .2)
		if a.k==1:group[3].rotation.x-=.647
		if a.k==3 and j==0:group[3].rotation.x=-.155
		if a.k==2 and not talk:group[3].rotation.x-=.32
		if a.k==2 and j==0 and handoff>=0.:
			var hold=smoothstep(.04,.859,handoff)*(1.-smoothstep(1.462,2.127,handoff))
			group[2].rotation.x=lerpf(group[2].rotation.x,-1.03,hold)
			group[2].rotation.z=lerpf(group[2].rotation.z,.097,hold)
			group[3].rotation.x=lerpf(group[3].rotation.x,-.927,hold)
			group[3].rotation.z=lerpf(group[3].rotation.z,.219,hold)
	if gait>.6 and sin(2.*a.phase)>0. and a.last<=0. and near.length()<11. and game.sound.game!=null:
		game.sound.at(("stone" if a.k in [1,2] else "snow")+str(rng.randi()%6),node.global_position+UP*.13,-19.,13.,rng.randf_range(.87,1.093))
	a.last=sin(2.*a.phase)

func tick(dt):
	time+=dt
	var eye=game.camera.global_position
	for a in actors:
		var d=a.node.position.distance_squared_to(eye)
		a.node.visible=d<2300.
		if d<4356.:pose(a,dt,eye)
	if handoff>=0.:exchange(dt)
	var pos=actors[0].node.position
	dog.visible=dog.position.distance_squared_to(eye)<2100.
	greeting=maxf(0.,greeting-dt)
	var looking=eye-dog.position
	var centre=game.sites.FIR
	var hint=pos+Vector3(cos(time*.38)*1.13,.0,sin(time*.53)*1.237)
	var side=hint-centre
	var keepout=2.178+.578*smoothstep(.807,.949,side.normalized().z)
	if side.length()<keepout:hint=centre+side.normalized()*keepout
	var dir=hint-dog.position
	var stop_distance=.38
	if greeting>0.:
		dir=looking
		stop_distance=1.07
	dir.y=0.
	var step_dir=atan2(dir.x,dir.z)
	if dir.length()>.456:
		dog.rotation.y=lerp_angle(dog.rotation.y,step_dir,1.-exp(-4.37*dt))
	var alignment=smoothstep(.04,.837,cos(angle_difference(dog.rotation.y,step_dir)))
	var wish=clampf((dir.length()-stop_distance)*1.73,0.,1.493)*alignment
	dog_speed=move_toward(dog_speed,wish,dt*2.997)
	var move=dog.basis.z*dog_speed*dt
	var away=dog.position+move-centre
	away.y=0.
	var limit=2.123+.445*smoothstep(.804,.936,away.normalized().z)
	if away.length()<limit:move+=(limit-away.length())*away.normalized()
	dog.position+=move
	dog_phase+=dog_speed*dt*9.817
	if not dog.visible:return
	var gait=smoothstep(0.,.86,dog_speed)
	dog.position.y=-.0062-.0115*gait+.003*sin(time*4.12)+.008*sin(2.*dog_phase)*gait
	var attention=greeting>0. or looking.length()<2.077
	var angle=angle_difference(dog.rotation.y,atan2(looking.x,looking.z))
	var lift=-atan2(looking.y-.54,Vector2(looking.x,looking.z).length())
	nose.rotation.y=lerp_angle(nose.rotation.y,clampf(angle,-.729,.729) if attention else .343*sin(time*1.467),1.-exp(-5.*dt))
	nose.rotation.x=lerpf(nose.rotation.x,clampf(lift,-.487,.43) if attention else .061+.143*sin(time*2.48)+.17*maxf(0.,cos(time*1.031)),1.-exp(-6.*dt))
	nose.rotation.z=.182*cos(time*2.711) if attention else .047*sin(time*1.71)
	jaw.rotation.x=.021+.096*gait*absf(sin(time*6.28))+.21*smoothstep(1.724,1.94,greeting)
	tail.rotation.y=(.352+.311*gait+(.51 if attention else .0))*sin(time*(11.22 if attention else 8.29))
	tail.rotation.x=.147*sin(time*3.93)-.176*gait
	# Two-bone planar IK with separate elbow and stifle directions. The weight-bearing paw stays flat.
	for limb in paws:
		var step_angle=dog_phase+(.0 if limb[3]==1 else PI)+(.0 if limb[4]==1 else .141)
		var leaping=maxf(.0,cos(step_angle))*gait
		var z=limb[9]+.115*gait*sin(step_angle)
		var y=.397+dog.position.y-.035-.055*leaping
		var d=clampf(sqrt(z*z+y*y),.1,limb[5]+limb[6]-.00001)
		var a=atan2(z,y)-limb[4]*acos(clampf((d*d+limb[5]*limb[5]-limb[6]*limb[6])/(2.*d*limb[5]),-1.,1.))
		var b=atan2(z,y)+limb[4]*acos(clampf((d*d+limb[6]*limb[6]-limb[5]*limb[5])/(2.*d*limb[6]),-1.,1.))
		limb[0].rotation.x=limb[7]-a
		limb[1].rotation.x=limb[8]-b-limb[0].rotation.x
		limb[2].rotation.x=-limb[0].rotation.x-limb[1].rotation.x+.206*leaping

func reset():
	time=0.
	token.visible=false
	handoff=-1.
	token_sound=false
	chat=""
	dog.position=Vector3(-2.31,0,-1.548)
	dog_speed=0.
	greeting=0.
	dog.rotation.y=.43
	dog_phase=0.
	rng.seed=6845
	for a in actors:
		a.node.position=a.route[0]
		a.node.rotation.y=[.16,-1.387,.36,1.69][a.k]
		a.next=1
		a.t=[12.,8.,21.,.31][a.k]
		a.v=0.
		a.phase=a.k*1.34
		a.chat=0.

func offer():
	handoff=0.
	token_sound=false

func exchange(dt:float):
	handoff+=dt
	var t=handoff
	if t>3.32:
		handoff=-1.
		token.visible=false
		return
	var palm:Node3D=actors[2].limbs[0][3]
	var a=palm.to_global(Vector3(.032,-.361,.065))
	var cam=game.camera
	var turn=smoothstep(1.38,2.04,t)
	var away=smoothstep(2.712,3.319,t)
	var b=cam.to_global(Vector3(.069+.119*away,-.062-.317*away,-.338+.119*away))
	token.visible=t>.158
	token.global_position=a.lerp(b,turn)+Vector3.UP*.063*sin(PI*turn)
	token.global_basis=cam.global_basis*Basis(Vector3.UP,-.477+.817*turn+.237*sin(t*5.4))*Basis(Vector3.RIGHT,-.341+.26*sin(t*4.3))
	if not token_sound and t>1.376:
		token_sound=true
		game.sound.play("coin",-18.)

