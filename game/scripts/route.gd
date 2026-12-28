extends RefCounted
## Input driver for the reproducible route test / Movie Writer.
## The player can only move using its locomotion and collision routine.
var g
var p
var ui
var st
var qa
var q=[]
var row=[]
var scene=""
var mode=""
var phase=0.
var duration=0.
var tick=0
var prev_position=Vector3.ZERO
var fails=0
var done=false
var unverified=0
var checks=0
var blocked=0.
var last_active=false
var timer=0.
var order=0
var total_metres=0.
var targets=[]
var expected_steps=0
var ctime=0.
var logging=false
var width=0.
var pressed=false
var previous_state=""
var time_max=0.
var last_valid=0.
var full=false
var poses={}
var yaw_limit=0.
var speed=1.
var lift
var current=""
var survey
var begin_yaw=0.
var begin_pitch=0.

func build(review,kind):
	qa=review
	g=qa.g
	p=g.player
	st=g.story
	ui=g.hud
	lift=st.house
	mode=qa.mode
	scene=kind
	full=mode=="replay" or "--full" in g.args
	logging="--trace" in g.args
	p.auto_drive=true
	prev_position=p.position
	print("BEGIN_",mode," ",scene," fixed physics ",Engine.physics_ticks_per_second)
	match scene:
		"hockey":
			setup_clip(Vector3(-14.582,.078,-2.841),1.46,-.17,6)
			on_ice()
		"bench":
			setup_clip(Vector3(-35.254,.088,-44.914),-.43,-.216,7)
			at_workbench()
			wait(1.34)
		"patrol":
			setup_clip(Vector3(-17.917,.036,17.274),0.,0.,9)
			survey=preload("res://scripts/survey.gd").new()
			survey.begin(g)
			q.append(["patrol",380.])
		"grips":
			setup_clip(Vector3(3.306,12.044,-29.378),-2.8,-.35,14)
			p.aim_at(g.sites.target(g.sites.by_key.cup),true)
			wait(.18)
			use("cup",.314)
			check(15)
			wait(3.992)
			q.append(["location",Vector3(-.406,12.042,-31.356),16,"landline"])
			use("landline",.556)
			wait(1.471)
			q.append(["skip_scene"])
			wait(.837)
			q.append(["location",Vector3(-24.63,.036,48.827),1,"phone"])
			use("phone",.517)
			wait(1.062)
			command("back",.05)
			wait(.752)
			q.append(["grips"])
		"stairs":stairs()
		"input":input_test()
		"route","long":journey()
		_:sequence(scene)
	expected_steps=q.size()
	print("STEPS ",q.size())

func go(x,z,run=true):
	q.append(["go",Vector2(x,z),run])
func see(id,span=.53):q.append(["see",id,span])
func watch(pos,t):q.append(["look",pos,t])
func use(id,span=.52):
	see(id,span)
	q.append(["use",id])
func wait(t):q.append(["wait",t])
func check(n):q.append(["stage",n])
func command(cmd,pace=.35):q.append(["key",cmd,pace])
func digit(s):
	for a in s:command("num/"+a,.31)
	command("confirm")
func pick(i,pace=.48):command("pick/"+str(i),pace)
func dialogue():q.append(["talk"])
func mark(label):q.append(["log",label])
func verify(cond:bool,reason:String):
	checks+=1
	if cond:return true
	fails+=1
	print("FAIL ",scene," #",order," ",reason," state=",g.mode," page=",st.page," stage=",st.stage," pos=",p.position," target=",g.target.get("id","")," step=",row)
	return false

func stop():
	done=true
	qa.done=true
	g.sound.cleanup()
	print("CHECK_RESULT ",scene," passed=",checks-fails," failed=",fails," steps=",order,"/",expected_steps," time=",snappedf(timer,.001)," metres=",snappedf(total_metres,.1)," footprints=",p.trace_count," stage=",st.stage," game=",g.mode)
	g.get_tree().quit(0 if not fails else 4)

func advance():
	if logging and not row.is_empty():print("OK ",order," ",row," pos=",p.position," ",snappedf(timer,.01))
	p.wish=Vector2.ZERO
	p.auto_run=false
	phase=0.
	blocked=0.
	pressed=false
	row=[]
	tick=0

