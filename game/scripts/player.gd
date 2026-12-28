extends CharacterBody3D
## Desired heading belongs to the collider. Neck and visual pose have independent response.
var game
var neck:Node3D
var eye:Camera3D
var capsule:CollisionShape3D
var hand:MeshInstance3D
var clutch:MeshInstance3D
var parka:MeshInstance3D
var clasp_error=0.
var arm_pivot=Vector3.ZERO
var intensity=.68
var sensitivity=1.
var fov=92.
var pitch=0.
var aim=0.
var shown=0.
var shown_pitch=0.
var lean=0.
var duck=false
var run=false
var head_h=1.65
var cadence=0.
var last_stride=0.
var stride=0.
var gait=0.
var focus_locked=false
var movement_locked=false
var joy=Vector2.ZERO
var touch_run=false
var steps=[]
var next_step=0
var mat="ice"
var partial=0.
var action_time=0.
var action_span=.63
var action_id=""
var action_contact=Vector3.ZERO
var action_finger=false
var action_side=1.
var carried
var grip_from
var carried_default
var lift_progress=0.
var item_from=Vector3.ZERO
var item_goal=Vector3.ZERO
var item_timer=0.
var item_total=0.
var item_rot=Basis.IDENTITY
var item_back=false
var motion_time=0.
var drop=0.
var last_height=0.
var last_velocity=Vector3.ZERO
var wheel=0.
var town_air=false
var clouds=[]
var next_cloud=1.87
var auto_drive=false
var wish=Vector2.ZERO
var auto_run=false
var trace_count=0
var off_floor=0.
var floor_mat=""
var idle=false
const L=Vector3.UP
const STANDING=1.796
const CROUCH=1.286

func build(g):
	game=g
	name="Sasha"
	collision_layer=2
	collision_mask=1|4
	floor_snap_length=.27
	floor_max_angle=deg_to_rad(43.)
	safe_margin=.006
	floor_constant_speed=true
	capsule=CollisionShape3D.new()
	var shape=CapsuleShape3D.new()
	shape.radius=.267
	shape.height=STANDING
	capsule.shape=shape
	capsule.position.y=STANDING*.5
	add_child(capsule)
	neck=Node3D.new()
	neck.name="Head"
	add_child(neck)
	neck.position.y=head_h
	eye=game.camera
	eye.reparent(neck,false)
	eye.name="View"
	eye.keep_aspect=Camera3D.KEEP_WIDTH
	eye.near=.035
	eye.fov=fov
	hand=game.world.place("GlovedHand",Vector3(.22,-.36,-.32),0,eye)
	hand.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	clutch=game.world.place("PhoneGrasp",Vector3.ZERO,0.,eye)
	parka=game.world.place("ParkaArm",Vector3.ZERO,0.,eye)
	for m in [clutch,parka]:
		m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.visible=false
	hand.visible=false
	prepare_steps()
	prepare_breath()
	reset_view(Vector3(-23.95,.014,51.04),1.997,-.021)

func reset_view(pt:Vector3,angle:float,vertical:float):
	position=pt
	aim=angle
	shown=angle
	pitch=vertical
	shown_pitch=vertical
	rotation.y=aim
	neck.rotation.x=vertical
	eye.rotation=Vector3.ZERO
	eye.position=Vector3.ZERO
	velocity=Vector3.ZERO
	last_velocity=velocity
	last_height=pt.y
	drop=0.
	partial=0.
	lean=0.
	stop_input()

func stop_input():
	joy=Vector2.ZERO
	run=false
	touch_run=false
	wish=Vector2.ZERO
	auto_run=false

func set_duck(value):
	if duck==value:return
	if not value:
		var q=PhysicsRayQueryParameters3D.create(global_position+L*1.165,global_position+L*1.85,1)
		if not get_world_3d().direct_space_state.intersect_ray(q).is_empty():return
	duck=value
	var h=CROUCH if duck else STANDING
	capsule.shape.height=h
	capsule.position.y=h*.5

func aim_at(pt:Vector3,instant=false):
	var delta=pt-eye.global_position
	aim=atan2(-delta.x,-delta.z)
	pitch=clampf(atan2(delta.y,Vector2(delta.x,delta.z).length()),-1.369,1.435)
	if instant:
		shown=aim
		shown_pitch=pitch
		rotation.y=aim
		neck.rotation.x=pitch
		eye.rotation=Vector3.ZERO

func turn(relative:Vector2,touch=false):
	var base=.00322 if touch else .00226
	aim=wrapf(aim-relative.x*base*sensitivity,-PI,PI)
	pitch=clampf(pitch-relative.y*base*sensitivity,-1.369,1.435)

