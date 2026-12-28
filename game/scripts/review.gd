extends Node
## Deterministic gameplay recordings and checks. Never touches a player's save.
var g
var p
var st
var ui
var run_frame=0
var slow=0.
var queue=[]
var row=[]
var tick=0
var to_skip=0
var mode=""
var out=""
var label=""
var results=[]
var failed=0
var done=false
var runner
func begin(root):
	g=root
	p=g.player
	st=g.story
	ui=g.hud
	var args=g.args
	if "--verify" in args or "--replay" in args:
		mode="verify" if "--verify" in args else "replay"
		runner=load("res://scripts/route.gd").new()
		runner.build(self,args[args.find("--"+mode)+1])
	if "--ui" in args:
		mode="ui"
		var path=args[args.find("--ui")+1]
		queue=JSON.parse_string(FileAccess.get_file_as_string(path))
		p.auto_drive=true

func physics(dt):
	if done:return
	if runner:runner.step(dt)

func frame(dt):
	if done:return
	run_frame+=1
	if mode=="ui":ui_capture()
	if runner:runner.render(dt)

func ui_capture():
	if tick<=0:
		if queue.is_empty():
			g.sound.cleanup()
			done=true
			get_tree().quit()
			return
		row=queue.pop_front()
		out=row[0]
		for cmd in row.slice(1):
			if cmd is Array:
				p.reset_view(Vector3(cmd[0],cmd[1],cmd[2]),cmd[3],cmd[4])
				g.sites.house.cull(g.camera.global_position)
				g.session=9.
				continue
			if cmd=="start":g.start(false)
			elif cmd=="shot":
				g.sites.yard.shots.enter()
			elif cmd=="bench":
				st.restore({"stage":7,"notes":{"cell":true}})
				g.sites.swing("gate",Vector3(-35,0,-38),true,true)
				st.interact("tester")
			elif cmd=="settle":
				for _i in 33:
					st.tick(1./30.)
					p.look(1./30.,false)
					g.sites.yard.tester.tick(1./30.)
					g.sites.yard.shots.tick(1./30.)
					g.sites.tick(1./30.)
			elif cmd=="time":g.session=12.;g.elapsed=16.;g.world.street.driver_clock=17.
			elif cmd.begins_with("page/"):st.puzzle(cmd.trim_prefix("page/"))
			elif cmd.begins_with("talk/"):st.talk(cmd.trim_prefix("talk/"),[0])
			elif cmd.begins_with("step/"):st.advance(int(cmd.trim_prefix("step/")))
			elif cmd.begins_with("use/"):st.interact(cmd.trim_prefix("use/"))
			elif cmd=="touch":g.mobile=true
			elif cmd=="pc":g.mobile=false
			elif cmd=="score":st.scorecard()
			elif cmd=="letter":st.letter()
			elif cmd=="end":g.set_mode("end")
			elif cmd=="play":g.set_mode("play")
			else:g.command(cmd)
		tick=4
	tick-=1
	if tick==0:
		await RenderingServer.frame_post_draw
		g.get_viewport().get_texture().get_image().save_png(out)
		print("UI_OK ",out," ",g.mode," ",ui.hits.size()," hits ",p.position)