func move_towards(goal,run,dt):
	var diff=goal-Vector2(p.position.x,p.position.z)
	var dist=diff.length()
	if dist<.085:
		advance()
		return
	var next_heading=atan2(-diff.x,-diff.y)
	var approach=minf(1.,dt*5.581)
	var desired=lerp_angle(p.aim,next_heading if dist>.37 else p.aim,approach)
	p.aim=rotate_toward(p.aim,desired,dt*2.925)
	p.pitch=lerpf(p.pitch,-.099,1.-exp(-dt*4.8))
	var aim=diff.normalized().rotated(p.aim)
	p.auto_run=run and (not full or dist>4.111)
	p.wish=aim*clampf(dist/(.617 if p.auto_run else .411),.23,1.)
	if phase>.5 and Vector2(p.velocity.x,p.velocity.z).length()<.13:blocked+=dt
	else:blocked=0.
	if blocked>1.04 or phase>56.:
		if p.get_slide_collision_count():
			var hit=p.get_slide_collision(0)
			print("BLOCK at ",hit.get_position()," norm ",hit.get_normal()," body ",hit.get_collider().name," index ",hit.get_collider_shape_index())
			var body=hit.get_collider()
			if body is CollisionObject3D:
				var ob=body.shape_owner_get_owner(body.shape_find_owner(hit.get_collider_shape_index()))
				if ob:print("COLLIDER ",ob.global_position," size ",ob.shape.size if ob.shape is BoxShape3D else "-")
		verify(false,"blocked "+str(dist))
		stop()

func look(target,span,dt):
	var delta=target-g.camera.global_position
	var yaw=atan2(-delta.x,-delta.z)
	var pitch=clampf(atan2(delta.y,Vector2(delta.x,delta.z).length()),-1.348,1.37)
	var a=smoothstep(0.,span*.649,phase)
	p.aim=lerp_angle(begin_yaw,yaw,a)
	p.pitch=lerpf(begin_pitch,pitch,a)
	p.wish=Vector2.ZERO
	if phase>=span:advance()

