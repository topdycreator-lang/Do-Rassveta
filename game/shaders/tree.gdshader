shader_type spatial;
render_mode cull_disabled;
uniform sampler2D bark : source_color,filter_linear_mipmap;
uniform bool wire = false;
varying vec3 tone;
void vertex(){
    float s=sin(TIME*1.167+MODEL_MATRIX[3].x*.9+VERTEX.z);
    if(wire){VERTEX.z+=.066*sin(TIME*.7+VERTEX.x*.12)*sin(VERTEX.x*.15708);}
    else {VERTEX.x+=max(VERTEX.y-2.,0.)*.009*s;VERTEX.z+=max(VERTEX.y-3.,0.)*.007*cos(TIME*1.43+VERTEX.x);}
    tone=COLOR.rgb;
}
void fragment(){
    ALBEDO=tone*(wire?vec3(.63):texture(bark,UV).rgb);
    ROUGHNESS=.91;
}
