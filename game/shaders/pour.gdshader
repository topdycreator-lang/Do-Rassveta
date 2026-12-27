shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never;
// A local 1 m mesh points up from the impact on the tea to the kettle spout.
// Kept in local space so the centre of both end rings remains anchored.
uniform vec3 arc_local=vec3(0.0);
varying float height;
void vertex() {
    float h=clamp(VERTEX.y,0.,1.);
    height=h;
    float free_length=h*(1.0-h);
    VERTEX.xz*=1.0+free_length*(.34*sin(29.0*h+TIME*14.)+.22*cos(h*48.+TIME*29.));
    VERTEX.xyz+=arc_local*free_length;
}
void fragment() {
    float h=height;
    float wobble=sin(31.*h+TIME*14.)+.42*cos(64.*h+TIME*19.);
    float edge=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),1.8);
    float side=dot(NORMAL,normalize(vec3(-.72,.04,.68)));
    float lamp=smoothstep(.86,1.,side+.056*wobble);
    float window=pow(max(0.,dot(NORMAL,normalize(vec3(.84,.24,.49)))),14.);
    vec3 col=mix(vec3(.17,.115,.068),vec3(.69,.76,.82),edge);
    col+=vec3(1.,.86,.64)*lamp*.93+vec3(.52,.67,.85)*window*.94;
    ALBEDO=col;
    ALPHA=clamp(.43+.24*edge+.32*lamp+.18*window+.045*wobble,.2,.96);
}