func step(dt):
	if done:return
	timer+=dt
	total_metres+=Vector2(p.position.x-prev_position.x,p.position.z-prev_position.z).length()
	prev_position=p.position
	if row.is_empty():
		if q.is_empty():stop();return
		order+=1
		row=q.pop_front()
		begin_yaw=p.aim
		begin_pitch=p.pitch
	tick+=1
	phase+=dt
	match row[0]:
		"location":
			setup_clip(row[1],0.,0.,row[2])
			p.aim_at(g.sites.target(g.sites.by_key[row[3]]),true)
			advance()
		"skip_scene":
			if g.mode=="dialog":
				if tick%2==0:g.interact()
			else:advance()
		"wrist_shot":
			var shots=g.sites.yard.shots
			if tick==1:
				if not verify(shots.state=="aim","stick not ready"):stop();return
				shots.adjust(row[1])
				shots.charge()
			if phase>row[2]:shots.shoot();advance()
		"tally":
			var shots=g.sites.yard.shots
			verify(shots.hits==row[1],"hockey score "+str(shots.hits))
			verify(shots.state=="result" and shots.count==3,"three tries")
			verify(shots.best()>=row[1],"stored result")
			print("RINK_HITS ",shots.traces," shots=",shots.count," best=",shots.best()," last=",shots.marker)
			for i in 3:
				verify(absf(shots.pos[i].x)<6.51 and absf(shots.pos[i].z)<8.425 and absf(shots.pos[i].y-.0755)<.004,"puck left ice")
			advance()
		"instrument":
			var test=g.sites.yard.tester
			match row[1]:
				"note":verify(st.page=="tester_note" and st.objective_id()=="cell","note and battery objective")
				"cell":verify(st.notes.has("cell") and test.cell.visible==false and st.objective_id()=="tester","dry cell collection")
				"powered":
					verify(g.mode=="puzzle" and st.page=="tester" and test.cell_plug.visible and test.attention>.98,"tester close-up")
					verify(test.cell_plug.position.distance_to(test.HOME)<.001,"dry cell retainer")
					verify(g.camera.global_position.distance_to(test.world_pt+Vector3(-.272,0.,1.179))<.002,"instrument camera alignment")
				"two":verify(abs(test.meter-2.)<.003 and test.pointer.rotation.z<-.85,"meter reading")
				"one":verify(abs(test.meter-1.)<.003 and abs(test.pointer.rotation.z)<.008,"meter reading")
				"retained":verify(st.notes.has("test0") and st.chosen.has(2) and st.chosen.size()==1,"reads and selection survive reload")
				"tray":
					verify(g.mode=="play" and st.objective_id()=="case" and st.notes.has("sorted") and test.result_time<0.,"sorting")
					for i in 3:
						verify(test.taken[i].visible,"missing sorted bulb")
						verify(test.lamps[i].visible!=test.lamps[i+3].visible,"one bulb per colour")
			advance()
		"grips":
			var lane=g.world.street.cable
			var home=lift.flat.home_cable
			print("GRIP_REPORT max distance ",p.clasp_error," cables ",lane.updates," ",home.updates)
			verify(lane.updates>=8 and home.updates>=8,"inactive cable")
			verify(lane.previous.distance_to(lane.node.to_local(lane.receiver.to_global(lane.pin)))<.0005,"phone cord")
			verify(home.previous.distance_to(home.node.to_local(home.receiver.to_global(home.pin)))<.0005,"landline cord")
			verify(p.clasp_error<.0001 and not p.clutch.visible and not p.parka.visible,"hand release")
			advance()
		"patrol":
			if tick%5==1:survey.check()
			if phase>=row[1]:
				survey.report(self)
				advance()
		"go":move_towards(row[1],row[2],dt)
		"find":
			var pt=g.sites.target(g.sites.by_key[row[1]])
			var go_here=Vector2(pt.x,pt.z)
			var from=Vector2(p.position.x,p.position.z)
			if go_here.distance_to(from)<2.477:
				advance()
			else:
				var center=Vector2(-5.,-4.)
				var my=from-center
				var dd=angle_difference(my.angle(),(go_here-center).angle())
				var dest=center+my.rotated(clampf(dd,-.651,.651)).normalized()*3.274
				move_towards(dest,false,dt)
		"see":look(g.sites.target(g.sites.by_key[row[1]]),row[2],dt)
		"look":look(row[1],row[2],dt)
		"wait":
			if phase>=row[1]:advance()
		"use":
			if not verify(g.mode=="play" and g.target.get("id","")==row[1],"interaction "+row[1]):
				print("LOOK ",g.camera.global_position," at ",g.sites.target(g.sites.by_key[row[1]]))
				stop();return
			g.interact()
			targets.append(row[1])
			advance()
		"key":
			if phase>=(row[2] if full else .039):
				g.command(row[1])
				advance()
		"talk":
			if g.mode!="dialog":advance()
			elif not full:
				if tick%2==0:g.interact()
		"stage":
			if not verify(st.stage==row[1],"expected stage "+str(row[1])):stop();return
			advance()
		"level":
			if not verify(absf(p.position.y-row[1]*3.)<.175,"stairs expected "+str(row[1])):stop();return
			advance()
		"arrive":
			if lift.state=="ready" and not lift.riding:
				if not verify(lift.lift_index==row[1] and lift.openness>.96,"wrong floor"):stop();return
				advance()
			elif phase>31.:
				verify(false,"arrival timeout")
				stop()
		"log":print("MILESTONE ",row[1]," pos ",p.position," stage ",st.stage," time ",snappedf(timer,.1));advance()
		"reload":
			var where=p.position
			var n=st.stage
			g.save_run()
			g.saved=g.read_save()
			g.start(true)
			if not verify(n==st.stage and p.position.distance_to(where)<.03,"load mismatch"):stop();return
			prev_position=p.position
			p.auto_drive=true
			advance()
		"bad":
			if not verify(g.mode=="puzzle" and st.flash!="","wrong answer was accepted"):stop();return
			advance()
		"event":events(row[1]);advance()
		_:
			verify(false,"unknown command")
			stop()

func render(dt):
	if done:return
	if g.mode=="end" and scene in ["route","long"]:
		verify(st.stage==18 and st.flat.fruit.visible and st.flat.cup.visible and g.sites.yard.lit,"ending")
		print("ROUTE ",targets," hints=",st.hints_taken," errors=",st.errors)
		stop()
	elif g.paused and scene=="input":step(dt)

