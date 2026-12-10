shader_type canvas_item;
// Sharp-pixel sampling (uniform texels at any zoom/stretch) + part-aware normal/cel/material lighting.
uniform float light_gain : hint_range(0.0, 2.0) = 1.0;
uniform bool use_normal_map = false;
uniform bool use_cel_steps = false;
uniform bool use_material_mask = false;
uniform sampler2D material_mask : filter_nearest, repeat_disable;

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
	float shade = 1.0;
	float spec = 0.0;
	if (use_normal_map) {
		float w = clamp(dot(NORMAL, LIGHT_DIRECTION) * 0.5 + 0.5, 0.0, 1.0);
		if (use_cel_steps) {
			float stepped = floor(w * 3.999) / 3.0;
			float band = mix(w, stepped, 0.72);
			shade = mix(0.42, 1.08, band);
		} else {
			shade = mix(0.45, 1.0, w);
		}
		if (use_material_mask) {
			vec3 mm = texture(material_mask, UV).rgb;
			shade *= mix(0.62, 1.0, mm.g);
			vec3 half_vec = normalize(LIGHT_DIRECTION + vec3(0.0, 0.0, 1.0));
			spec = pow(max(0.0, dot(NORMAL, half_vec)), 12.0) * mm.r * 0.90;
		}
	}
	vec3 lit_rgb = COLOR.rgb * shade + vec3(spec);
	LIGHT = vec4(LIGHT_COLOR.rgb * lit_rgb * LIGHT_ENERGY * light_gain, LIGHT_COLOR.a);
}
