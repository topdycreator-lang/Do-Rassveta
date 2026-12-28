extends RefCounted
## Story state is serialisable. A puzzle may be left at any time and can be tried again.
const TASKS=[
	"Окликнуть Димку на остановке",
	"Узнать номер депо и позвонить маме",
	"Найти чёрный чай с корабликом",
	"Расплатиться за чай у Лиды",
	"Найти Льва Петровича у ёлки",
	"Найти снимок у катка",
	"Открыть гараж № 16 за катком",
	"Забрать лампочки с верстака",
	"Вернуться к ёлке и заменить лампы",
	"Открыть подъезд дома № 8",
	"Забрать ключ из почтового ящика",
	"Попасть в квартиру № 17 на пятом этаже",
	"Найти выключатель в прихожей",
	"Поставить чайник на плите",
	"Заварить чай в чашке у окна",
	"Посмотреть во двор из кухни",
	"Позвонить маме из комнаты",
	"Оставить маме мандарины к чаю",
	"До утра"
]
const TIPS=[
	"Димка в тёмно-зелёной куртке ждёт у скамейки под навесом. Обернись к остановке.",
	"Справа на остановке висит расписание. Выпиши номера трёх автобусов подряд, от самого раннего рейса к самому позднему. Автомат у киоска.",
	"У прохода в магазин горит вывеска «Продукты». Обойди среднюю полку слева. Пачки на полке у дальней стены, около хлеба.",
	"Касса справа, если стоять спиной к выходу. Собери 6 рублей 40 копеек. Две крупные монеты и четыре по десять копеек.",
	"Выйди из магазина и обойди его справа. Держись утоптанной тропы. Ищи во дворе ёлку со звездой и мужчину с собакой.",
	"Каток с деревянным бортом стоит слева от ёлки, если смотреть на девятиэтажку. Фотография прикреплена к зелёному щиту у входа на лёд.",
	"Обойди каток слева от девятиэтажки и иди к гаражам «Луч». Сложи шайбы команд отдельно за все три периода. У каждого числа два разряда.",
	"Зайди в открытый гараж. У дальней стены слева от покрышек стоит верстак. Нужна коробка с тремя лампочками.",
	"Подойди к щитку с тремя патронами у самой ёлки. Схема у Льва Петровича. Соотнеси цвета и места.",
	"Нужна высокая девятиэтажка прямо за ёлкой. Под козырьком с сосульками справа от двери домофон. Сначала номер дома, потом квартира.",
	"Пройди через вторую дверь. Ящики на левой стене. Считай слева направо, начиная с единицы. Мама привязала к ключу красную нитку.",
	"Лифт за тамбуром. Вызови его и зайди внутрь. Пульт справа. На пятом этаже дверь напротив лифта, немного левее по коридору. Можно подняться пешком.",
	"Зайди внутрь и обернись. На обоях рядом с входной дверью светлый выключатель.",
	"Зайди на кухню. Светлый эмалированный чайник уже наполнен водой и стоит на плите слева от окна.",
	"Дождись, пока закипит вода. На столе с клетчатой скатертью стоит мамина чашка с голубой каёмкой.",
	"Подойди между плитой и столом к кухонному окну. Посмотри на заснеженный двор.",
	"В комнате с ковром и диваном на полке у входа стоит бордовый дисковый телефон.",
	"Вернись к кухонному столу. У чашки мама найдёт гостинец от Лиды.",
	"Можно ещё немного побродить по двору."
]
const LINKS=["friend","phone","tea","cash","lev","scores","gate","case","tree","code","mail","unit","switch","kettle","cup","window","landline","fruit","window"]
const COINS=[500,200,100,50,50,10,10,10,10,5]
const NAMES={"mum":"Мама","friend":"Димка","lev":"Лев Петрович","shop":"Лида","sasha":"Саша","vera":"Вера Николаевна"}
const MEMORIES={
	"press":["Пахнет типографской краской","Здесь мы брали по три пакетика наклеек. Продавщица знала, каких вратарей нам ещё не хватает."],
	"bread":["Горбушка","До дома целый батон ни разу не доносил. Сначала отщипывал с одного конца. Потом с другого, чтобы было ровно."],
	"sled":["Два синих полоза","Димкины были такие же. Мы их сцепляли верёвкой, и на повороте вся эта электричка уезжала в сугроб."],
	"rink":["Пустые ворота","В том финале я стоял здесь в папиных крагах. Шайбу, которую не поймал, нашли только в апреле."],
	"tools":["Тиски","Лев Петрович давал мне подержать фонарик. А когда я светил ему в глаза, говорил, что работаю в аварийной бригаде."],
	"album":["Дома","На обороте маминой рукой — «Саша, 9 лет. Научился тормозить». На снимке я сижу в сугробе."]
}
var game
var sites
var house
var flat
var audio
var dialogue={}
var stage=0
var notes={}
var page=""
var doc_title=""
var doc_body=""
var doc_meta=""
var keypad=""
var chosen=[]
var flash=""
var photo=[3,5,0,4,1,2]
var picked=-1
var focus_coin=-1
var flag=0.
var boil_time=0.
var boiling
var sequence=[]
var next=""
var speaker=""
var line=""
var left=0.
var source_id=""
var incoming_phone=false
var time_at_dial=0.
var score_timer=0.
var claims=0
var letters=[]
var finished_at=0.
var entered_at=0.
var phone_rest:Transform3D
var phone_curve=0.
var hints_taken=0
var errors=0
var show_dir=0.