func on_ice():
	go(-17.828,-2.338,false)
	go(-18.979,-1.741,false)
	use("hockey",.897)
	wait(1.71)
	for i in 3:
		q.append(["wrist_shot",[-.824,.824,.0][i],.354+.22*i])
		wait(2.79)
	q.append(["tally",3])
	wait(1.54)
	if not full:
		command("again")
		for i in 3:
			q.append(["wrist_shot",[1.181,1.67,.824][i],.236])
			wait(2.645)
		q.append(["tally",1])
	command("back")
	wait(1.18)

func at_workbench():
	use("tester",.843)
	q.append(["instrument","note"])
	wait(5.36 if full else .1)
	command("back")
	go(-35.221,-43.712,false)
	use("cell",1.31)
	wait(1.17)
	q.append(["instrument","cell"])
	if not full:q.append(["reload"])
	go(-34.801,-44.81,false)
	use("tester",1.11)
	wait(3.55 if full else .859)
	q.append(["instrument","powered"])
	if not full:
		command("confirm")
		q.append(["bad"])
	pick(0,.71)
	wait(1.8 if full else .69)
	q.append(["instrument","one"])
	if not full:
		pick(4)
		command("back")
		q.append(["reload"])
		use("tester",.479)
		wait(.82)
		q.append(["instrument","retained"])
		command("reset")
	pick(1,.861)
	wait(1.49 if full else .698)
	q.append(["instrument","two"])
	pick(2,.723)
	wait(1.724 if full else .714)
	q.append(["instrument","one"])
	if not full:
		pick(3);pick(4);pick(5);command("confirm")
		q.append(["bad"])
		command("reset")
	# The top blue and red, and the bottom yellow.
	pick(4,.848);pick(5,.782);pick(6,1.31)
	command("confirm",1.287)
	wait(1.628)
	q.append(["instrument","tray"])
	if not full:
		q.append(["reload"])
		q.append(["instrument","tray"])
	use("case",.802)
	check(8)

