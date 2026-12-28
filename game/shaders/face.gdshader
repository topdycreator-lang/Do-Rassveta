shader_type spatial;
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic;
uniform float line=0.;
uniform float actor=0.;
uniform float phase=0.;
void fragment(){
    vec2 st=UV;
    vec2 q=fract(st*2.);
    float ey=actor==0.?.451:actor==1.?.469:actor==2.?.454:.472;
    float mx=actor==2.?.517:.5;
    float my=actor==0.?.72:actor==2.?.736:.734;
    float jaw=exp(-pow(abs((q.x-mx)/.098),4.))*line;
    float dy=q.y-my;
    float aperture=jaw*.014;
    st.y-=sign(dy)*aperture*.47*exp(-abs(dy)*12.);
    float closed=1.-smoothstep(.001,.092,abs(mod(TIME+phase,3.73+phase*.14)-.245));
    float lids=(1.-smoothstep(.026,.066,abs(abs(q.x-mx)-.13)))*closed;
    st.y+=lids*.024*exp(-abs(ey-q.y)*43.);
    vec3 albedo=texture(skin,st).rgb;
    albedo*=1.-(1.-smoothstep(.0,aperture+.001,abs(dy)))*line*.9;
    float curve=1.-smoothstep(.102,.31,abs(q.x-mx));
    albedo*=1.-.139*(1.-curve);
    ALBEDO=albedo;
    EMISSION=albedo*.166;
    SPECULAR=.14;
    ROUGHNESS=.73;
}
void light(){
    float d=max(.0,dot(NORMAL,LIGHT)*.56+.44);
    DIFFUSE_LIGHT+=d*ATTENUATION*LIGHT_COLOR*.156;
}