func stick(x:int,y:int):
	var v=Vector2(Input.get_joy_axis(0,x),Input.get_joy_axis(0,y))
	return v.normalized()*clampf((v.length()-.165)/.835,0.,1.)

func interaction(span=.69,key=""):
	action_span=span
	action_time=span
	action_id=key if key!="" else game.target.get("id","")
	action_finger=action_id in ["switch","panel","code","tree","tv"] or action_id.begins_with("call")
	hand.mesh=game.lib.meshes["PressHand" if action_finger else "GlovedHand"]
	var s=game.sites.by_key.get(action_id)
	action_contact=game.sites.target(s) if s else eye.to_global(Vector3(.038,-.018,-.64))
	if game.sites.doors.has(action_id):
		var d=game.sites.doors[action_id]
		action_side=signf(d.body.to_local(eye.global_position).z)
	if action_id=="switch":action_contact=game.sites.house.flat.to_global(Vector3(-1.639,1.364,-5.519))
	if action_id.begins_with("call"):
		action_contact.z-=.011

func handle_point():
	var d=game.sites.doors[action_id]
	var grip={"shopdoor":Vector3(1.158,1.12,.177),"entrance":Vector3(1.031,1.047,.197),"vestibule":Vector3(.982,.955,.121),"unit":Vector3(.864,1.103,.134),"gate":Vector3(1.323,1.129,.192)}.get(action_id,Vector3(d.width*.82,1.097,.139))
	grip.z*=action_side
	return d.body.to_global(grip)

func reach(dt):
	action_time=maxf(0.,action_time-dt)
	var t=1.-action_time/action_span
	var q=smoothstep(.015,.399,t)*(1.-smoothstep(.615,1.,t))
	hand.visible=q>.048
	if not hand.visible:return
	if game.sites.doors.has(action_id):action_contact=handle_point()
	var dst=eye.to_local(action_contact)
	if dst.z>=-.07:
		hand.visible=false
		return
	var root=Vector3(.233,-.276,.027)
	var aim=dst*clampf(.776/dst.length(),.02,1.)
	var finger=Vector3(-.039,.196,-.011) if action_finger else Vector3(-.014,.162,-.033)
	var vec=aim-root
	var front=vec.normalized()
	var axis=Vector3.RIGHT.slide(front).normalized()
	if axis.length_squared()<.99:axis=Vector3.BACK
	var orient=Basis(axis,front,axis.cross(front)).rotated(front,-.373 if action_finger else -.838)
	var final=aim-orient*finger
	hand.basis=Basis.from_euler(Vector3(-.89,.15,.19)).slerp(orient,q).orthonormalized()
	hand.position=Vector3(.231,-.457,-.227).lerp(final,q)
	hand.position.x+=.063*sin(PI*q)
	hand.position.y-=.041*sin(PI*q)

func collect(item,span=.94):
	if carried and is_instance_valid(carried):carried.visible=false
	carried=item
	carried_default=carried.global_transform
	item_total=span
	item_timer=span
	carried.visible=true

func carry_tick(dt):
	item_timer=maxf(0.,item_timer-dt)
	var t=1.-item_timer/item_total
	var progress=smoothstep(.246,.94,t)
	var dst=eye.to_global(Vector3(.157,-.064-.347*smoothstep(.64,.98,t),-.587))
	var center=carried.get_aabb().get_center()
	var orient=carried_default.basis.scaled(Vector3.ONE*(1.-.48*progress))
	var loc=(carried_default*center).lerp(dst,progress)+L*.184*sin(progress*PI)
	carried.global_transform=Transform3D(orient,loc-orient*center)
	if t>=1.:end_carry()

func end_carry():
	if is_instance_valid(carried):
		carried.visible=false
		carried.global_transform=carried_default
	carried=null
	item_timer=0.

func prepare_steps():
	var template=PlaneMesh.new()
	template.size=Vector2(.144,.314)
	var surface=StandardMaterial3D.new()
	surface.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	surface.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	surface.albedo_texture=game.lib.tex("sole")
	surface.albedo_color=Color(.51,.57,.68,.65)
	template.material=surface
	for k in 48:
		var stamp=MeshInstance3D.new()
		stamp.mesh=template
		stamp.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		stamp.visibility_range_end=19.
		game.world.actors.add_child(stamp)
		stamp.visible=false
		steps.append(stamp)

func prepare_breath():
	var m=QuadMesh.new()
	m.size=Vector2(.37,.234)
	var sm=ShaderMaterial.new()
	sm.shader=preload("res://shaders/breath.gdshader")
	sm.set_shader_parameter("mist",game.lib.tex("snow_orm"))
	m.material=sm
	var g=MeshInstance3D.new()
	g.mesh=m
	g.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	eye.add_child(g)
	g.visible=false
	clouds=[g,sm]

