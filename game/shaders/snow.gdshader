shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_never, shadows_disabled, diffuse_lambert;
uniform vec3 origin;
uniform float snow_alpha = 1.;
varying float fade;
void vertex(){
    vec3 home=MODEL_MATRIX[3].xyz;
    vec3 drift=vec3(TIME*.62+sin(TIME*.918+home.x)*.45,-TIME*(.87+.21*sin(home.z*18.)),TIME*.153+cos(TIME+home.z)*.137);
    vec3 size=vec3(24.,13.,24.);
    vec3 p=mod(home+drift-origin+size*.5,size)-size*.5;
    float d=length(p);
    fade=(1.-smoothstep(8.,12.,d))*smoothstep(.46,1.6,d);
    MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],vec4(origin+p,1.));
    VERTEX.xy*=vec2(.6,.94)*(.88+.21*sin(home.y*74.));
}
void fragment(){
    ALBEDO=vec3(.85,.89,.92);
    EMISSION=vec3(.176,.21,.26);
    ROUGHNESS=.91;
    ALPHA=(1.-smoothstep(.02,.51,length(UV-vec2(.5))))*fade*snow_alpha*.78;
}
