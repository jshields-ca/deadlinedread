shader_type canvas_item;

uniform float vignette_strength : hint_range(0.0, 1.0) = 0.34;
uniform float crt_strength : hint_range(0.0, 0.3) = 0.16;
uniform vec4 alert_color : source_color = vec4(1.0, 0.15, 0.3, 0.0);
uniform float flash_alpha : hint_range(0.0, 1.0) = 0.0;
uniform vec3 flash_rgb : source_color = vec3(1.0, 0.96, 0.96);

void fragment() {
	vec2 centered = UV - vec2(0.5);
	float dist = length(centered) * 1.41421356;
	float vig = smoothstep(0.42, 1.15, dist) * vignette_strength;

	float scan = 0.0;
	float bezel_mask = 0.0;
	float rim_glint = 0.0;
	if (crt_strength > 0.001) {
		// Alias-free viewport-normalized horizontal scanlines
		float line_wave = 0.5 + 0.5 * sin(UV.y * 270.0 * 3.14159265);
		scan = line_wave * crt_strength;

		// Smooth rounded CRT glass tube bezel & cyan inner tube reflection lip
		vec2 q = abs(centered) - vec2(0.435, 0.425);
		float corner_sdf = length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - 0.055;
		bezel_mask = smoothstep(-0.008, 0.014, corner_sdf);
		rim_glint = exp(-abs(corner_sdf + 0.008) * 110.0) * 0.24;
	}

	float edge_alert = smoothstep(0.55, 1.12, dist) * alert_color.a;
	vec3 col = mix(vec3(0.01, 0.02, 0.04), alert_color.rgb, clamp(edge_alert / max(0.001, vig + edge_alert), 0.0, 1.0));
	col = mix(col, vec3(0.28, 0.96, 1.0), clamp(rim_glint * 2.2, 0.0, 1.0));
	col = mix(col, vec3(0.02, 0.025, 0.04), bezel_mask);

	float alpha = clamp(vig + scan + edge_alert + rim_glint, 0.0, 0.80);
	alpha = max(alpha, bezel_mask * 0.94);

	col = mix(col, flash_rgb, flash_alpha);
	alpha = clamp(alpha + flash_alpha * 0.65, 0.0, 0.96);
	COLOR = vec4(col, alpha);
}