func puff(dt):
	next_cloud-=dt
	if next_cloud<0.:
		next_cloud=randf_range(1.71,2.5) if run else randf_range(3.26,5.26)
		if town_air and intensity>.025:
			clouds[0].visible=true
			wheel=0.
			if run:game.sound.play("breath",-35.)
	if not clouds[0].visible:return
	wheel+=dt
	clouds[0].position=Vector3(.078*wheel,-.157+.028*wheel,-.224-wheel*.278)
	clouds[0].scale=Vector3.ONE*(.5+wheel)
	clouds[1].set_shader_parameter("breath",maxf(.0,sin(wheel*PI))*intensity*.086)
	if wheel>=1. or not town_air:clouds[0].visible=false

func footstep():
	var what=game.sites.zone(position+L*.4)
	mat=game.world.street.ground_type(position) if what=="street" else "stairs" if what=="hall" else "wood" if what=="flat" else "stone"
	if what=="street" and absf(position.x+30.3)<2.83 and position.z<50.08 and position.z>48.53:mat="stone"
	game.sound.step(mat,run,duck)
	trace_count+=1
	if mat in ["ice","snow"] and position.y<.1:
		var n=steps[next_step]
		n.visible=true
		n.position=position+global_basis.x*(.098 if trace_count%2 else -.098)
		n.position.y=.009
		n.rotation.y=aim+(.106 if trace_count%2==0 else -.105)
		next_step=(next_step+1)%steps.size()

func locomotion(dt:float,enabled:bool):
	var v=Vector2.ZERO
	var sprint=false
	if enabled and not movement_locked:
		if auto_drive:
			v=wish
			sprint=auto_run
		else:
			var keys=Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
			v=(keys+joy+stick(JOY_AXIS_LEFT_X,JOY_AXIS_LEFT_Y)).limit_length()
			sprint=Input.is_physical_key_pressed(KEY_SHIFT) or touch_run or Input.is_joy_button_pressed(0,JOY_BUTTON_LEFT_SHOULDER)
	run=sprint and not duck and v.length()>.23
	var speed=3.74 if run else 1.01 if duck else 1.884
	var ground_move=Basis(L,aim)*Vector3(v.x,0,v.y)*speed
	var momentum=1.-exp(-(17. if v.length()<.08 else 12.85)*dt)
	velocity.x=lerpf(velocity.x,ground_move.x,momentum)
	velocity.z=lerpf(velocity.z,ground_move.z,momentum)
	var y_before=position.y
	var pt=position
	if not movement_locked:
		if not is_on_floor():velocity.y=max(-9.,velocity.y-15.44*dt)
		else:velocity.y=-.27
		move_and_slide()
		if is_on_floor():off_floor=0.
		else:off_floor+=dt
		if position.y< -2.4:reset_view(Vector3(3.74,.04,-23.95),0.,0.)
	else:velocity=Vector3.ZERO
	var step_distance=Vector2(position.x-pt.x,position.z-pt.z).length()
	var rate=step_distance/maxf(.001,dt)
	var desired=minf(1.,rate/1.64)
	if is_on_floor() and enabled:
		stride+=step_distance
		var length=.847 if run else .54 if duck else .693
		cadence+=step_distance*PI/length
		if stride>length:
			stride-=length
			footstep()
	gait=lerpf(gait,desired,1.-exp(-8.5*dt))
	drop=clampf(drop+((y_before-position.y)*.82 if not movement_locked else .0),-.116,.124)*exp(-13.*dt)
	last_velocity=last_velocity.lerp(velocity,1.-exp(-7.5*dt))

