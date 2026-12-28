shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, unshaded, shadows_disabled;
uniform sampler2D frost : source_color,filter_linear_mipmap;
uniform bool display_case=false;
void fragment(){
    vec2 uv=UV;
    vec2 m=min(uv,1.-uv);
    vec3 wet=texture(frost,uv).rgb;
    float edge=1.-smoothstep(.01,.24,min(m.x,m.y));
    float sky=max(.0,dot(reflect(-VIEW,NORMAL),(VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz));
    float cloudy=clamp((wet.g-.18)*1.6,.0,.68);
    float fresnel=pow(1.-abs(dot(VIEW,NORMAL)),2.4);
    ALBEDO=mix(vec3(.019,.03,.044),vec3(.11,.15,.19),sky+.36*cloudy)+vec3(.055,.078,.095)*edge;
    ALPHA=clamp(.125+cloudy*.714+.19*edge+fresnel*.57,.15,.82);
    if(display_case){
        ALBEDO=vec3(.13,.131,.11)+.27*wet+vec3(.1,.11,.095)*sky;
        ALPHA=clamp(.107+.86*cloudy+.31*edge+fresnel*.67,.092,.71);
    }
}
