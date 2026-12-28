shader_type spatial;
render_mode unshaded, depth_draw_never, blend_mix, cull_disabled, shadows_disabled;
uniform float density=.62;
uniform float shape=2.;
void fragment(){
    vec2 q=abs(UV*2.-1.);
    float d=pow(pow(q.x,shape)+pow(q.y,shape),1./shape);
    ALBEDO=vec3(.004,.006,.011);
    ALPHA=density*(1.-smoothstep(.025,1.,d));
}
