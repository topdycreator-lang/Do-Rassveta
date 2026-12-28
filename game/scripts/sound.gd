extends Node
## The listener follows the camera. Dry samples can be reused with three different room responses.
var samples:Dictionary={}
var game
var ambience:Dictionary={}
var emitters:Array=[]
var channel="Street"
var speaking:Node
var step_no=-1
var voice_gain=1.
var volume=.85
var pool:=RandomNumberGenerator.new()
var next_test=0.
var timer=0.
var phonation={}
var voice_curve=[]
var spoke_at=0.
var bark_at=19.
var hum
var checker
func build(g):
	game=g
	pool.seed=55783
	phonation=JSON.parse_string(FileAccess.get_file_as_string("res://assets/voice_motion.json"))
	for k in ["Street","Stair","Flat","Speech","Behind"]:
		if AudioServer.get_bus_index(k)<0:
			AudioServer.add_bus()
			var index=AudioServer.bus_count-1
			AudioServer.set_bus_name(index,k)
			AudioServer.set_bus_send(index,"Master")
			if k in ["Stair","Flat"]:
				var fx=AudioEffectReverb.new()
				fx.room_size=.57 if k=="Stair" else .29
				fx.damping=.71
				fx.predelay_msec=27. if k=="Stair" else 11.
				fx.wet=.29 if k=="Stair" else .083
				fx.dry=.94
				AudioServer.add_bus_effect(index,fx)
			if k=="Behind":
				var fx=AudioEffectLowPassFilter.new()
				fx.cutoff_hz=917.
				fx.resonance=.23
				AudioServer.add_bus_effect(index,fx)
	if not AudioServer.get_bus_effect_count(0):
		var fx=AudioEffectLimiter.new()
		fx.ceiling_db=-.7
		AudioServer.add_bus_effect(0,fx)

func configure(vol:float,voice:float):
	volume=vol
	voice_gain=voice
	AudioServer.set_bus_volume_db(0,linear_to_db(maxf(.0001,vol)))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Speech"),linear_to_db(maxf(.0001,voice)))
	
func sample(k:String,looping=false):
	if not samples.has(k):
		var res=load("res://assets/sound/"+k+".wav")
		if not res:return null
		samples[k]=res
	var a=samples[k]
	if looping and a.loop_mode==AudioStreamWAV.LOOP_DISABLED:
		a.loop_mode=AudioStreamWAV.LOOP_FORWARD
		a.loop_begin=0
		a.loop_end=roundi(a.get_length()*a.mix_rate)-1
	return a

func play(k:String,db:float=-9.,pitch:=1.,bus:="",looping:=false):
	var n=AudioStreamPlayer.new()
	n.stream=sample(k,looping)
	n.volume_db=db
	n.pitch_scale=pitch
	n.bus=bus if bus!="" else channel
	add_child(n)
	n.add_to_group("session_audio")
	if not looping:n.finished.connect(n.queue_free)
	if DisplayServer.get_name()!="headless":n.play()
	elif not looping:n.queue_free()
	return n

func at(k:String,pos:Vector3,db=-9.,reach=18.,pitch=1.,looping=false,owner_node=null,voice=false):
	var a=AudioStreamPlayer3D.new()
	a.stream=sample(k,looping)
	a.position=pos
	a.volume_db=db
	a.max_distance=reach
	a.unit_size=3.25 if voice else 2.12
	a.pitch_scale=pitch
	a.bus="Speech" if voice else channel
	a.attenuation_model=AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	a.max_db=0. if voice else -3.
	a.panning_strength=.61 if voice else .85
	a.attenuation_filter_cutoff_hz=6400.
	a.attenuation_filter_db=-7.
	(owner_node if owner_node else self).add_child(a)
	a.add_to_group("session_audio")
	if not looping:a.finished.connect(a.queue_free)
	if DisplayServer.get_name()!="headless":a.play()
	elif not looping:a.queue_free()
	if looping:emitters.append({"node":a,"gain":db,"voice":voice})
	return a

func start(with_bus=true):
	for p in ambience.values():
		if is_instance_valid(p):p.queue_free()
	ambience.clear()
	for data in [["wind",-17.],["road",-26.],["roomtone",-60.]]:
		ambience[data[0]]=play(data[0],data[1],1.,"Street",true)
	if with_bus:
		var a=at("bus",Vector3(3.,1.,0),-3.,77.,1.,false,game.world.street.bus)
		a.unit_size=6.5
		a.panning_strength=.47
		a.max_db=-1.

func speak(k:String,where:Variant=null):
	stop_voice()
	spoke_at=game.elapsed
	voice_curve=phonation.get(k,[])
	speaking=play(k,-2.,1.,"Speech") if where==null else at(k,where,-2.,13.,1.,false,null,true)
	return speaking.stream.get_length()

func syllable():
	if voice_curve.is_empty():return .0
	var t=50.*maxf(0.,game.elapsed-spoke_at+.014)
	var i=int(t)
	if i>=voice_curve.size()-1:return .0
	return lerpf(voice_curve[i],voice_curve[i+1],t-i)/255.

func stop_voice():
	voice_curve=[]
	if is_instance_valid(speaking):
		speaking.stop()
		speaking.queue_free()
	speaking=null

func step(mat:String,fast:bool,duck:bool):
	var i=pool.randi_range(0,5)
	if i==step_no:i=(i+1)%6
	step_no=i
	play(mat+str(i),(-19. if duck else -9.7 if fast else -13.)+pool.randf_range(-1.4,1.),pool.randf_range(.911,1.085))

func update(dt:float,area:String,door_open:=false):
	timer+=dt
	channel="Stair" if area=="hall" else "Flat" if area in ["flat","shop","workshop","lift"] else "Street"
	if ambience.is_empty():return
	var base=0. if channel=="Street" else (-14. if door_open else -26.)
	ambience.wind.volume_db=lerpf(ambience.wind.volume_db,-18.+base,1.-exp(-3.5*dt))
	ambience.road.volume_db=lerpf(ambience.road.volume_db,-25.+base*.85,1.-exp(-2.1*dt))
	ambience.roomtone.volume_db=lerpf(ambience.roomtone.volume_db,-28. if channel!="Street" else -68.,1.-exp(-2.4*dt))
	if timer>bark_at:
		bark_at=timer+pool.randf_range(41.,79.)
		if channel=="Street":at("bark"+str(pool.randi()%3),Vector3(-6,1,-3),-2.,68.)
	if timer<next_test:return
	next_test=timer+.23
	var ear=game.camera.global_position
	for i in range(emitters.size()-1,-1,-1):
		var e=emitters[i]
		var a=e.node
		if not is_instance_valid(a):
			emitters.remove_at(i)
			continue
		if a.global_position.distance_to(ear)>a.max_distance:continue
		var q=PhysicsRayQueryParameters3D.create(ear,a.global_position,1)
		var blocked=not game.get_world_3d().direct_space_state.intersect_ray(q).is_empty()
		a.bus="Behind" if blocked else channel
		a.volume_db=e.gain-(13 if blocked else 0)

func cleanup():
	stop_voice()
	for a in ambience.values():
		if is_instance_valid(a):a.stop()
	for e in emitters:
		if is_instance_valid(e.node):e.node.stop()
	for a in get_children():
		if a is AudioStreamPlayer or a is AudioStreamPlayer3D:a.stop()
	emitters.clear()
	ambience.clear()

