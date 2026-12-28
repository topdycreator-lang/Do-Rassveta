shader_type spatial;
render_mode unshaded, depth_draw_never, blend_mix, cull_disabled, fog_disabled, shadows_disabled;
uniform sampler2D mist;
uniform float breath;
void fragment(){
    vec2 t=UV*.48+vec2(-TIME*.061,TIME*.052);
    float m=texture(mist,t).b;
    float noise=smoothstep(.24,.72,m);
    float feather=1.-smoothstep(.01,.48,length(UV-.5));
    ALBEDO=vec3(.58,.61,.67);
    ALPHA=breath*noise*feather;
}
