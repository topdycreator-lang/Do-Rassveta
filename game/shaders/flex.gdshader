shader_type spatial;
render_mode cull_disabled;
uniform vec3 plug = vec3(.1,.1,.1);
uniform vec3 c1 = vec3(-.2,.0,.0);
uniform vec3 c2 = vec3(-.2,.1,.0);
uniform float turns = 16.;
uniform float coil = .01;
uniform float cable = .003;
uniform float stretch = .0;
uniform bool armored=false;
// The source mesh is stored as a relaxed spiral. UV.x follows its centreline.
// A cubic bend preserves both ferrules when either receiver is lifted.
void vertex(){
    float t=clamp(UV.x,0.,1.);
    float k=1.-t;
    vec3 spine=3.*k*k*t*c1+3.*k*t*t*c2+t*t*t*plug;
    vec3 dir=normalize(k*k*c1+2.*k*t*(c2-c1)+t*t*(plug-c2));
    vec3 spine_right=normalize(cross(dir,vec3(.923,-.26,.324)));
    vec3 spine_up=cross(dir,spine_right);
    float phi=6.2831853*turns*t;
    vec3 radial=spine_right*cos(phi)+spine_up*sin(phi);
    vec3 side=cross(dir,radial);
    float width=coil*smoothstep(.0,.053,min(t,k))*(1.-stretch*.36);
    float length_along=max(.003,length(plug)+length(c1)+length(plug-c2));
    vec3 along=normalize(dir*length_along+side*width*turns*6.2831853);
    vec3 local_side=cross(along,radial);
    float a=UV.y*6.2831853;
    vec3 n=radial*cos(a)+local_side*sin(a);
    VERTEX=spine+radial*width+n*cable;
    NORMAL=n;
    TANGENT=along;
    BINORMAL=local_side;
}
void fragment(){
    float rib=armored?.8+.2*sin(UV.x*536.):1.;
    ALBEDO=(armored ? vec3(.051,.052,.054) : vec3(.034,.013,.009))*rib;
    ROUGHNESS=armored ? .426 : .595;
    METALLIC=armored ? .39 : .0;
    SPECULAR=.28;
}