func build(g):
	game=g
	sites=g.sites
	audio=g.sound
	house=sites.house
	flat=house.flat
	dialogue=JSON.parse_string(FileAccess.get_file_as_string("res://assets/dialogue.json"))
	phone_rest=game.world.street.receiver.transform

func restore(data:Dictionary):
	close_speech()
	clear_page()
	stage=clampi(int(data.get("stage",0)),0,TASKS.size()-1)
	notes=data.get("notes",{}).duplicate(true)
	photo=[3,5,0,4,1,2]
	if notes.get("photo",false):photo=[0,1,2,3,4,5]
	hints_taken=int(data.get("hints",0))
	errors=int(data.get("errors",0))
	finished_at=float(data.get("finished_at",0.))
	entered_at=game.elapsed
	boil_time=0.
	if is_instance_valid(boiling):boiling.stop();boiling.queue_free()
	if stage==14:notes["boiled"]=true
	flat.tilt_time=0.
	flat.stream.visible=false
	flat.kettle.rotation=Vector3(0,0,0)
	flat.kettle.position=flat.POT
	flat.set_tv(notes.get("tv",false),true)
	flat.light(notes.get("light",stage>=13),true)
	flat.fill=stage>=15
	flat.steam=1. if stage>=14 and stage<18 else 0.
	flat.leaves.visible=stage>=14
	flat.cup.position=flat.TEA
	flat.cup.visible=stage>=15
	flat.fruit.visible=stage>=18
	flat.phone_active=false
	phone_curve=0.
	incoming_phone=false
	game.world.street.receiver.transform=phone_rest
	sites.yard.illuminate(stage>=9,true)
	sites.yard.tester.reset()
	sites.yard.shots.reset()
	sites.pack.visible=stage<3
	house.mail_key.visible=false
	show_dir=0.
	refresh()

func data():
	return {"stage":stage,"notes":notes,"hints":hints_taken,"errors":errors,"finished_at":finished_at}

func count():
	var n=0
	for key in MEMORIES:
		if notes.has(key):n+=1
	return n

func bag():
	var list=[]
	if stage==1:list.append("Жетон")
	if stage>=3 and stage<15:list.append("Чёрный чай")
	if stage>=4 and stage<18:list.append("Мандарины")
	if stage>=5 and stage<9:list.append("Схема")
	if stage==7 and notes.has("cell") and not notes.has("attached"):list.append("Батарейка")
	if stage==8:list.append("Лампочки")
	if stage>=11:list.append("Ключ № 17")
	return "  ·  ".join(list) if not list.is_empty() else "Мелочь и обратный билет"

