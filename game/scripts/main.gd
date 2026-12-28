extends Node3D
var lib=preload("res://scripts/stock.gd").new()
var world=preload("res://scripts/world.gd").new()
var camera:Camera3D
var sound=preload("res://scripts/sound.gd").new()
var people=preload("res://scripts/people.gd").new()
var sites=preload("res://scripts/sites.gd").new()
var weather:WorldEnvironment
var env:Environment
var sun:DirectionalLight3D
var args=OS.get_cmdline_user_args()
var shot=0
var skip=0
var frames=[]
var frame_path=""
var elapsed=0.
var player=preload("res://scripts/player.gd").new()
var story=preload("res://scripts/story.gd").new()
var hud=preload("res://scripts/hud.gd").new()
var lens:ColorRect
var mode="boot"
var previous="title"
var resume_mode="play"
var play_time=0.
var exposure=1.06
var hint_time=0.
var hint_text=""
var goal_time=0.
var save_time=0.
var save_feedback=0.
var session=0.
var target={}
var area="street"
var paused=false
var started=false
var reel
var preview=false
var control_ready=false
var options={"quality":1,"motion":68,"fov":92,"sensitivity":100,"master":85,"speech":100,"dynamic":1,"hud":1,"fps":0,"smoothing":1}
var save_path="user://sasha.json"
var pref_path="user://settings.cfg"
var saved={}
var mobile=false
var controller=false
var show_cursor=false
var ignore_look=0.
var fps_t=0.
var fps_n=0
var avg_fps=0.
var scale_limit=1.
var base_scale=1.
var unpause_after=0.
var current_focus=""
var indoor=false
var qa
var capture_mode=false
var jump_direct=false
var load_timer=0.
var last_qa=""
var just_booted=true
const LIVE=["play","puzzle","document","dialog"]
const FROZEN=["pause","settings","journal","intro","confirm","help","end"]
const SPAWN=Vector3(-23.95,.033,51.04)

func _ready():
	mobile=OS.has_feature("mobile") or "--touch" in args
	lib.ingest(["blocks","rooms","transit","street","trees","shop","people","motors","yard","garage","hall","flat","reach","tester","pond"])
	camera=Camera3D.new()
	camera.near=.045
	camera.far=160.
	camera.fov=59.2
	camera.current=true
	add_child(camera)
	build_sky()
	add_child(world)
	world.build(self)
	add_child(sites)
	sites.build(self)
	add_child(people)
	people.build(self)
	camera.position=Vector3(-31,1.67,51)
	camera.look_at(Vector3(-24,2.,65.))
	if "--still" in args:
		var i=args.find("--still")
		camera.position=Vector3(float(args[i+1]),float(args[i+2]),float(args[i+3]))
		camera.look_at(Vector3(float(args[i+4]),float(args[i+5]),float(args[i+6])))
		shot=4
	if "--sequence" in args:
		var path=args[args.find("--sequence")+1]
		frames=JSON.parse_string(FileAccess.get_file_as_string(path))
		next_frame()
	add_child(sound)
	sound.build(self)
	if "--clip" in args:
		sound.start()
		camera.position=Vector3(-23.95,1.646,51.04)
	preview="--clip" in args or "--still" in args or "--sequence" in args
	if preview:
		player.free()
		hud.free()
	else:
		boot_game()
	if "--reel" in args and "--quick" in args:
		reel=preload("res://scripts/cinema.gd").new()
		reel.build(self,args[args.find("--reel")+1])
	print("SCENE_OK meshes ",lib.meshes.size()," windows ",world.rooms.size())

func next_frame():
	var row=frames.pop_front()
	frame_path=row[0]
	camera.position=Vector3(row[1],row[2],row[3])
	camera.look_at(Vector3(row[4],row[5],row[6]))
	camera.fov=float(row[7]) if row.size()>7 else 59.2
	sites.counter_tick=0
	sites.house.cut=0
	world.street.lit_pass=0
	world.room_lod(true)
	shot=3

