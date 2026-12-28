shader_type canvas_item;
render_mode unshaded, blend_disabled;
uniform sampler2D source : hint_screen_texture, repeat_disable, filter_linear;
uniform float strength = .65;
void fragment(){
    vec2 v=UV-.5;
    float edge=dot(v,v);
    vec2 lens=v*(1.-.045*strength*edge)+.5;
    vec2 shift=.00151*edge*strength*v;
    vec3 c=texture(source,lens).rgb;
    c.r=texture(source,lens+shift).r;
    c.b=texture(source,lens-shift).b;
    c*=1.-.12*edge*edge*strength;
    COLOR=vec4(c,1.);
}
