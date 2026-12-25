shader_type spatial;
// Wasserfall: ein Band, über das helle Strähnen nach unten laufen. Punktfarbe des Bands: R = quer 0..1, G = Länge / 8 m,
// B = Fallhöhe (0 oben .. 1 unten). Unten wird es schaumig weiß.
render_mode blend_mix, cull_disabled, depth_draw_never;

uniform sampler2D streak_tex : filter_linear_mipmap, repeat_enable;
uniform vec4 water_color : source_color = vec4(0.52, 0.86, 0.94, 1.0);
uniform vec4 foam_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float speed = 1.5;

void fragment() {
	float across = COLOR.r;
	float along = COLOR.g * 8.0;
	float s1 = texture(streak_tex, vec2(across * 0.8, along * 0.20 - TIME * speed * 0.33)).r;
	float s2 = texture(streak_tex, vec2(across * 1.7 + 0.3, along * 0.34 - TIME * speed * 0.52)).r;
	float streak = s1 * 0.6 + s2 * 0.4;
	float edge = smoothstep(0.0, 0.18, across) * smoothstep(1.0, 0.82, across);
	float foam = smoothstep(0.42, 0.72, streak + COLOR.b * 0.38);
	ALBEDO = mix(water_color.rgb, foam_color.rgb, foam);
	ALPHA = edge * mix(0.70, 1.0, foam);
	EMISSION = ALBEDO * 0.22;
	ROUGHNESS = 0.3;
	SPECULAR = 0.3;
}