func refresh():
	sites.by_key.fruit.on=stage==17
	sites.by_key.cup.on=stage!=17
	sites.by_key.cup.title="Заварить чай" if stage<15 else "Посмотреть на чай"
	sites.yard.tester.refresh()
	sites.by_key.code.on=stage<=9
	sites.by_key.tea.title="Взять пачку чая" if stage==2 else "Рассмотреть чай"
	sites.by_key.cash.title="Оплатить чай" if stage==3 else "Поговорить с Лидой"
	sites.by_key.phone.title="Позвонить в депо" if stage==1 else "Снять трубку" if stage==0 else "Осмотреть таксофон"
	sites.by_key.landline.title="Позвонить маме" if stage==16 else "Осмотреть телефон"
	sites.by_key.fruit.title="Оставить маме мандарины"
	sites.by_key.mail.title="Забрать ключ" if stage==10 else "Проверить почтовые ящики"
	sites.by_key.window.title="Посмотреть во двор"
	sites.by_key.kettle.title="Поставить чайник" if stage<14 else "Проверить чайник"
	sites.by_key.gate.title="Закрыть ворота" if sites.is_open("gate") else "Открыть гараж" if stage>=7 else "Осмотреть замок"
	sites.by_key.entrance.title="Закрыть дверь" if sites.is_open("entrance") else "Войти в подъезд" if stage>=10 else "Набрать код подъезда"

func advance(new_stage:int):
	if stage>=new_stage:return
	stage=new_stage
	entered_at=game.elapsed
	show_dir=0.
	if stage==18:finished_at=game.elapsed
	refresh()
	game.new_goal()
	game.save_run()

func active_task():
	if stage==7:return sites.yard.tester.goal_text()
	return TASKS[stage]

func active_tip():
	if stage==7:return sites.yard.tester.assist()
	return TIPS[stage]

func objective_id():
	if stage==7:return sites.yard.tester.active_goal()
	var pt=game.player.position
	if stage==1 and not notes.has("schedule"):return "schedule"
	if stage==2 and sites.zone(pt)!="shop":return "shopdoor"
	if stage==4 and sites.zone(pt)=="shop":return "shopdoor"
	if stage==8 and not notes.has("brief"):return "lev"
	if stage==10 and pt.z>house.F.z-1.52:return "vestibule"
	if stage==11 and pt.y<11.5 and sites.zone(pt)=="hall":return "call"+str(clampi(roundi(pt.y/3.),0,8))
	if stage==11 and house.in_lift(pt):return "panel"
	return LINKS[stage]

func puzzle(name):
	page=name
	flash=""
	chosen.clear()
	keypad=""
	picked=-1
	game.set_mode("puzzle")

func document(label,body,meta="СИРЕНЕВАЯ   •   1998",kind="note"):
	doc_title=label
	doc_body=body
	doc_meta=meta
	page=kind
	game.set_mode("document")
	audio.play("paper",-12.,.942)

func clear_page():
	if page=="shoot":sites.yard.shots.finish()
	incoming_phone=false
	flat.phone_active=false
	page=""
	keypad=""
	chosen.clear()
	flash=""
	picked=-1
	if is_instance_valid(house.mail_key):house.mail_key.visible=false

func leave():
	clear_page()
	game.set_mode("play")
	game.player.stop_input()
	game.ignore_look=.079

func reject(why):
	flash=why
	errors+=1
	audio.play("button",-9.,.502)

func remember(key):
	notes[key]=true
	var card=MEMORIES[key]
	if key=="album" and int(notes.get("goals",0))==3:card=["Дома","Мама написала на обороте — «Саша, 9 лет. Научился тормозить». Допишу карандашом, что сегодня с трёх бросков сбил все три банки."]
	document(card[0],card[1],"ВСПОМНИЛОСЬ     /     "+str(count())+" ИЗ "+str(MEMORIES.size()),"memory")
	game.save_run()