func journey():
	mark("Остановка")
	if full:
		watch(Vector3(-33,1.6,54.75),2.1)
		watch(Vector3(-48,1.31,54.8),3.2)
		watch(Vector3(-32,2.1,49.56),2.4)
	go(-27.28,51.243,false)
	go(-28.478,51.154,false)
	use("friend",.86)
	dialogue()
	check(1)
	use("schedule",.92)
	wait(3.1 if full else .1)
	command("back")
	go(-26.289,51.12,false)
	go(-24.627,48.967,false)
	use("phone",.78)
	if not full:digit("13624");q.append(["bad"])
	if full:wait(2.7)
	digit("24136")
	dialogue()
	check(2)
	if not full:q.append(["reload"])
	mark("Магазин")
	go(-21.,48.609)
	go(-15.7,47.662)
	go(-10.88,44.528)
	go(-5.43,41.791)
	go(-4.96,41.258,false)
	use("shopdoor",.748)
	wait(.76)
	go(-4.954,38.361,false)
	go(-4.111,36.623,false)
	go(-2.563,34.395,false)
	use("cash",.79)
	dialogue()
	go(-3.631,32.328,false)
	go(-9.98,32.555)
	use("tea",.861)
	if not full:pick(1);q.append(["bad"])
	if full:wait(2.4)
	pick(0)
	check(3)
	go(-3.69,32.419)
	go(-2.36,34.328,false)
	use("cash",.671)
	dialogue()
	if not full:pick(0);pick(1);command("confirm");q.append(["bad"]);command("reset")
	for n in [0,2,5,6,7,8]:pick(n)
	command("confirm")
	dialogue()
	check(4)
	if not full:q.append(["reload"])
	go(-3.264,37.471,false)
	go(-4.886,38.873,false)
	go(-4.962,41.591,false)
	mark("Двор")
	go(-15.858,41.49)
	go(-16.441,37.672)
	go(-16.326,29.721)
	go(-14.851,18.62)
	go(-9.17,11.525)
	go(-5.87,3.084)
	go(-2.209,-.782)
	q.append(["find","lev"])
	use("lev",.721)
	dialogue()
	check(5)
	mark("Каток")
	go(-2.486,.842)
	go(-7.611,.833)
	go(-10.04,-2.828)
	go(-10.371,-5.119)
	use("scores",.984)
	# [3,5,0,4,1,2] -> [0,1,2,3,4,5]
	for n in [0,2,1,4,2,5,3,5,4,5]:pick(n)
	check(6)
	wait(3.928 if full else .15)
	command("back")
	mark("Гаражи")
	go(-10.553,-11.871)
	go(-13.57,-14.545)
	go(-20.278,-17.64)
	go(-30.886,-20.498)
	go(-31.227,-32.31)
	go(-32.433,-38.773)
	go(-35.455,-39.516,false)
	use("gate",.683)
	if not full:digit("4321");q.append(["bad"])
	digit("0403")
	check(7)
	wait(.78)
	go(-35.711,-41.626,false)
	go(-35.254,-44.914,false)
	at_workbench()
	if not full:q.append(["reload"])
	go(-35.634,-42.531,false)
	go(-35.711,-39.512,false)
	go(-32.559,-37.922)
	go(-30.557,-24.84)
	go(-28.524,-19.739)
	go(-13.519,-15.161)
	go(-10.694,-12.598)
	go(-10.898,-3.186)
	go(-7.441,-.608)
	go(-4.988,-.899,false)
	q.append(["find","lev"])
	use("lev",.7)
	dialogue()
	go(-4.994,-.989,false)
	use("tree",.992)
	if not full:pick(0);pick(1);pick(2);command("confirm");q.append(["bad"])
	pick(1);pick(2);pick(0);command("confirm")
	dialogue()
	check(9)
	mark("Подъезд")
	go(-2.201,-.229)
	go(.12,-1.611)
	go(2.812,-8.1)
	go(4.064,-17.517)
	go(4.078,-24.027)
	go(4.224,-25.391,false)
	use("code",.849)
	if not full:digit("178");q.append(["bad"])
	digit("817")
	check(10)
	wait(.824)
	go(4.121,-27.761,false)
	use("vestibule",.636)
	wait(.731)
	go(4.103,-30.463,false)
	use("mail",.934)
	if not full:pick(16);q.append(["bad"])
	pick(17)
	wait(4.1 if full else .15)
	command("back")
	check(11)
	if not full:q.append(["reload"])
	mark("Лифт")
	go(4.15,-33.613,false)
	go(5.674,-35.151,false)
	use("call0",.725)
	q.append(["arrive",0])
	go(5.62,-37.591,false)
	use("panel",.85)
	pick(4)
	q.append(["arrive",4])
	q.append(["level",4])
	go(5.562,-34.562,false)
	go(3.351,-34.271,false)
	use("unit",.83)
	check(12)
	wait(.822)
	go(3.289,-32.018,false)
	mark("Квартира")
	use("switch",.888)
	check(13)
	go(3.121,-30.387,false)
	go(3.312,-29.407,false)
	use("kettle",.821)
	check(14)
	wait(11.5)
	use("cup",.937)
	check(15)
	wait(3.761)
	go(3.321,-28.238,false)
	use("window",.722)
	dialogue()
	check(16)
	if not full:q.append(["reload"])
	go(3.186,-31.617,false)
	go(.744,-31.43,false)
	go(-.424,-31.333,false)
	use("landline",.69)
	dialogue()
	check(17)
	go(1.227,-31.539,false)
	go(3.071,-31.472,false)
	go(3.256,-29.02,false)
	use("fruit",.687)
	dialogue()

func stairs():
	p.reset_view(Vector3(-1.111,.103,-33.594),0.,-.07)
	prev_position=p.position
	wait(.2)
	for n in 8:
		go(-1.125,-33.839,false)
		go(-1.11,-37.974)
		go(.463,-38.054,false)
		go(.486,-33.809)
		q.append(["level",n+1])
		mark("up "+str(n+2))
	for j in 8:
		go(.484,-33.764,false)
		go(.476,-38.076)
		go(-1.114,-38.042,false)
		go(-1.11,-33.785)
		q.append(["level",7-j])
		mark("down "+str(8-j))

func input_test():
	p.auto_drive=false
	g.ignore_look=0.
	wait(.25)
	q.append(["event","controls"])
	wait(.4)
	q.append(["event","finish_walk"])
	wait(.2)
	q.append(["event","menus"])
	wait(.1)
	q.append(["event","reload_settings"])
	wait(.24)
	q.append(["event","smoothing"])
	q.append(["event","lod"])
	q.append(["event","saves"])

func key_event(code):
	var event=InputEventKey.new()
	event.pressed=true
	event.physical_keycode=code
	ui.handle(event)

func pad_event(code):
	var event=InputEventJoypadButton.new()
	event.pressed=true
	event.button_index=code
	ui.handle(event)

