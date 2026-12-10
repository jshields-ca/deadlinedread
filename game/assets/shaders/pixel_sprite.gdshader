shader_type canvas_item;
// Sharp-pixel sampling (uniform texels at any zoom/stretch) + optional normal-mapped lighting.
uniform float light_gain : hint_range(0.0, 2.0) = 1.0;
uniform bool use_normal_map = false;

void fragment() {
	vec2 tex_size = vec2(textureSize(TEXTURE, 0));
	vec2 px = UV * tex_size;
	vec2 seam = floor(px + 0.5);
	vec2 fw = max(fwidth(px), vec2(0.0001));
	px = seam + clamp((px - seam) / fw, -0.5, 0.5);
	vec2 uv = px / tex_size;
	COLOR = texture(TEXTURE, uv) * COLOR;
	if (use_normal_map) {
		NORMAL_MAP = texture(NORMAL_TEXTURE, uv).rgb;
	}
}

void light() {
	float wrap_ndotl = use_normal_map ? mix(0.45, 1.0, dot(NORMAL, LIGHT_DIRECTION) * 0.5 + 0.5) : 1.0;
	LIGHT = vec4(LIGHT_COLOR.rgb * COLOR.rgb * LIGHT_ENERGY * wrap_ndotl * light_gain, LIGHT_COLOR.a);
}