func look(dt:float,enabled:bool):
	if enabled and not focus_locked and not auto_drive:
		var joylook=stick(JOY_AXIS_RIGHT_X,JOY_AXIS_RIGHT_Y)
		var arrows=Vector2(float(Input.is_physical_key_pressed(KEY_RIGHT))-float(Input.is_physical_key_pressed(KEY_LEFT)),float(Input.is_physical_key_pressed(KEY_DOWN))-float(Input.is_physical_key_pressed(KEY_UP)))
		var dir=joylook*joylook.length()+arrows
		turn(dir*dt*952.)
	motion_time+=dt
	var error=angle_difference(shown,aim)
	var response=1.-exp(-dt/maxf(.0001,.094*intensity))
	shown=lerp_angle(shown,aim,response)
	shown_pitch=lerpf(shown_pitch,pitch,response)
	rotation.y=aim
	neck.rotation.x=pitch
	head_h=lerpf(head_h,1.139 if duck else 1.655,1.-exp(-dt*10.41))
	neck.position.y=head_h
	# Compose the visual transform against the head without mixing yaw and pitch axes.
	var side=global_basis.x.dot(velocity)
	var target_roll=clampf(-error*.086-side*.0053,-.027,.027)*intensity
	lean=lerpf(lean,target_roll,1.-exp(-9.68*dt))
	var amp=gait*intensity*(1.63 if run else .77 if duck else 1.)
	var sway=sin(cadence)*amp
	var vertical=cos(cadence*2.)*amp
	var accel=global_basis.inverse()*(velocity-last_velocity)
	var off=Vector3(sway*.0122-accel.x*.0074,vertical*.0101+drop*intensity,-.014-.009*accel.z*intensity)
	eye.position=off
	eye.global_basis=Basis(L,shown)*Basis(Vector3.RIGHT,shown_pitch-accel.z*.0037*intensity)*Basis(Vector3.BACK,lean+.0021*sway)
	eye.fov=fov
	if action_time>0.:reach(dt)
	if carried:carry_tick(dt)
	puff(dt)

# The palm follows the object's rigid handle. Its wrist anchors a separate parka
# sleeve at the near edge of the frame, including when aiming sideways.
func grasp(node:MeshInstance3D,local:Vector3,handle:Vector3,amount:float,tea:bool):
	var side=-1.
	var anchor=eye.to_local(node.to_global(local))
	var start=Vector3(side*.311,-.348,-.119)
	var end=start.lerp(anchor,amount)
	var root=Vector3(side*(.436 if tea else .288),-.202 if tea else -.324,-.11 if tea else .037)
	var x=(eye.global_basis.inverse()*node.global_basis*handle).normalized()
	var y=(end-root).slide(x).normalized()
	if y.length_squared()<.8:y=Vector3.FORWARD.slide(x).normalized()
	var z=x.cross(y).normalized()
	# Palm toward the holder, fingers on the far edge. The phone uses the left glove.
	if z.z<0.:
		x=-x
		z=-z
	var pose=Basis(x,y,z).orthonormalized()
	if tea:
		pose=eye.global_basis.inverse()*node.global_basis*Basis(Vector3.RIGHT,1.146)
	pose.x=-pose.x
	clutch.mesh=game.lib.meshes["TeaGrasp" if tea else "PhoneGrasp"]
	clutch.visible=amount>.001 and anchor.z<-.038
	parka.visible=clutch.visible
	if not clutch.visible:return
	clutch.transform=Transform3D(pose,end)
	var joint=end+pose*Vector3(0.,-.111,.046 if tea else .058)
	var arm=joint-root
	var forward=arm.normalized()
	var across=Vector3.RIGHT.slide(forward).normalized()
	if across.length_squared()<.93:across=Vector3.UP.slide(forward).normalized()
	var girth=.827 if tea else .882
	parka.transform=Transform3D(Basis(across*girth,arm,across.cross(forward)*girth),joint)
	arm_pivot=clutch.global_position
	if amount>=1.:clasp_error=maxf(clasp_error,arm_pivot.distance_to(node.to_global(local)))

func grips():
	var flat=game.sites.house.flat
	clutch.visible=false
	parka.visible=false
	if game.people.handoff>.737:
		var t=game.people.handoff
		var m=smoothstep(.739,1.352,t)
		var pin=eye.global_transform.affine_inverse()*game.people.token.global_transform
		clutch.mesh=game.lib.meshes["Pinch"]
		clutch.visible=true
		parka.visible=true
		clutch.transform=Transform3D(pin.basis,Vector3(.191,-.46,-.171).lerp(pin.origin,m))
		var wrist=clutch.transform*Vector3(.069,-.16,.025)
		var v=wrist-Vector3(.292,-.386,.067)
		var ortho=Vector3.RIGHT.slide(v.normalized()).normalized()
		parka.transform=Transform3D(Basis(ortho,v,ortho.cross(v.normalized())),wrist)
	elif flat.phone_lift>0.:
		hand.visible=false
		grasp(flat.phone,Vector3.ZERO,Vector3.RIGHT,smoothstep(.0,.218,flat.phone_lift),false)
	elif game.story.phone_curve>0.:
		hand.visible=false
		grasp(game.world.street.receiver,Vector3(0,0,.026),Vector3.UP,smoothstep(.0,.218,game.story.phone_curve),false)
	elif flat.tilt_time>0.:
		hand.visible=false
		var stage=3.58-flat.tilt_time
		var q=smoothstep(.0,.227,stage)*(1.-smoothstep(3.333,3.58,stage))
		grasp(flat.kettle,Vector3(0,.349,0),Vector3.RIGHT,q,true)