func talk(id,lines,after:=""):
	sequence=[]
	for item in lines:
		if item is int:sequence.append([id,id+str(item),dialogue[id][item][2].strip_edges()])
		elif item is Array:sequence.append([item[0],"",item[1]])
		else:sequence.append(["sasha","",item])
	source_id=id
	next=after
	game.set_mode("dialog")
	next_line()

func close_speech():
	sequence=[]
	speaker=""
	line=""
	left=0.
	next=""
	game.people.chat=""
	audio.stop_voice()

func next_line():
	audio.stop_voice()
	if sequence.size()==0:
		var tag=next
		close_speech()
		leave()
		after_dialogue(tag)
		return
	var item=sequence.pop_front()
	if item[1]=="friend2" and next=="token":game.people.offer()
	speaker=item[0]
	line=item[2]
	game.people.chat=speaker if speaker!="sasha" else ""
	if item[1]!="":
		var point=null
		if speaker!="mum":
			var s=sites.by_key["cash" if speaker=="shop" else speaker]
			point=sites.target(s)+Vector3.UP*.147
		left=audio.speak(item[1],point)+.244
	else:
		left=clampf(1.02+line.length()*.045,1.88,5.254)
	time_at_dial=game.elapsed

func after_dialogue(tag):
	match tag:
		"token":
			if game.people.handoff<0. and not game.people.token_sound:audio.play("coin",-12.)
			advance(1)
		"shopping":advance(2)
		"coins":puzzle("coins")
		"paid":advance(4)
		"rink":advance(5)
		"brief":
			notes.brief=true
			game.save_run()
			game.hint("Щиток под ёлкой. Три патрона.")
		"code":
			advance(9)
		"window":
			advance(16)
		"mum":
			advance(17)
		"help":game.open_journal()
		"end":
			advance(18)
			game.set_mode("end")


