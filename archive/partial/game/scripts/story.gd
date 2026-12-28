extends RefCounted
## Линейная цепочка с необязательными заданиями. Состояние независимо от HUD.
## Имена этапов оставлены стабильными, чтобы продолжить после сохранения.
signal progressed(step: int)
signal side_changed
signal changed

enum Stage {
	STOP, TIMETABLE, PHONE, TEA, CASH, LEV, RINK, GARAGE, FIR,
	ENTRY, POST, HOME, LIGHT, BOIL, POUR, WINDOW, CALLBACK, FRUIT, FINISHED
}

const TASK = [
	"Найти Димку на остановке",
	"Рассмотреть расписание под стеклом",
	"Позвонить маме из таксофона",
	"Найти в магазине чёрный чай с парусником",
	"Рассчитаться за чай у Лиды",
	"Поговорить с Львом Петровичем во дворе",
	"Собрать снимок у катка и узнать счёт",
	"Открыть гараж № 16 и проверить лампочки",
	"Вернуть свет на дворовую ёлку",
	"Войти в девятиэтажку на Сиреневой, 8",
	"Заглянуть в свой почтовый ящик",
	"Подняться к квартире № 17 на пятый этаж",
	"Включить свет в квартире",
	"Поставить чайник",
	"Заварить чай",
	"Подойти к кухонному окну",
	"Ответить на домашний телефон",
	"Оставить два мандарина к утреннему чаю",
	"Ты дома"
]
const HELP = [
	"Оглянись. Димка дожидается тебя под крышей остановки.",
	"За стеклом рядом с маршрутом № 24 есть карандашная пометка.",
	"На полях записано 2–41–36. Телефон рядом с киоском.",
	"Иди по улице до вывески «Продукты». Нужная пачка у дальней стены слева.",
	"Шесть сорок. Пять рублей, рубль и четыре монетки по десять копеек.",
	"У детской площадки гуляет сосед с собакой.",
	"Собери фотографию, затем сложи отдельно шайбы хозяев и гостей по трём периодам.",
	"Подойдёт итог матча, по две цифры на команду. Батарейка лежит на полке за книгами.",
	"На бумажке у щитка сохранилась схема слева направо.",
	"На панели сначала номер дома, затем номер квартиры.",
	"Ключ оставили в семнадцатом ящике, за газетой.",
	"На площадке по четыре квартиры. Подойдёт и лестница, и лифт.",
	"Поищи выключатель на стене рядом с дверью.",
	"На плите стоит эмалированный чайник.",
	"Дождись свистка, возьми чайник и поднеси его к кружке.",
	"Сквозь стекло видна дворовая ёлка.",
	"Телефон у стены. Трубка лежит на рычагах.",
	"Подойди к тарелке и раздели мандарины с мамой.",
	"Можно немного побыть на кухне или закончить эту прогулку."
]
const PICTURE = [0,1,2,3,4,5]
const PROBES = [[1,2],[2,3],[4,6],[5,6]]
const GOOD = [2,3,4]
const FIR_ORDER = [0,1,2]
const CHANGE = [500,100,10]
const RESULTS = [[1,0],[1,2],[2,1]]
const MEMORIES = ["ticket","bell","shovel","photo","skates","newspaper"]
const SHOVEL_NONE=0
const SHOVEL_ASKED=1
const SHOVEL_FOUND=2
const SHOVEL_RETURNED=3
const SHOVEL_GIVEN=4
const SCHEMA=2

var stage=Stage.STOP
var notes={}
var stove_seconds=0.0
var carrying=false
var photo=[3,0,4,1,5,2]
var shovel=SHOVEL_NONE
var fruit=0
var best=0
var memories=[]
var hints=0
var seconds=0.0

func advance():
	if stage<Stage.FINISHED:
		stage+=1
		progressed.emit(stage)
		changed.emit()

func has(id):
	return notes.get(id,false)==true

func flag(id):
	if not has(id):
		notes[id]=true
		changed.emit()

func describe():
	if stage==Stage.GARAGE and has("garage"):
		if not has("battery"):
			return "Найти батарейку на полке в гараже"
		if not has("cell_in"):
			return "Вставить батарейку в прибор на верстаке"
		return "Отобрать три исправные лампочки"
	if stage==Stage.POUR:
		if stove_seconds<11.0:
			return "Дождаться, пока закипит чайник"
		if not carrying:
			return "Взять чайник с плиты"
		return "Налить кипяток в кружку"
	if stage==Stage.FRUIT and fruit==1:
		return "Положить рядом второй мандарин"
	return TASK[stage]

func tip():
	hints+=1
	return HELP[stage]

func memory(id):
	if id in MEMORIES and id not in memories:
		memories.append(id)
		changed.emit()

func tick(dt):
	if stage<Stage.FINISHED:
		seconds+=dt
	if stage==Stage.POUR and stove_seconds<11.0:
		stove_seconds=min(11.0,stove_seconds+dt)
		if stove_seconds>=11.0:
			flag("whistle")
			return true
	return false

func time_label():
	var ticks=23*60+47+int(seconds/60.0)
	return "%02d:%02d" % [int(ticks/60.0)%24,ticks%60]

