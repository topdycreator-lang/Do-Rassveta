extends SceneTree
## godot --headless --path game --script res://qa/test_story.gd
const Story=preload("res://scripts/story.gd")
const S=Story.Stage
var checked=0
var problems=0
var st=Story.new()
func expect(b,label):
	checked+=1
	if not b:
		printerr("FAIL  ",label)
		problems+=1
func checkpoint():
	var old=st.to_data()
	var restored=Story.new()
	expect(restored.restore(JSON.parse_string(JSON.stringify(old))),"load current checkpoint")
	expect(restored.stage==st.stage and restored.photo==st.photo and restored.notes==st.notes and restored.carrying==st.carrying and restored.shovel==st.shovel,"state roundtrip")
	st=restored
func _initialize():
	expect(Story.TASK.size()==19 and Story.HELP.size()==19,"descriptions")
	expect(st.stage==S.STOP,"bus")
	expect(not st.pin("panel","817"),"no shortcut to apartment")
	expect(not st.leave_shovel(6),"cannot leave an absent item")
	st.flag("token")
	st.advance()
	st.advance()
	expect(not st.pin("phone","024136"),"wrong number")
	expect(st.pin("phone","24136"),"mother")
	checkpoint()
	expect(not st.check_tea(0),"wrong packet")
	expect(st.check_tea(1),"black tea")
	expect(not st.pay([1,0,14]),"coin limit")
	expect(not st.pay([1,1,3]),"insufficient")
	expect(not st.pay([1,1,5]),"overpay")
	expect(st.pay([1,1,4]),"exact price")
	expect(st.stage==S.LEV,"cash received")
	st.talk_lev()
	st.talk_lev()
	expect(st.shovel==Story.SHOVEL_ASKED and st.stage==S.RINK,"first visit with Lev")
	expect(st.take_shovel() and not st.take_shovel(),"shovel picked only once")
	st.talk_lev()
	expect(st.shovel==Story.SHOVEL_RETURNED,"follow-up at the playground")
	checkpoint()
	expect(not st.leave_shovel(5),"wrong doorway")
	expect(not st.photo_swap(8,3),"bounds")
	for i in 6:
		if st.photo[i]!=i:
			st.photo_swap(i,st.photo.find(i))
	expect(st.stage==S.GARAGE and st.photo==Story.PICTURE,"score photo")
	expect(Story.rink_code()=="0403","sum periods")
	expect(not st.pin("garage","403"),"leading zero")
	expect(st.pin("garage","0403"),"workshop")
	expect(not st.test_lamps([2,3,4]),"tester needs a cell")
	var solutions=0
	for mask in 64:
		var set_of_lamps=[]
		for i in 6:
			if mask & (1<<i):
				set_of_lamps.append(i+1)
		if set_of_lamps.size()!=3:
			continue
		var valid=true
		for pair in Story.PROBES:
			if int(pair[0] in set_of_lamps)+int(pair[1] in set_of_lamps)!=Story.continuity(pair[0],pair[1]):
				valid=false
		if valid:
			solutions+=1
	expect(solutions==1,"unique bulb puzzle")
	st.flag("battery")
	st.flag("cell_in")
	checkpoint()
	expect(not st.test_lamps([2,2,4]),"unique lamps")
	expect(not st.test_lamps([1,2,4]),"failed continuity")
	expect(st.test_lamps([4,3,2]),"good lamps, any selection order")
	expect(not st.light_fir([0,2,1]),"colour order")
	expect(st.light_fir([0,1,2]),"fir")
	expect(not st.pin("panel","178"),"panel typo")
	expect(st.pin("panel","817"),"entrance")
	expect(not st.pin("mail","06"),"wrong mailbox")
	expect(st.pin("mail","17") and st.has("key"),"key")
	checkpoint()
	expect(st.leave_shovel(6) and not st.leave_shovel(6),"at Misha's door")
	expect(st.stage==S.HOME,"side quest does not consume main story")
	st.advance()
	st.advance()
	st.advance()
	expect(st.stage==S.POUR,"kettle on stove")
	expect(not st.tick(10.9),"not boiling")
	expect(st.tick(.2) and not st.tick(1.0),"whistle once")
	expect(not st.pour_now(),"must pick up kettle")
	st.carrying=true
	checkpoint()
	expect(st.pour_now() and not st.carrying,"put kettle back")
	st.advance()
	st.advance()
	st.fruit=2
	st.advance()
	st.advance()
	expect(st.stage==S.FINISHED,"end")
	st.set_best(3)
	st.set_best(1)
	expect(st.best==3,"best three shots")
	checkpoint()
	var damaged=st.to_data()
	damaged.photo=[0,0,1,2,3,4]
	expect(not st.restore(damaged) and st.stage==S.FINISHED,"reject corrupt save")
	var free=Story.new()
	expect(free.take_shovel() and free.stage==S.STOP,"find shovel before meeting Lev")
	free.stage=S.LEV
	free.talk_lev()
	free.talk_lev()
	expect(free.shovel==Story.SHOVEL_RETURNED and free.stage==S.RINK,"both conversations possible")
	for fps in [20,24,30,60,120]:
		var kettle=Story.new()
		kettle.stage=S.POUR
		var whistles=0
		for i in 12*fps:
			if kettle.tick(1.0/fps):
				whistles+=1
		expect(whistles==1,"boil at %s fps"%fps)
	print("STORY CHECKS ",checked," FAILED ",problems)
	quit(1 if problems else 0)
