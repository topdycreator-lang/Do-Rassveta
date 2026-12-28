extends RefCounted
## Camera track through the playable district for Godot Movie Writer. No screens or
## replacement sets. The JSON uses 24 frame timecode, eye and look-at coordinates.
var g
var camera
var shots=[]
var playhead=0
var cursor=-1
var last=-1
var takes=[]
var sample_dir=""
var contact=false
var requested_frame=-1
var sample_no=0
var hold=0
var finished=false
var speech=""
var sequence_start=0
var sequence_end=0
var reel_speed=24.

func v(a):return Vector3(a[0],a[1],a[2])
func build(main,track):
	g=main
	shots=JSON.parse_string(FileAccess.get_file_as_string(track))
	g.start(false)
	g.hud.hide()
	g.lens.hide()
	g.player.set_physics_process(false)
	g.player.auto_drive=true
	camera=g.camera
	camera.top_level=true
	camera.keep_aspect=Camera3D.KEEP_HEIGHT
	g.world.level=2
	g.env.glow_enabled=true
	g.sound.cleanup()
	sequence_end=int(shots[-1][0])
	if "--in" in g.args:playhead=int(g.args[g.args.find("--in")+1])
	if "--out" in g.args:sequence_end=int(g.args[g.args.find("--out")+1])
	if "--contact" in g.args:
		contact=true
		sample_dir=g.args[g.args.find("--contact")+1]
		var count=1 if not "--pairs" in g.args else 2
		for i in shots.size()-1:
			var start=int(shots[i][0])
			var end=int(shots[i+1][0])
			if end<=playhead or start>=sequence_end:continue
			for k in count:
				var u=.48 if count==1 else (.059 if k==0 else .943)
				takes.append([i,roundi(lerpf(start,end-1,u)),k])
		if "--timecode" in g.args:
			takes=[]
			for val in g.args[g.args.find("--timecode")+1].split(","):
				var n=int(val)
				takes.append([index(n),n,n])
		print("REEL CONTACTS ",takes)
	print("REEL START ",playhead," until ",sequence_end," size ",g.get_viewport().size)

func index(frame):
	var i=0
	while i<shots.size()-1 and int(shots[i+1][0])<=frame:i+=1
	return i

func point_camera(track,duration,offset):
	var u=clampf(float(offset)/float(maxi(1,duration-1)),0.,1.)
	var mix=lerpf(u,smoothstep(.0,1.,u),.383)
	camera.fov=track[2]
	var eye=v(track[3]).lerp(v(track[5]),mix)
	var target=v(track[4]).lerp(v(track[6]),mix)
	eye+=Vector3(.0025*sin(.046*playhead),.0014*cos(.092*playhead),0.)
	camera.position=eye
	camera.look_at(target,Vector3.UP)
	g.area=g.sites.zone(eye)
	var inside=g.area!="street"
	g.sun.light_energy=.047 if inside else .18
	g.env.tonemap_exposure=.92 if inside else 1.074

func begin_shot(id):
	var house=g.sites.house
	var flat=house.flat
	g.people.reset()
	g.people.chat=""
	g.world.street.bus.visible=id=="last24"
	g.world.street.lit_pass=0
	g.sites.counter_tick=0
	house.cut=0
	house.cull(camera.position)
	g.world.room_lod(true)
	g.sites.yard.illuminate(id in ["lift","post","kettle","tea","home"],true)
	flat.light(id in ["kettle","tea","home"],true)
	flat.steam=1. if id in ["kettle","tea","home"] else 0.
	flat.fill=id in ["tea","home"]
	flat.cup.visible=flat.fill
	flat.leaves.visible=flat.steam>0.
	flat.fruit.visible=flat.fill
	house.mail_key.visible=id=="post"
	if id=="mukha":g.people.greeting=3.15
	if id=="lift":house.pose_lift(0,false)
	if id=="booth":g.story.incoming_phone=true
	print("REEL SHOT ",id," frame ",playhead," at ",camera.position)

func move_scene(dt,offset):
	var current=shots[cursor]
	match current[1]:
		"last24":g.world.street.driver_clock=1.57+offset
		"dima":g.people.chat="friend"
		"booth":
			g.story.phone_curve=clampf((offset-1.727)*1.58,0.,1.)
			var f=smoothstep(.22,1.,g.story.phone_curve)
			var dest=camera.global_transform*Transform3D(Basis(Vector3.UP,-1.233)*Basis(Vector3.RIGHT,-.271),Vector3(-.206,-.078,-.193))
			g.world.street.receiver.transform=g.story.phone_rest.interpolate_with(dest,f)
			g.world.street.receiver.position+=Vector3(.0,.156,.118)*sin(PI*f)
			g.player.grips()
		"lev":g.people.chat="lev"
		"lights":
			if offset>.464 and not g.sites.yard.lit:g.sites.yard.illuminate(true,contact)
		"lift":
			g.sites.house.openness=clampf((offset-.473)*1.079,0.,1.)
			g.sites.house.set_sliders()
	if current[1]!="booth":
		g.player.parka.visible=false
		g.player.clutch.visible=false
	g.elapsed=playhead/24.
	var talk=""
	var origin=0.
	if g.elapsed>=6.08333 and g.elapsed<10.75:talk="friend0";origin=6.08333
	if g.elapsed>=19.416 and g.elapsed<24.75:talk="lev0";origin=19.416
	g.sound.voice_curve=g.sound.phonation.get(talk,[])
	g.sound.spoke_at=origin
	g.sites.tick(dt)
	g.people.tick(dt)
	g.world.street.tick(dt,true,g.area=="street")

func finish():
	if finished:return
	finished=true
	g.sound.cleanup()
	print("REEL OK next=",playhead," contacts=",sample_no)
	g.get_tree().quit()

func tick(_dt):
	if finished:return
	if contact:
		if sample_no>=takes.size():finish();return
		playhead=takes[sample_no][1]
		cursor=takes[sample_no][0]
	else:
		if playhead>=sequence_end:finish();return
		cursor=index(playhead)
	var s=shots[cursor]
	var offset=playhead-int(s[0])
	var n=int(shots[cursor+1][0])-int(s[0])
	point_camera(s,n,offset)
	if last!=cursor or (contact and hold==0):
		begin_shot(s[1])
		last=cursor
	move_scene(1./24.,float(offset)/24.)
	if contact:
		hold+=1
		if hold>=2:
			hold=0
			var out=sample_dir+"/%02d_%s_%d.png" % [cursor,s[1],takes[sample_no][2]]
			sample_no+=1
			await RenderingServer.frame_post_draw
			var img=g.get_viewport().get_texture().get_image()
			var fail=img.save_png(out)
			print("REEL SAVED ",out," ",img.get_size()," exit ",fail)
	else:
		playhead+=1
		if playhead>=sequence_end:g.call_deferred("finish_reel")