func talk_lev():
	if shovel==SHOVEL_FOUND:
		shovel=SHOVEL_RETURNED
		side_changed.emit()
		changed.emit()
		return "Вот она! Ты её у шестой квартиры оставь, ладно? Только в звонок не жми, маленькая уже спит."
	if stage==Stage.LEV:
		advance()
		return "Сашка! Утром Мишка проснётся, первым делом к ёлке. А у нас три лампы перегорели. Выручишь? В шестнадцатом гараже всё есть. Код — счёт той игры на катке. Помнишь?"
	if stage>=Stage.RINK and shovel==SHOVEL_NONE:
		shovel=SHOVEL_ASKED
		side_changed.emit()
		changed.emit()
		return "Слышь, а лопатки красной не видал? Мишка до слёз ищет."
	if shovel==SHOVEL_ASKED:
		return "Да у песочницы он играл. Снегу натаскал, целую гору."
	if shovel==SHOVEL_GIVEN:
		return "Спасибочки. Вот теперь можно и домой, а, Рыжий?"
	if shovel==SHOVEL_RETURNED:
		return "Шестая квартира, второй этаж. Рисунок на двери увидишь."
	return "Здорово, Саш. Зайди в магазин, Лида уже кассу считает."

func side_task():
	match shovel:
		SHOVEL_ASKED: return "Разыскать красную лопатку у песочницы"
		SHOVEL_FOUND: return "Показать находку Льву Петровичу"
		SHOVEL_RETURNED: return "Тихо оставить лопатку у квартиры № 6"
		SHOVEL_GIVEN: return "Лопатка ждёт Мишку у двери"
	return ""

func take_shovel():
	if shovel>=SHOVEL_FOUND:
		return false
	shovel=SHOVEL_FOUND
	memory("shovel")
	side_changed.emit()
	changed.emit()
	return true

func leave_shovel(number):
	if number!=6 or shovel<SHOVEL_FOUND or shovel==SHOVEL_GIVEN:
		return false
	shovel=SHOVEL_GIVEN
	side_changed.emit()
	changed.emit()
	return true

func photo_swap(a,b):
	if stage!=Stage.RINK or a<0 or a>=6 or b<0 or b>=6:
		return false
	var tmp=photo[a]
	photo[a]=photo[b]
	photo[b]=tmp
	if photo==PICTURE:
		memory("photo")
		advance()
		return true
	changed.emit()
	return false

static func rink_code():
	var home=0
	var away=0
	for period in RESULTS:
		home+=period[0]
		away+=period[1]
	return "%02d%02d" % [home,away]

func pin(kind,value):
	if kind=="phone" and stage==Stage.PHONE and value=="24136" and has("token"):
		advance()
		return true
	if kind=="garage" and stage==Stage.GARAGE and value==rink_code():
		flag("garage")
		return true
	if kind=="panel" and stage==Stage.ENTRY and value=="817":
		flag("unlocked")
		advance()
		return true
	if kind=="mail" and stage==Stage.POST and value=="17":
		notes["key"]=true
		memory("newspaper")
		advance()
		return true
	return false

func check_tea(index):
	if stage!=Stage.TEA or index!=1:
		return false
	notes["tea"]=true
	advance()
	return true

func pay(coins):
	if stage!=Stage.CASH or coins.size()!=3:
		return false
	var total=0
	for i in 3:
		if coins[i]<0 or coins[i]>[1,2,8][i]:
			return false
		total+=int(coins[i])*CHANGE[i]
	if total!=640:
		return false
	advance()
	return true

static func continuity(a,b):
	if a==b or a<1 or a>6 or b<1 or b>6:
		return -1
	return int(a in GOOD)+int(b in GOOD)

func test_lamps(chosen):
	if not has("cell_in") or stage!=Stage.GARAGE or chosen.size()!=3:
		return false
	var clean=chosen.duplicate()
	clean.sort()
	if clean!=GOOD:
		return false
	advance()
	return true

func light_fir(chosen):
	if stage!=Stage.FIR or chosen!=FIR_ORDER:
		return false
	notes["lights"]=true
	advance()
	return true

func pour_now():
	if stage!=Stage.POUR or not carrying or stove_seconds<11.0:
		return false
	carrying=false
	advance()
	return true

func set_best(n):
	best=max(best,clampi(n,0,3))
	changed.emit()

func to_data():
	return {"schema":SCHEMA,"stage":stage,"notes":notes.duplicate(true),
		"stove":stove_seconds,"carrying":carrying,"photo":photo.duplicate(),
		"shovel":shovel,"fruit":fruit,"best":best,"memories":memories.duplicate(),
		"hints":hints,"seconds":seconds}

func restore(data):
	if typeof(data)!=TYPE_DICTIONARY or data.get("schema",0)!=SCHEMA:
		return false
	if typeof(data.get("notes"))!=TYPE_DICTIONARY or typeof(data.get("photo"))!=TYPE_ARRAY or typeof(data.get("memories"))!=TYPE_ARRAY:
		return false
	var new_stage=int(data.get("stage",-1))
	if new_stage<0 or new_stage>Stage.FINISHED or data.photo.size()!=6:
		return false
	var new_photo=[]
	for tile in data.photo:
		if not (typeof(tile) in [TYPE_INT,TYPE_FLOAT]) or int(tile)<0 or int(tile)>5 or int(tile) in new_photo:
			return false
		new_photo.append(int(tile))
	stage=new_stage
	notes=data.notes.duplicate(true)
	photo=new_photo
	stove_seconds=clampf(float(data.get("stove",0.0)),0,11)
	carrying=bool(data.get("carrying",false)) and stage==Stage.POUR and stove_seconds>=11.0
	shovel=clampi(int(data.get("shovel",0)),0,SHOVEL_GIVEN)
	fruit=clampi(int(data.get("fruit",0)),0,2)
	best=clampi(int(data.get("best",0)),0,3)
	hints=maxi(0,int(data.get("hints",0)))
	seconds=maxf(0.0,float(data.get("seconds",0)))
	memories=[]
	for id in data.memories:
		if id in MEMORIES and id not in memories:
			memories.append(id)
	return true
