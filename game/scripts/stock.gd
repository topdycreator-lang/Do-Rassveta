extends RefCounted
## Shared Blender mesh and material library. Only one copy of each bitmap or GLB surface.
var meshes := {}
var materials := {}
var textures := {}
var solid := {}
const ROOT = "res://assets/materials/"
const PAPER = preload("res://shaders/lamplit.gdshader")
var stats = {}
func ingest(files:Array):
	for file in files:
		var node = load("res://assets/models/" + file + ".glb").instantiate()
		for child in node.get_children():
			if child is MeshInstance3D:
				var mesh:Mesh=child.mesh
				meshes[str(child.name)] = mesh
				var lightmap="res://assets/bakes/"+str(child.name)+".webp"
				var has_bake=ResourceLoader.exists(lightmap) and (mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_TEX_UV2)!=0
				for i in mesh.get_surface_count():
					var key=mesh.surface_get_material(i).resource_name
					var source_mat=material(key)
					if has_bake and source_mat is StandardMaterial3D and source_mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:
						var textured=source_mat.duplicate()
						textured.ao_enabled=true
						textured.ao_on_uv2=true
						textured.ao_texture=load(lightmap)
						textured.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
						textured.ao_light_affect=.938
						# Constant UV2 on vertex-shaded details needs a non-anisotropic sampler on some drivers.
						textured.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
						mesh.surface_set_material(i,textured)
					else:mesh.surface_set_material(i,source_mat)
		node.free()

func tex(key:String)->Texture2D:
	if not textures.has(key):
		textures[key]=load(ROOT+key+(".png" if key=="portraits" else ".webp"))
	return textures[key]

func material(k:String)->Material:
	if materials.has(k):
		return materials[k]
	var m:Material
	if k in ["wire","bark"]:
		m=ShaderMaterial.new()
		m.shader=preload("res://shaders/tree.gdshader")
		m.set_shader_parameter("wire",k=="wire")
		m.set_shader_parameter("bark",tex("bark_color"))
	elif k=="weather":
		m=ShaderMaterial.new()
		m.shader=preload("res://shaders/weather.gdshader")
		m.set_shader_parameter("base",tex("weather_color"))
		m.set_shader_parameter("detail",tex("weather_normal"))
		m.set_shader_parameter("channels",tex("weather_orm"))
		m.set_shader_parameter("runoff",tex("joints"))
		m.set_shader_parameter("chips",tex("aged_color"))
	elif k in ["frost","storeglass"]:
		m=ShaderMaterial.new()
		m.shader=preload("res://shaders/window.gdshader")
		m.set_shader_parameter("frost",tex("glass_color"))
		m.set_shader_parameter("display_case",k=="storeglass")
	elif k in ["bulb","festoon","glow","lamp","windows","lit_window","lit_signs","redlamp","tv","room","lit_labels"]:
		m=ShaderMaterial.new()
		m.shader=PAPER
		m.set_shader_parameter("kind",{"windows":1,"lit_window":3,"lit_signs":2,"lit_labels":2,"room":4,"tv":5}.get(k,0))
		m.set_shader_parameter("brightness",{"festoon":.065,"windows":1.18,"lit_window":0.87,"lit_signs":1.26,"lamp":3.7,"redlamp":3.0,"glow":1.34,"room":1.57,"tv":1.76}.get(k,1.0))
		if k in ["windows","lit_window"]:m.set_shader_parameter("painted",tex("windows"))
		if k=="tv":m.set_shader_parameter("painted",tex("testcard"))
		if k=="lit_signs":m.set_shader_parameter("painted",tex("signs"))
		if k=="lit_labels":m.set_shader_parameter("painted",tex("labels"))
		if k=="room":
			m.set_shader_parameter("painted",tex("wood_color"))
			m.set_shader_parameter("carpet",tex("rug_color"))
	else:
		m=StandardMaterial3D.new()
		m.vertex_color_use_as_albedo=true
		m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		m.roughness=.8
		if k in ["benchprint","dials","signs","labels","portraits","price","plates","needles","blocks"]:
			m.albedo_texture=tex(k)
			m.cull_mode=BaseMaterial3D.CULL_DISABLED
			if k=="needles":
				m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				m.alpha_scissor_threshold=.345
				m.diffuse_mode=BaseMaterial3D.DIFFUSE_BURLEY
		elif k in ["clear","fogged"]:
			m.albedo_color=Color(.58,.69,.73,.105 if k=="clear" else .27)
			m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			m.cull_mode=BaseMaterial3D.CULL_DISABLED
			m.roughness=.18
			if k=="fogged":m.albedo_texture=tex("glass_color")
		elif ResourceLoader.exists(ROOT+k+"_color.webp"):
			m.albedo_texture=tex(k+"_color")
			m.normal_enabled=true
			m.normal_texture=tex(k+"_normal")
			m.normal_scale=.88
			m.roughness_texture=tex(k+"_orm")
			m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
			m.roughness=1.
			m.ao_enabled=true
			m.ao_texture=tex(k+"_orm")
			m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
			m.ao_light_affect=.74
			if k in ["iron","metal"]:m.metallic=.19
			if k=="glass":m.metallic=.31
			if k=="snow":m.roughness=.92
		else:
			push_warning("Missing surface "+k)
	m.resource_name=k
	materials[k]=m
	return m

func tinted(k:String,c:Color)->Material:
	var key=k+c.to_html()
	if not solid.has(key):
		var m=material(k).duplicate()
		m.albedo_color=c
		solid[key]=m
	return solid[key]
