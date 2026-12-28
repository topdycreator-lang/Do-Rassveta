shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;
uniform sampler2D painted : source_color, filter_linear_mipmap;
uniform sampler2D carpet : source_color, filter_linear_mipmap;
uniform int kind = 0;
uniform float brightness = 1.;
varying flat vec3 key;
varying vec3 local;
varying vec3 tone;
float hash(vec2 p){
    vec3 p3 = fract(vec3(p.xyx) * vec3(.1031,.1030,.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x+p3.y)*p3.z);
}
void vertex(){
    local=VERTEX;
    vec3 place=MODEL_MATRIX[3].xyz;
    vec2 id=place.xz+place.y*vec2(7.1,19.2)+floor((VERTEX.x+6.)/3.)*vec2(12.,21.);
    if(kind==3||kind==4||kind==5){id=place.xz+place.y*vec2(7.1,19.2);}
    key=vec3(hash(id), hash(id+11.937),hash(id+4.23));
    tone=COLOR.rgb;
}
void fragment(){
    vec3 c=tone*brightness;
    if(kind==1||kind==3){
        vec2 uv=UV;
        uv=fract(uv+floor(key.yz*4.)*.25);
        vec3 img=texture(painted,uv).rgb;
        float a=key.x;
        vec3 t=vec3(.014,.021,.031);
        if(a>.655)t=vec3(1.32,.69,.29)*(.51+key.z);
        if(a>.81)t=vec3(1.52,1.14,.70);
        if(a>.91)t=vec3(.27,.422,.62)*(.85+.12*sin(TIME*6.2+key.y*24.)+.046*sin(4.5*TIME));
        if(kind==3)t=vec3(1.39,.946,.547);
        vec3 ref=vec3(.007,.012,.021)*(.31+.69*key.y);
        c=(img*t+ref)*brightness;
        if(kind==1)c+=vec3(.008,.012,.022)*pow(1.-abs(dot(NORMAL,VIEW)),3.);
    }
    if(kind==2)c*=texture(painted,UV).rgb;
    if(kind==4){
        vec3 delta=vec3(0.,2.26,-2.07)-local;
        float d=length(delta);
        float lit=clamp(dot(NORMAL,normalize(mat3(VIEW_MATRIX)*mat3(MODEL_MATRIX)*delta)),.0,1.);
        float occl=clamp((1.58-abs(local.x))*2.8,.42,1.) * clamp(local.y+.1,.4,1.);
        vec3 light=vec3(1.,.637,.31)*((.41+.92*lit)/(d*d*.56+.34)+.127);
        if(key.x>.8){light=light*vec3(.33,.5,.95)+vec3(.02,.045,.071)*(.9+.1*sin(TIME*4.9));}
        vec2 pattern=local.xy*.42;
        float wood=texture(painted,UV*.5).r;
        float w=texture(painted,local.xy*.97).r;
        if(local.z< -3.91 && local.z> -4.04 && local.y<2.4 && local.y>.75){
            c=texture(carpet,pattern).rgb*1.18;
        }else{
            c*=clamp(.32+wood*.91+w*.78,.28,1.19);
        }
        float corner=clamp((4.22+local.z)*.46+.43,.5,1.);
        light*=vec3(1.,.8,.67);
        c*=light*occl*corner;
        c+=tone*exp(-distance(vec3(-.71,1.61,-1.44),local)*2.02)*vec3(.09,.23,.4);
    }
    if(kind==5){
        vec2 p=UV*2.-1.;
        vec2 inside=abs(p)-vec2(.903,.888);
        float mask=1.-smoothstep(.091,.102,length(max(inside,vec2(0.))));
        vec2 uv=.5+.485*p*(1.+dot(p,p)*.041);
        float frame=floor(TIME*25.);
        float line=floor(uv.y*576.);
        float h=hash(vec2(frame,line))-.5;
        float snow=hash(floor(uv*vec2(629.,576.))+vec2(frame*47.,frame*9.));
        uv.x+=h*.00162+.00073*sin(TIME*6.+uv.y*101.);
        vec3 picture=texture(painted,uv).rgb;
        picture.r=texture(painted,uv+vec2(.00151,.0)).r;
        float roll=abs(fract(TIME*.217+uv.y)-.49);
        float atten=1.-.093*(1.-smoothstep(.003,.149,roll));
        float lines=1.-.163*cos(uv.y*1113.6)*max(.0,1.-fwidth(uv.y)*193.);
        vec3 glass=vec3(.01,.014,.017)+vec3(.048,.047,.042)*pow(max(0.,1.-abs(dot(NORMAL,VIEW))),1.6);
        float field=.004+.96*mask*(1.-dot(p,p)*.169);
        c=glass+field*(picture*vec3(.78,.89,.985)+vec3(.029*snow))*lines*atten*brightness;
    }
    ALBEDO=c;
}
