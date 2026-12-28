shader_type spatial;
render_mode blend_add, depth_draw_never, shadows_disabled, unshaded, fog_disabled, cull_disabled;
uniform vec3 tint : source_color = vec3(1.,.7,.38);
uniform float energy=.8;
void vertex(){
    MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],vec4(MODEL_MATRIX[3].xyz,1.));
}
void fragment(){
    float d=length(UV-.5)*2.;
    float g=max(0.,1.-d);
    float haze=g*g*g*.073+exp(-d*18.)*.24+exp(-d*46.)*.91;
    ALBEDO=tint*energy;
    ALPHA=haze;
}