func interact(id:String):
	var eye=game.camera.global_position
	var pos=game.player.position
	var area=sites.zone(eye)
	if id=="" or house.riding:return
	if id.begins_with("call"):
		game.player.interaction(.51)
		house.call_lift(int(id.trim_prefix("call")))
		return
	if id in ["shopdoor","vestibule"] or (id=="gate" and stage>=7) or (id=="entrance" and stage>=10) or (id=="unit" and stage>=12):
		if sites.swing(id,pos):game.player.interaction()
		return
	if MEMORIES.has(id):
		remember(id)
		return
	match id:
		"friend":
			if stage==0:
				talk(id,[0,"Димка! Шесть лет. А ты чего так поздно?",1,"Вот ведь. А я без ключей.",2,3,4],"token")
			else:talk("sasha",["Дим, спасибо ещё раз. Я уж побежал."])
		"schedule":
			notes.schedule=true
			document("Последние рейсы","", "ОСТАНОВКА   /   СИРЕНЕВАЯ","schedule")
			game.save_run()
		"poster":document("Ёлка во дворе","Завтра в четыре. Всё там же, за катком. В детстве приходили за час, чтобы первыми проехать с горки.","ДК «ОРБИТА»    /    30 ДЕКАБРЯ","poster")
		"phone":
			if stage==0:game.hint("Жетона нет. Вон Димка, может, у него есть.")
			elif stage==1:
				audio.play("coin",-8.)
				game.player.interaction()
				incoming_phone=true
				puzzle("phone")
			else:game.hint("Последний жетон ушёл на звонок маме.")
		"vera":
			notes.vera=true
			talk("vera",["Вера Николаевна? Добрый вечер.",["vera","Сашка? Здравствуй. Ишь, вытянулся."],["vera","Смотри, у катка скользко. Я там чуть весь пакет не рассыпала."]])
		"dog":
			game.people.greeting=2.16
			audio.at("bark0",game.people.dog.position+Vector3.UP*.44,-10.)
			game.hint("Муха, привет. Всё так же за варежками охотишься?")
		"cash":
			if stage==2:
				notes.lida=true
				talk("shop",[0,"Здравствуйте! Мне бы чай. Мама просила.",1])
			elif stage==3:
				talk("shop",["Вот такой, пожалуйста.",2] if notes.has("lida") else [0,"Здрасте. Мне вот этот, с парусником.",2],"coins")
			elif stage<2:
				talk("shop",[0,"Я быстро. Только маме сначала позвоню."])
			else:game.hint("Лида уже сводит кассу. Пора идти.")
		"tea":
			if stage==2:puzzle("tea")
			elif stage==3:game.hint("Чай уже у меня. Осталось отдать деньги.")
			elif stage<2:game.hint("Надо узнать, что купить домой.")
			else:game.hint("Пачку я уже взял.")
		"lev":
			if stage==4:talk(id,[0,"Здравствуй, Лев Петрович. А почему она не горит?",1,2,"А где ключ?",3],"rink")
			elif stage==8:talk(id,[4],"brief")
			elif stage==5 or stage==6:talk(id,[3])
			elif stage==7:game.hint("Коробка на верстаке, в шестнадцатом гараже.")
			elif stage>=9:talk(id,[6])
			else:game.hint("Вон и Лев Петрович с Мухой. Загляну, когда закончу дела.")
		"hockey":sites.yard.shots.enter()
		"shovel":
			document("Красная лопатка","На ручке крупно нацарапано «Мишка». Утром хозяин, наверное, первым делом побежит сюда.","ДЕТСКАЯ ПЛОЩАДКА")
		"scores":
			if stage<5:
				document("Кубок двора","Финал. «Луч» против «Орбиты». В кармашке под стеклом лежит старая фотография в нескольких кусках.","ХОККЕЙНАЯ КОРОБКА     /     1988")
			elif not notes.has("photo"):puzzle("photo")
			else:scorecard()
		"gate":
			if stage==6:puzzle("lock")
			elif stage==5:game.hint("Тот самый финал… Лев Петрович говорил про снимок у катка.")
			else:game.hint("На воротах номер шестнадцать. Закрыто.")
		"case","cell","tester":sites.yard.tester.use_part(id)
		"tree":
			if stage==8:
				if not notes.has("brief"):talk("lev",[4],"brief")
				else:puzzle("tree")
			elif stage>=9:
				document("Знакомый свет","Слева от звезды одна лампочка мигает совсем не в такт. Сколько помню эту ёлку, столько она там и мигает.","ГИРЛЯНДА   /   ДВОР")
			else:game.hint("Гирлянда погасла. Лев Петрович, кажется, собирается её чинить.")
		"notices":document("На доске объявлений","«Куплю лыжи детские с ботинками». Ниже карандашом — «Коля, не покупай, мы свои отдадим».

А вот это новое. «В доме № 8 установлен домофон».","СИРЕНЕВАЯ   /   ДОМ 8")
		"code","entrance":
			if stage==9:puzzle("code")
			elif stage<4:game.hint("Домофон поставили. Кто бы подсказал код?")
			elif stage<9:game.hint("Лев Петрович обещал подсказать код у ёлки.")
		"mail":
			if stage==10:
				puzzle("mail")
			elif stage>=11:letter()
			else:game.hint("Наш ящик в третьем ряду.")
		"paper":document("Соседская записка","Миша, санки у нас. Забери! И занеси домой лопатку из песочницы.

Баба Нюра, кв. 6","ОБЪЯВЛЕНИЕ    /    1 ПОДЪЕЗД")
		"panel":
			if house.in_lift(pos) and house.state=="ready":puzzle("elevator")
		"unit":
			if stage==11:
				audio.play("key",-8.)
				game.player.interaction()
				sites.swing("unit",pos,false,true)
				advance(12)
			else:game.hint("Заперто. Ключ в почтовом ящике на первом этаже.")
		"switch":
			if area!="flat":return
			game.player.interaction()
			flat.light(not flat.status)
			notes.light=flat.status
			if stage==12 and flat.status:advance(13)
		"kettle":
			if stage==13:
				game.player.interaction()
				flat.leaves.visible=true
				audio.play("switch",-8.)
				boiling=audio.at("boil",sites.target(sites.by_key.kettle),-6.,8.)
				boil_time=boiling.stream.get_length()
				advance(14)
			elif stage==14:
				game.hint("Уже закипел. Чашка на столе." if boil_time<=0. else "Ещё немного.")
			elif stage<13:game.hint("Сначала включу свет в прихожей.")
			else:game.hint("Чай уже готов.")
		"cup":
			if stage==14 and boil_time<=0.:
				game.player.interaction(.837)
				flat.pour()
				advance(15)
			elif stage==14:game.hint("Надо дождаться, пока вода закипит.")
			elif stage<14:game.hint("Мамина чашка. С голубой каёмкой.")
			else:game.hint("Греет ладони.")
		"window":
			if stage==15 and flat.tilt_time<=0.:
				game.player.aim_at(Vector3(-5.,3.7,-4.))
				talk("sasha",["Вон и наша ёлка. А за крышами — диспетчерская.","Пора позвонить."],"window")
			elif stage==15:game.hint("Сейчас, только чай налью.")
			elif stage>=18:game.set_mode("end")
			else:game.hint("На стекле ещё остался след от бумажной снежинки.")
		"landline":
			if stage==16:
				game.player.interaction()
				flat.phone_active=true
				audio.play("ring",-15.)
				talk("mum",["Мам, я дома. Чай пью.",5,"А ты видишь, мы ёлку зажгли?",6,"До утра, мам."],"mum")
			elif stage>=17:game.hint("У мамы ещё вся смена впереди.")
			else:game.hint("Обещал позвонить, как устроюсь.")
		"fruit":
			if stage==17:
				game.player.interaction()
				audio.play("paper",-15.)
				flat.fruit.visible=true
				talk("sasha",["Один ей. И второй тоже."],"end")
		"tv":
			game.player.interaction()
			flat.set_tv(not flat.tv_on)
			notes.tv=flat.tv_on
			if flat.tv_on:game.hint("Передачи уже закончились.")
		"coat":game.hint("В кармане звякнул старый проездной. Мама так и не выбросила это пальто.")

func scorecard():
	document("Кубок двора","", "СИРЕНЕВАЯ     /     ФИНАЛ 1988 ГОДА","scores")

func letter():
	document("Сашке","Сынок, ключ с красной ниткой — наш. Лифт уже починили. Квартира 17, пятый этаж.

В чайнике вода. Хлеб на полке. Не жди, я к утру.

Мама","ЗАПИСКА ИЗ ЯЩИКА № 17","letter")

func total():
	var sum=0
	for i in chosen:sum+=COINS[i]
	return sum

func amount(n):
	return "%d,%02d" % [int(n/100.),n%100]

func press_code(digit:String):
	var length={"phone":5,"lock":4,"code":3}.get(page,0)
	if length==0:return
	if keypad.length()>=length or flash!="":keypad=""
	flash=""
	keypad+=digit
	audio.play("key",-14.,.843+int(digit)*.047)
	if page=="code":house.unlock=.08

func answer():
	match page:
		"phone":
			if keypad!="24136":reject("Короткие гудки. Сначала самый ранний рейс.")
			else:
				audio.play("ring",-16.)
				notes.call=true
				talk("mum",[0,"Я на Сиреневой. А дома-то закрыто?",1,2,"С корабликом. Ещё что-нибудь?",3,4],"shopping")
		"coins":
			if total()!=640:reject("Нужно ровно 6 рублей 40 копеек.")
			else:
				audio.play("coin",-10.)
				talk("shop",[3,"Спасибо, тёть Лид. С наступающим!",4],"paid")
		"lock":
			if keypad!="0403":reject("Дужка держит. Две цифры на команду.")
			else:
				audio.play("lock",-5.)
				leave()
				game.player.interaction(.76,"gate")
				sites.swing("gate",game.player.position,false,true)
				advance(7)
		"tree":
			if chosen!=[1,2,0]:
				chosen.clear()
				reject("Порядок не тот. Сверюсь со схемой ещё раз.")
			else:
				audio.play("switch",-7.)
				sites.yard.illuminate(true)
				game.player.interaction()
				game.player.aim_at(sites.FIR+UP*3.325)
				talk("lev",[5,"Как раньше. А в подъезд-то мне как теперь?",6],"code")
		"code":
			if keypad!="817":reject("Красная лампочка. Дом, потом квартира.")
			else:
				leave()
				game.player.interaction(.76,"entrance")
				house.unlock=2.5
				audio.play("buzz",-12.)
				sites.swing("entrance",game.player.position,false,true)
				advance(10)

const UP=Vector3.UP
func choice(action:String):
	if page=="shoot":sites.yard.shots.key(action);return
	if page=="tester":sites.yard.tester.press(action);return
	if action.begins_with("num/"):press_code(action.trim_prefix("num/"));return
	if action=="delete":
		keypad=keypad.left(maxi(0,keypad.length()-1))
		flash=""
		audio.play("key",-15.,.7)
		return
	if action=="confirm":answer();return
	if action=="reset":
		chosen.clear()
		keypad=""
		flash=""
		return
	if not action.begins_with("pick/"):return
	var i=int(action.trim_prefix("pick/"))
	flash=""
	match page:
		"tea":
			if i==0:
				leave()
				audio.play("paper",-11.)
				game.player.interaction(.733,"tea")
				game.player.collect(sites.pack)
				advance(3)
			else:reject("Это зелёный. Мама просила чёрный." if i==1 else "На этой пачке листок. Нужен кораблик.")
		"coins":
			if chosen.has(i):chosen.erase(i)
			else:chosen.append(i)
			audio.play("coin",-16.,.935+i*.019)
		"photo":
			audio.play("paper",-16.,1.284)
			if picked==-1:picked=i
			elif picked==i:picked=-1
			else:
				var x=photo[picked]
				photo[picked]=photo[i]
				photo[i]=x
				picked=-1
				if photo==[0,1,2,3,4,5]:
					notes.photo=true
					advance(6)
					scorecard()
		"tree":
			if chosen.has(i):chosen.erase(i)
			else:chosen.append(i)
			audio.play("glass",-13.,1.+i*.04)
		"mail":
			if i==17:
				house.show_key()
				game.player.interaction()
				audio.play("key",-9.,.811)
				advance(11)
				letter()
			else:reject("Чужая почта. На каком номере красная нитка?")
		"elevator":
			if house.call_lift(i,true):leave()
			else:flash="Уже здесь или стою слишком близко к дверям."

func tick(dt):
	if game.mode=="dialog":
		left-=dt
		if left<=0.:next_line()
	if boil_time>0.:
		boil_time=maxf(0.,boil_time-dt)
		flat.steam=clampf(1.235-boil_time/6.,0.,1.)
		if boil_time<=0.:
			notes.boiled=true
			game.hint("Чайник закипел.")
			audio.at("click",sites.target(sites.by_key.kettle),-6.,7.)
	if stage>=18:flat.steam=move_toward(flat.steam,0.,dt*.02)
	if phone_curve>0. or incoming_phone:
		phone_curve=move_toward(phone_curve,float(incoming_phone),dt*1.72)
		var dest=game.camera.global_transform*Transform3D(Basis(Vector3.UP,-1.233)*Basis(Vector3.RIGHT,-.271),Vector3(-.206,-.078,-.193))
		var f=smoothstep(.22,1.,phone_curve)
		game.world.street.receiver.transform=phone_rest.interpolate_with(dest,f)
		game.world.street.receiver.position+=Vector3(.0,.156,.118)*sin(PI*f)
	show_dir=move_toward(show_dir,0.,dt)
