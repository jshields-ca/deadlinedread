shader_type canvas_item;

uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear;
uniform float vignette_strength : hint_range(0.0, 1.0) = 0.34;
uniform float crt_strength : hint_range(0.0, 0.3) = 0.16;
uniform vec4 alert_color : source_color = vec4(1.0, 0.15, 0.3, 0.0);
uniform float flash_alpha : hint_range(0.0, 1.0) = 0.0;
uniform vec3 flash_rgb : source_color = vec3(1.0, 0.96, 0.96);

void fragment() {
	vec2 raw_c = SCREEN_UV - vec2(0.5);
	float raw_dist = length(raw_c) * 1.41421356;

	// Flat modern mode when Retro CRT Glow is toggled OFF
	if (crt_strength <= 0.001) {
		float vig = smoothstep(0.45, 1.15, raw_dist) * vignette_strength;
		float edge_alert = smoothstep(0.55, 1.12, raw_dist) * alert_color.a;
		vec3 flat_col = mix(vec3(0.0), alert_color.rgb, clamp(edge_alert / max(0.001, vig + edge_alert), 0.0, 1.0));
		float flat_a = clamp(vig + edge_alert, 0.0, 0.78);
		flat_col = mix(flat_col, flash_rgb, flash_alpha);
		flat_a = clamp(flat_a + flash_alpha * 0.65, 0.0, 0.92);
		COLOR = vec4(flat_col, flat_a);
	} else {
		// Authentic curved CRT barrel-distortion UV warp
		vec2 c = (SCREEN_UV * 2.0 - 1.0) * 0.965;
		vec2 offset = c.yx / vec2(4.6, 3.6);
		vec2 warped = c + c * offset * offset;
		vec2 suv = warped * 0.5 + 0.5;

		// Smooth rounded glass tube bezel mask & glossy cyan inner glass lip
		vec2 q = abs(suv - vec2(0.5)) - vec2(0.455, 0.445);
		float edge_sdf = length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - 0.042;
		float in_bounds = step(0.0, suv.x) * step(suv.x, 1.0) * step(0.0, suv.y) * step(suv.y, 1.0);
		float bezel_mask = max(1.0 - in_bounds, smoothstep(-0.006, 0.012, edge_sdf));
		float rim_glint = exp(-abs(edge_sdf + 0.007) * 115.0) * 0.28 * in_bounds;

		vec2 s = clamp(suv, vec2(0.001), vec2(0.999));

		// Subtle corner-weighted radial RGB phosphor separation
		float ca = 0.0022 * dot(c, c);
		vec2 ca_off = c * ca;
		vec3 col = vec3(
			texture(screen_texture, clamp(s + ca_off, vec2(0.001), vec2(0.999))).r,
			texture(screen_texture, s).g,
			texture(screen_texture, clamp(s - ca_off, vec2(0.001), vec2(0.999))).b
		);

		// Lightweight 4-tap diagonal phosphor bloom for glowing neon highlights
		vec2 step_px = SCREEN_PIXEL_SIZE * vec2(2.8, 2.2);
		vec3 blur = (
			texture(screen_texture, clamp(s + vec2(step_px.x, step_px.y), vec2(0.001), vec2(0.999))).rgb +
			texture(screen_texture, clamp(s + vec2(-step_px.x, step_px.y), vec2(0.001), vec2(0.999))).rgb +
			texture(screen_texture, clamp(s + vec2(step_px.x, -step_px.y), vec2(0.001), vec2(0.999))).rgb +
			texture(screen_texture, clamp(s + vec2(-step_px.x, -step_px.y), vec2(0.001), vec2(0.999))).rgb
		) * 0.25;
		vec3 glow = max(blur - vec3(0.52), vec3(0.0));
		col += glow * 0.28;

		// Curved horizontal CRT scanlines following warped suv.y
		float scan = 0.5 + 0.5 * sin(suv.y * 270.0 * 3.14159265);
		col *= 1.0 - crt_strength * scan;

		// Curved glass tube edge vignette, cyan inner lip, boss alert, bezel & flash
		float c_dist = length(suv - vec2(0.5)) * 1.41421356;
		float vig = smoothstep(0.45, 1.15, c_dist) * vignette_strength;
		col *= (1.0 - vig);
		col += rim_glint * vec3(0.32, 0.96, 1.0);

		float edge_alert = smoothstep(0.55, 1.12, c_dist) * alert_color.a;
		col = mix(col, alert_color.rgb, clamp(edge_alert * 1.4, 0.0, 0.72));
		col = mix(col, vec3(0.02, 0.025, 0.04), bezel_mask);
		col = mix(col, flash_rgb, flash_alpha * 0.82);

		COLOR = vec4(col, 1.0);
	}
}
