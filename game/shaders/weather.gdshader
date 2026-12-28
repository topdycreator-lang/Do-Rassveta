shader_type spatial;
render_mode specular_schlick_ggx;
uniform sampler2D base : source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D detail : hint_normal,filter_linear_mipmap_anisotropic;
uniform sampler2D channels : filter_linear_mipmap;
uniform sampler2D runoff : filter_linear_mipmap;
uniform sampler2D chips : source_color,filter_linear_mipmap;
varying vec3 ws;
varying vec3 position;
varying vec3 axis;
varying flat vec4 id;
float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031); p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
void vertex(){
	ws=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	position=VERTEX;
	axis=abs(NORMAL);
	vec3 src=MODEL_MATRIX[3].xyz;
	vec2 key=src.xz+src.y*vec2(15.32,17.5);
	id=vec4(hash(key),hash(key+14.611),hash(key+vec2(.34,5.)),hash(key-1.16));
}
void fragment(){
	vec2 uv=UV+id.xy;
	vec3 col=texture(base,uv).rgb;
	vec3 orm=texture(channels,uv).rgb;
	vec3 raw=texture(chips,uv*1.8-id.zw).rgb;
	float low=1.-smoothstep(.05,1.56,ws.y);
	float reveal=clamp(-position.z*3.,0.,1.);
	float corner=1.-clamp(axis.z,.0,1.);
	float t=clamp(position.x/3.+2.,.0,3.99);
	vec2 tile=vec2(fract(t),clamp(1.-position.y/3.,.001,.999));
	float cell=floor(t);
	if(id.z>.52){cell=3.-cell;tile.x=1.-tile.x;}
	vec2 suv=(vec2(mod(cell,2.),floor(cell*.5))+.002+.996*tile)*.5;
	vec3 dirt=textureLod(runoff,suv,clamp(log2(max(.5,length(VERTEX)*.46)),0.,6.)).rgb;
	float damp=dirt.r*(.27+.68*id.y)*(1.-corner*.6);
	float stain=clamp(dirt.g*(.70+.55*id.w),0.,1.);
	float patch=clamp(dirt.b*(.36+.72*id.x),0.,1.);
	col*=vec3(1.07,1.,.96)*(.89+.26*id.w);
	col=mix(col,raw,.23+low*.27);
	col*=max(vec3(.14),vec3(1.)-damp*vec3(.82,.82,.76));
	col=mix(col,raw*vec3(.60,.23,.11),stain*.87);
	col=mix(col,raw*mix(.42,1.1,id.y),patch*.82);
	col*=1.-low*(.31+raw.r*.66);
	col*=1.-corner*.45-reveal*.24;
	col*=1.-.37*(1.-smoothstep(0.,.22,abs(position.y-2.9)))*(1.-corner);
	ALBEDO=col*COLOR.rgb;
	NORMAL_MAP=texture(detail,uv).xyz;
	NORMAL_MAP_DEPTH=1.28;
	AO=orm.r*(1.-damp*.24);
	AO_LIGHT_AFFECT=.71;
	ROUGHNESS=clamp(orm.g-.16*damp,.45,1.);
	SPECULAR=.21;
}
