extends RefCounted
## Each lead has two hard sockets. All the intermediate geometry bends on the GPU.
var node
var receiver
var pin
var street=false
var material
var previous=Vector3(10.,10.,10.)
var updates=0
var a
var b
func mount(w,anchor,phone,local:Vector3,other_end:Vector3,armored:bool):
	a=anchor
	b=phone
	receiver=phone
	pin=other_end
	street=armored
	node=w.place("MetalCord" if street else "TwistedCord",local,0.,anchor,13.)
	node.custom_aabb=AABB(Vector3(-3,-1.5,-2.),Vector3(6.,4.,5.))
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	material=ShaderMaterial.new()
	material.shader=preload("res://shaders/flex.gdshader")
	material.set_shader_parameter("turns",0. if street else 19.)
	material.set_shader_parameter("coil",.0 if street else .0104)
	material.set_shader_parameter("cable",.0089 if street else .00328)
	material.set_shader_parameter("armored",street)
	node.material_override=material
	update()

func update():
	var end=node.to_local(receiver.to_global(pin))
	if previous.distance_squared_to(end)<.000000001:return
	previous=end
	updates+=1
	var t=smoothstep(.23,1.56,end.length())
	var c1:Vector3
	var c2:Vector3
	if street:
		c1=Vector3(-.164+.073*t,-.287-.164*t,.218+.173*t)+end*.156*t
		c2=end+Vector3(-.081-.053*t,-.277-.228*t,.078-.153*t)
	else:
		c1=Vector3(-.225,.004,.119)+Vector3(end.x*.144*t,.003,.084*t)
		c2=end+Vector3(-.114,-.106-.254*t,-.059-.005*t)
	material.set_shader_parameter("plug",end)
	material.set_shader_parameter("c1",c1)
	material.set_shader_parameter("c2",c2)
	material.set_shader_parameter("stretch",t)