func finger(i,down,at):
	var event=InputEventScreenTouch.new()
	event.pressed=down
	event.index=i
	event.position=at+ui.pt
	ui.handle(event)

func drag(i,a,b):
	var event=InputEventScreenDrag.new()
	event.index=i
	event.position=b+ui.pt
	event.relative=b-a
	ui.handle(event)

func events(action):
	match action:
		"controls":
			p.set_duck(false)
			key_event(KEY_C)
			verify(p.duck and p.capsule.shape.height<1.3,"keyboard crouch")
			pad_event(JOY_BUTTON_B)
			verify(not p.duck and p.capsule.shape.height>1.79,"gamepad crouch")
			var aim=p.aim
			var e=InputEventMouseMotion.new()
			e.relative=Vector2(118,-36)
			e.screen_relative=e.relative
			ui.handle(e)
			verify(absf(aim-p.aim)>.2 and p.pitch>.043,"mouse")
			g.mobile=true
			g.ignore_look=.0
			aim=p.aim
			finger(1,true,Vector2(223,663))
			finger(2,true,Vector2(1003,567))
			drag(1,Vector2(223,663),Vector2(223,539))
			drag(2,Vector2(1003,567),Vector2(1133,503))
			verify(p.joy.y<-.91 and ui.left==1 and ui.right==2,"two touches")
			verify(absf(aim-p.aim)>.36,"second touch looks")
			ui.hits=[[Rect2(1211,671,119,128),"run"]]
			finger(3,true,Vector2(1269,739))
			finger(3,false,Vector2(1269,739))
			verify(p.touch_run,"run toggle")
			poses["start"]=p.position
		"finish_walk":
			verify(poses.start.distance_to(p.position)>.7 and p.run,"walk with joystick")
			finger(1,false,Vector2.ZERO)
			finger(2,false,Vector2.ZERO)
			verify(p.joy.length()<.01 and ui.left<0 and ui.right<0,"release")
			g.mobile=false
		"menus":
			pad_event(JOY_BUTTON_X)
			verify(g.mode=="journal","open journal")
			key_event(KEY_ESCAPE)
			verify(g.mode=="play","close journal")
			key_event(KEY_ESCAPE)
			verify(g.mode=="pause" and g.paused,"pause")
			g.command("settings")
			g.command("set/fov/1")
			g.command("set/motion/-5")
			g.command("set/quality/1")
			g.command("set/speech/-5")
			g.command("set/master/-5")
			g.command("set/sensitivity/5")
			verify(g.options.fov==93 and is_equal_approx(p.intensity,.63) and is_equal_approx(p.sensitivity,1.05),"bodycam options")
			verify(g.world.level==2 and is_equal_approx(g.sound.volume,.8) and is_equal_approx(g.sound.voice_gain,.95),"sound and graphics")
			pad_event(JOY_BUTTON_B)
			verify(g.mode=="pause","settings saved")
			g.command("back")
			verify(g.mode=="play","resume")
		"reload_settings":
			var cfg=ConfigFile.new()
			var result=cfg.load(g.pref_path)
			verify(result==OK and int(cfg.get_value("game","speech",0))==95 and int(cfg.get_value("game","fov",0))==93,"config roundtrip")
			st.puzzle("phone")
			for key in [KEY_2,KEY_4,KEY_1,KEY_3,KEY_0,KEY_BACKSPACE,KEY_6]:key_event(key)
			verify(st.keypad=="24136","keyboard digits")
			key_event(KEY_ESCAPE)
			verify(g.mode=="play","escape from puzzle")
			p.auto_drive=true
		"smoothing":
			var samples=[]
			for hz in [20,60,120]:
				p.reset_view(Vector3(-24.131,.011,51.03),.0,.0)
				p.aim=1.1
				p.pitch=.42
				for i in range(hz/10):p.look(1./hz,true)
				samples.append(Vector2(p.shown,p.shown_pitch))
			verify(samples[0].distance_to(samples[1])<.0001 and samples[1].distance_to(samples[2])<.0001,"frame-rate independence")
			verify(p.shown<1.098 and p.shown>.56,"inertial response")
			p.intensity=0.
			p.aim=2.1
			p.look(1./120.,true)
			verify(absf(p.shown-2.1)<.001,"zero bodycam")
			p.intensity=1.
		"lod":
			var room=g.world.rooms[0]
			var pt=room.at+room.out*6.
			pt.y=.012
			p.reset_view(pt,0.,0.)
			p.aim_at(room.at,true)
			g.world.room_lod(true)
			verify(room.visible and room.room and room.room.visible and not room.shade.visible,"room visible up close")
			p.aim_at(room.at+room.out*17.,true)
			g.world.room_lod(true)
			verify(not room.visible and room.shade.visible,"room occlusion behind camera")
			p.reset_view(room.at+room.out*48.,.0,.0)
			p.aim_at(room.at,true)
			g.world.room_lod(true)
			verify(not room.visible,"room far LOD")
			print("LOD visible, behind and far tests finished")
		"saves":
			p.reset_view(g.SPAWN,1.98,-.012)
			st.stage=3
			st.notes["schedule"]=true
			verify(g.save_run(),"write save")
			var data=g.read_save()
			verify(int(data.stage)==3 and data.notes.has("schedule"),"read save")
			g.command("title")
			verify(g.mode=="title" and not g.started,"quit to title")
			g.command("continue")
			verify(g.mode=="play" and st.stage==3,"continue")
			g.command("title")
			g.command("go")
			verify(g.mode=="confirm","confirm new")
			g.command("yes")
			verify(g.mode=="play" and st.stage==0 and st.notes.is_empty(),"new game cleared")

