shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D mask_map : filter_linear_mipmap;
uniform sampler2D snow : source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D ice : source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D street : source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D slush : source_color,filter_linear_mipmap;
uniform sampler2D powder : hint_normal,filter_linear_mipmap_anisotropic;
uniform sampler2D rut : hint_normal,filter_linear_mipmap_anisotropic;
uniform sampler2D wet : filter_linear_mipmap_anisotropic;
uniform sampler2D glitter : filter_linear_mipmap;
uniform float vehicle=-100.;
varying vec2 pt;
void vertex(){
    pt=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
}
void fragment(){
    vec2 p=pt/3.3;
    vec2 w=vec2(p.x*.771-p.y*.61,p.y*.771+p.x*.61);
    vec4 blend=texture(mask_map,pt/160.+.5);
    float noise=texture(glitter,w*.42).b;
    float rough=texture(wet,p*1.26).g;
    vec3 white=texture(snow,w).rgb;
    vec3 gravel=texture(slush,p).rgb;
    vec3 crust=texture(ice,vec2(p.x,p.y*.78)).rgb;
    vec3 road=texture(street,p).rgb;
    float wetness=smoothstep(.13,.78,blend.g+noise*.15);
    vec3 c=mix(white,crust,blend.r);
    float coverage=smoothstep(.03,.95,blend.g);
    c=mix(c,road*(.69+.47*rough),coverage);
    c=mix(c,gravel,.87*blend.b);
    float wear=max(max(blend.r,blend.g),blend.b);
    vec3 n=texture(powder,w).rgb;
    vec3 earth=texture(rut,p).rgb;
    NORMAL_MAP=mix(n,earth,wear);
    NORMAL_MAP_DEPTH=mix(.98,.44,wetness);
    float sheen=mix(.82,.28+(rough-.5)*.32,blend.r);
    ROUGHNESS=mix(mix(sheen,.175+rough*.31,wetness),.42,blend.b);
    SPECULAR=mix(.32,.69,wetness);
    ALBEDO=c*(.77+.39*noise)*blend.a;
    vec2 offset=pt-vec2(vehicle,54.67);
    float under=1.-smoothstep(-.19,.73,length(max(abs(offset)-vec2(4.56,1.08),vec2(0.))));
    ALBEDO*=1.-.83*under;
    if(abs(offset.x)<11. && abs(offset.y)<6.){
        vec3 ray=normalize(vec3(pt.x,.0,pt.y)-CAMERA_POSITION_WORLD);
        ray.y*=-1.;
        vec3 from_tail=vec3(4.913-offset.x,.81,-.921-offset.y);
        float reflection=pow(clamp(dot(normalize(from_tail),ray),0.,1.),20.)*(1.-smoothstep(.0,5.,length(from_tail)));
        EMISSION+=vec3(.41,.029,.008)*reflection*coverage*(.22+rough);
    }
    AO=clamp(.17+blend.a,0.,1.);
    AO_LIGHT_AFFECT=.62;
}