func build_sky():
	weather=WorldEnvironment.new()
	env=Environment.new()
	env.background_mode=Environment.BG_SKY
	var sky=Sky.new()
	var clouds=ProceduralSkyMaterial.new()
	clouds.sky_top_color=Color("172a41")
	clouds.sky_horizon_color=Color("647384")
	clouds.ground_horizon_color=clouds.sky_horizon_color
	clouds.ground_bottom_color=Color("263349")
	clouds.sun_angle_max=0.
	sky.sky_material=clouds
	env.sky=sky
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("93aed1")
	env.ambient_light_energy=.26
	env.ambient_light_sky_contribution=.24
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure=1.06
	env.tonemap_white=3.8
	env.glow_enabled=true
	env.glow_strength=.73
	env.glow_intensity=.38
	env.glow_bloom=.03
	env.glow_hdr_threshold=.97
	env.fog_enabled=true
	env.fog_light_color=Color("60738d")
	env.fog_light_energy=.75
	env.fog_density=.009
	env.fog_sky_affect=.38
	weather.environment=env
	add_child(weather)
	sun=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-54,-33,14)
	sun.light_energy=.18
	sun.light_color=Color("aac8fe")
	sun.light_specular=.46
	add_child(sun)

func preview_frame(dt):
	elapsed+=dt
	sites.tick(dt)
	people.tick(dt)
	world.street.tick(dt,true,sites.zone(camera.global_position)=="street")
	if "--clip" in args:
		var a=smoothstep(.86,4.74,elapsed)
		var b=smoothstep(4.64,8.16,elapsed)
		camera.position=Vector3(-23.95-.36*a-.197*b,1.646+.006*sin(elapsed*2.4),51.04-.172*a-.109*b)
		camera.rotation=Vector3(-.021+.042*a+.064*b,1.997-.265*a-1.083*b,.004*sin(elapsed*1.4))
	if shot>0:
		shot-=1
		if shot==0:
			await RenderingServer.frame_post_draw
			var img=get_viewport().get_texture().get_image()
			img.save_png(frame_path if frame_path!="" else args[args.find("--still")+7])
			print("SCREEN_OK ",img.get_size()," rooms:",world.last_visible," draws:",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," tris:",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
			if frames.is_empty():get_tree().call_deferred("quit")
			else:next_frame()

func boot_game():
	get_tree().auto_accept_quit=false
	get_tree().quit_on_go_back=false
	capture_mode="--replay" in args or "--ui" in args or "--verify" in args or "--quick" in args
	if capture_mode:
		save_path="user://test-"+(str(args[args.find("--verify")+1]).validate_filename() if "--verify" in args else "run")+".json"
		pref_path="user://test-options.cfg"
	add_child(player)
	player.build(self)
	story.build(self)
	var fx=CanvasLayer.new()
	add_child(fx)
	fx.layer=2
	lens=ColorRect.new()
	fx.add_child(lens)
	lens.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	lens.mouse_filter=Control.MOUSE_FILTER_IGNORE
	lens.material=ShaderMaterial.new()
	lens.material.shader=preload("res://shaders/lens.gdshader")
	var layer=CanvasLayer.new()
	layer.layer=5
	add_child(layer)
	layer.add_child(hud)
	hud.build(self)
	read_options()
	saved=read_save() if not capture_mode or "--load" in args else {}
	apply_options()
	control_ready=true
	open_title()
	if capture_mode:
		if "--ui" not in args:
			start("--load" in args)
		if "--quick" not in args:
			var runner=load("res://scripts/review.gd")
			if runner:
				qa=runner.new()
				add_child(qa)
				qa.begin(self)
	if "--start" in args:start(false)

func set_mode(m:String):
	mode=m
	if not control_ready:return
	hud.reset_focus()
	var was_frozen=paused
	paused=mode in FROZEN
	if was_frozen!=paused:
		get_tree().call_group("session_audio","set_stream_paused",paused)
		if is_instance_valid(sound.speaking):sound.speaking.stream_paused=paused
	var want_mouse=not mobile and not capture_mode and (mode=="play" or mode=="dialog")
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if want_mouse else Input.MOUSE_MODE_VISIBLE
	if m!="play":
		player.stop_input()
		hud.reset_touch()
	else:
		ignore_look=.088
	if m=="play":target={}
	hud.queue_redraw()

func open_title():
	started=false
	session=0.
	set_mode("title")
	player.reset_view(Vector3(-34.09,.031,52.163),-.817,.034)
	player.set_duck(false)
	player.head_h=1.655
	player.neck.position.y=1.655
	player.hand.visible=false
	area="street"
	sound.start(false)
	world.street.driver_clock=0.
	world.street.bus.visible=true
	sites.yard.illuminate(false,true)
	sites.house.pose_lift(0)
	goal_time=0.
	hint_time=0.

func start(resume:bool):
	var data=saved.duplicate(true) if resume and not saved.is_empty() else {}
	started=true
	player.set_duck(false)
	player.focus_locked=false
	player.movement_locked=false
	player.end_carry()
	player.action_time=0.
	player.hand.visible=false
	player.stride=0.
	player.gait=0.
	player.cadence=0.
	player.head_h=1.65
	player.neck.position.y=player.head_h
	for decal in player.steps:decal.visible=false
	elapsed=float(data.get("time",0.))
	save_time=0.
	hint_time=0.
	session=0.
	target={}
	people.reset()
	var opened=data.get("doors",{})
	for d in sites.doors.values():
		d.goal=clampf(float(opened.get(d.id,0.)),-1.59,1.59)
		d.t=1.
		sites.apply_swing(d)
	sites.house.pose_lift(int(data.get("lift",0)),data.get("lift_open",false))
	story.restore(data)
	var state=data.get("player",[SPAWN.x,SPAWN.y,SPAWN.z,1.997,-.021])
	var at=Vector3(state[0],state[1],state[2])
	player.reset_view(at,state[3],state[4])
	world.street.driver_clock=elapsed
	world.street.bus.visible=elapsed<11.27
	sites.house.cull(camera.global_position)
	player.town_air=sites.zone(camera.global_position)=="street"
	set_mode("play")
	sound.start(elapsed<1.38)
	if not data.is_empty():hint("Снова на Сиреневой")
	world.room_lod(true)
	new_goal()
	if data.is_empty():save_run()
	print("SESSION ",story.stage," at ",player.position," preset ",options.quality)

func read_save():
	if not FileAccess.file_exists(save_path):return {}
	var file=FileAccess.open(save_path,FileAccess.READ)
	if not file:return {}
	var data=JSON.parse_string(file.get_as_text())
	if not data is Dictionary or data.get("version",0)!=1:return {}
	if not data.has("player") or data.player.size()!=5:return {}
	return data

func save_run(explicit=false):
	if not started or not control_ready or sites.house.riding:return false
	var d=story.data()
	var pt=player.position
	d.version=1
	d.time=elapsed
	d.player=[pt.x,pt.y+.016,pt.z,player.aim,player.pitch]
	d.doors={}
	for door in sites.doors.values():d.doors[door.id]=door.goal
	d.lift=sites.house.lift_index
	d.lift_open=sites.house.state in ["ready","opening"]
	var file=FileAccess.open(save_path+".tmp",FileAccess.WRITE)
	if not file:
		hint("Не удалось сохранить. Проверьте свободное место.")
		return false
	file.store_string(JSON.stringify(d))
	file.flush()
	file.close()
	if DirAccess.rename_absolute(ProjectSettings.globalize_path(save_path+".tmp"),ProjectSettings.globalize_path(save_path))!=OK:
		hint("Не удалось обновить сохранение.")
		return false
	saved=d
	save_time=0.
	if explicit:
		hint("Игра сохранена")
		save_feedback=1.6
	return true

func read_options():
	var cfg=ConfigFile.new()
	if cfg.load(pref_path)!=OK or capture_mode:return
	for k in options:
		options[k]=int(cfg.get_value("game",k,options[k]))
	options.quality=clampi(options.quality,0,2)
	options.fov=clampi(options.fov,85,100)
	options.sensitivity=clampi(options.sensitivity,25,200)
	for k in ["motion","master","speech"]:options[k]=clampi(options[k],0,100)

func apply_options():
	world.level=options.quality
	if capture_mode and "--preset" in args:world.level=clampi(int(args[args.find("--preset")+1]),0,2);options.quality=world.level
	player.sensitivity=options.sensitivity/100.
	player.fov=options.fov
	player.intensity=options.motion/100.
	env.glow_enabled=world.level>0
	sound.configure(options.master/100.,options.speech/100.)
	lens.visible=options.smoothing>0 and options.motion>0 and world.level>0
	lens.material.set_shader_parameter("strength",player.intensity)
	var window_height=maxf(1.,get_window().size.y)
	var max_h=[790.,1030.,1432.][world.level] if mobile else [900.,1260.,2160.][world.level]
	base_scale=minf(1.,max_h/window_height)
	scale_limit=base_scale
	get_viewport().scaling_3d_scale=scale_limit
	if world.level==0:get_viewport().positional_shadow_atlas_size=1024
	else:get_viewport().positional_shadow_atlas_size=2048

func store_options():
	var cfg=ConfigFile.new()
	for k in options:cfg.set_value("game",k,options[k])
	cfg.save(pref_path)

func hint(text:String,seconds:=3.7):
	hint_text=text
	hint_time=seconds

func new_goal():
	goal_time=7.1
	hint_time=0.

func pause_game():
	if mode not in LIVE:return
	resume_mode=mode
	set_mode("pause")
	save_run()

func open_journal():
	if mode=="play":
		hud.journal_tab=0
		set_mode("journal")
	elif mode=="journal":set_mode("play")

func back():
	match mode:
		"title":return
		"play","dialog":pause_game()
		"pause":set_mode(resume_mode)
		"settings":
			store_options()
			set_mode(previous)
		"help","confirm":set_mode(previous)
		"journal","end":set_mode("play")
		"document","puzzle":story.leave()

func interact():
	if mode=="dialog":
		if elapsed-story.time_at_dial>.14 or capture_mode:story.next_line()
		return
	if mode=="document":
		story.leave()
		return
	if mode!="play" or sites.house.riding or sites.house.flat.tilt_time>0.:return
	if not target.is_empty():story.interact(target.id)
	else:hint("Подойди чуть ближе и посмотри на предмет.",1.94)

func command(action:String):
	if action=="":return
	if action not in ["interact","run","duck","skip"] and mode not in ["puzzle","dialog"]:sound.play("click",-21.,1.35)
	match action:
		"go":
			if saved.is_empty():start(false)
			else:
				previous=mode
				set_mode("confirm")
		"yes":start(false)
		"continue":start(true)
		"save":
			if not save_run(true):hint("Сначала дождись остановки лифта.")
		"quit":
			save_run()
			get_tree().quit()
		"title":
			save_run()
			story.close_speech()
			story.clear_page()
			open_title()
		"settings","help":
			previous=mode
			set_mode(action)
		"back":back()
		"pause":pause_game()
		"journal":open_journal()
		"hint":
			story.show_dir=36.
			story.hints_taken+=1
			set_mode("play")
			hint(story.active_tip(),9.)
			new_goal()
			hint_time=9.
		"skip","interact":interact()
		"run":player.touch_run=not player.touch_run
		"duck":player.set_duck(not player.duck)
		"tab0","tab1","tab2":
			hud.journal_tab=int(action.right(1))
			hud.reset_focus()
		_:
			if action.begins_with("set/"):
				var cmd=action.split("/")
				var key=cmd[1]
				var step=int(cmd[2])
				if step==0:options[key]=1-options[key]
				else:
					var bounds={"quality":[0,2],"fov":[85,100],"motion":[0,100],"sensitivity":[25,200],"master":[0,100],"speech":[0,100]}[key]
					options[key]=clampi(options[key]+step,bounds[0],bounds[1])
				apply_options()
			elif mode=="puzzle":story.choice(action)
	hud.queue_redraw()

func _input(event):
	if not control_ready or preview:return
	hud.handle(event)

func _notification(what):
	if not control_ready or preview:return
	if what==NOTIFICATION_APPLICATION_PAUSED or what==NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		if not capture_mode and started:
			pause_game()
			save_run()
	if what==NOTIFICATION_WM_GO_BACK_REQUEST:back()
	if what==NOTIFICATION_WM_CLOSE_REQUEST:
		save_run()
		get_tree().quit()


func finish_reel():reel.finish()

func _physics_process(dt):
	if reel:return
	if not control_ready or not started or paused:return
	if qa:qa.physics(dt)
	sites.house.physics(dt)
	player.locomotion(dt,mode=="play")
	if mode=="play":
		target=sites.closest(camera)
		if not target.is_empty() and target.id=="switch" and sites.zone(camera.global_position)!="flat":target={}

func _process(dt):
	if reel:
		reel.tick(dt)
		return
	if preview:
		preview_frame(dt)
		return
	if not control_ready:return
	dt=minf(dt,.11)
	play_time+=dt
	session+=dt
	ignore_look=maxf(0.,ignore_look-dt)
	save_feedback=maxf(0.,save_feedback-dt)
	if qa:qa.frame(dt)
	if paused:
		hud.tick(dt)
		return
	if started:
		save_time+=dt
		elapsed+=dt
		hint_time=maxf(0.,hint_time-dt)
		goal_time=maxf(0.,goal_time-dt)
		if save_time>24. and mode=="play":save_run()
		story.tick(dt)
		player.look(dt,mode=="play")
		sites.yard.tester.tick(dt)
		sites.yard.shots.tick(dt)
	else:
		player.aim=-.875+.086*sin(play_time*.071)
		player.pitch=.037+.013*sin(play_time*.129)
		player.look(dt,false)
		camera.fov=81.
	area=sites.zone(camera.global_position)
	player.town_air=area=="street"
	world.street.tick(dt,started,player.town_air)
	sites.tick(dt)
	people.tick(dt)
	if started:player.grips()
	var door=sites.is_open("shopdoor") if area=="shop" else sites.is_open("gate") if area=="workshop" else (sites.is_open("entrance") and sites.is_open("vestibule") and player.position.y<2.) if area=="hall" else false
	sound.update(dt,area,door)
	var goal_exposure={"street":1.06,"shop":.99,"workshop":.913,"hall":.908,"flat":.928 if sites.house.flat.status else 1.21,"lift":.884}.get(area,1.)
	env.tonemap_exposure=lerpf(env.tonemap_exposure,goal_exposure,1.-exp(-2.31*dt))
	sun.light_energy=lerpf(sun.light_energy,.18 if player.town_air else .048,1.-exp(-5.*dt))
	adapt(dt)
	hud.tick(dt)

func adapt(dt):
	fps_t+=dt
	fps_n+=1
	if fps_t>=1.262:
		avg_fps=float(Engine.get_frames_per_second())
		fps_t=0.
		fps_n=0
		if options.dynamic==1 and session>3.1 and not capture_mode:
			var goal=[58.,54.,31.][world.level]
			if avg_fps<goal*.832:scale_limit=maxf(base_scale*.655,scale_limit-base_scale*.074)
			if avg_fps>goal*1.076:scale_limit=minf(base_scale,scale_limit+base_scale*.034)
			if not is_equal_approx(scale_limit,get_viewport().scaling_3d_scale):get_viewport().scaling_3d_scale=scale_limit

func _exit_tree():
	if not control_ready:return
	sound.cleanup()
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