func setup_clip(at:Vector3,yaw:float,pitch:float,progress:int):
	g.elapsed=132.
	g.session=12.
	g.goal_time=0.
	st.restore({"stage":progress,"notes":{"light":progress>=13,"brief":true,"photo":true}})
	p.reset_view(at,yaw,pitch)
	p.intensity=.682
	prev_position=p.position
	lift.cull(g.camera.global_position)
	g.world.street.driver_clock=134.
	for k in ["entrance","vestibule","gate","shopdoor","unit"]:
		var opened=(progress>=10 if k=="entrance" else progress>=11 if k=="vestibule" else progress>=7 if k=="gate" else progress>=3 if k=="shopdoor" else progress>=12)
		if opened:g.sites.swing(k,Vector3(3,0,-35) if k=="unit" else Vector3(-5,0,52),true,true)
	for child in g.world.street.bus.get_children():
		if child is AudioStreamPlayer3D:child.stop()
	g.world.street.bus.visible=false
	g.sound.start(false)
	g.area=g.sites.zone(g.camera.global_position)
	g.sound.update(10.,g.area)
	g.sun.light_energy=.18 if g.area=="street" else .048
	g.env.tonemap_exposure=1.04 if g.area=="street" else .917

func sequence(kind):
	match kind:
		"finger":
			setup_clip(Vector3(5.655,.036,-35.029),-.54,-.281,11)
			p.aim_at(g.sites.target(g.sites.by_key["call0"]),true)
			wait(.19)
			use("call0",.246)
			wait(1.)
		"lift":
			setup_clip(Vector3(4.086,.036,-31.468),-.098,-.013,11)
			wait(.457)
			go(4.248,-33.871,false)
			go(5.69,-35.024,false)
			use("call0",.936)
			q.append(["arrive",0])
			wait(.48)
			go(5.624,-37.633,false)
			use("panel",1.16)
			wait(1.48)
			pick(4)
			watch(Vector3(5.6,1.282,-36.244),1.53)
			q.append(["arrive",4])
			wait(.49)
			go(5.633,-34.318,false)
			go(3.479,-34.213,false)
			use("unit",1.071)
			wait(.88)
			go(3.312,-31.956,false)
			use("switch",1.36)
			watch(Vector3(3.229,13.361,-28.447),1.41)
			wait(.657)
		"friend":
			watch(Vector3(-29.28,1.71,49.53),1.654)
			go(-27.582,51.184,false)
			go(-28.338,51.199,false)
			use("friend",1.184)
			dialogue()
			use("schedule",1.721)
			wait(2.237)
			command("back")
		"walk":
			setup_clip(Vector3(-11.328,.006,-3.133),-1.743,.015,9)
			watch(Vector3(-5,3.11,-4),1.24)
			go(-9.897,.49,false)
			watch(Vector3(-4.9,2.626,-4),1.923)
			wait(1.33)
			go(-5.166,1.081,false)
			watch(Vector3(-4.98,4.38,-3.827),1.25)
			wait(.724)
		_:
			verify(false,"unknown scene")

