shader_type canvas_item;

uniform float vignette_strength : hint_range(0.0, 1.0) = 0.28;
uniform float crt_strength : hint_range(0.0, 0.3) = 0.055;
uniform vec4 alert_color : source_color = vec4(1.0, 0.15, 0.3, 0.0);
uniform float flash_alpha : hint_range(0.0, 1.0) = 0.0;
uniform vec3 flash_rgb : source_color = vec3(1.0, 0.96, 0.96);

void fragment() {
	vec2 centered = UV - vec2(0.5);
	float dist = length(centered) * 1.41421356;
	float vig = smoothstep(0.45, 1.15, dist) * vignette_strength;

	float scan = 0.0;
	if (crt_strength > 0.001) {
		float line_wave = 0.5 + 0.5 * sin(FRAGCOORD.y * 3.14159265);
		scan = line_wave * crt_strength;
	}

	float edge_alert = smoothstep(0.55, 1.12, dist) * alert_color.a;
	vec3 col = mix(vec3(0.0), alert_color.rgb, clamp(edge_alert / max(0.001, vig + edge_alert), 0.0, 1.0));
	float alpha = clamp(vig + scan + edge_alert, 0.0, 0.78);

	col = mix(col, flash_rgb, flash_alpha);
	alpha = clamp(alpha + flash_alpha * 0.65, 0.0, 0.85);
	COLOR = vec4(col, alpha);
}
