shader_type spatial;
// Wasserfall/Bach im Rare-Stil: helle Schaumstreifen laufen nach unten (UV.y), Ränder weich ausgeblendet.
render_mode unshaded, cull_disabled, depth_draw_opaque;

uniform vec4 water_color : source_color = vec4(0.45, 0.76, 0.96, 0.82);
uniform vec4 foam_color : source_color = vec4(1.0, 1.0, 1.0, 0.95);
uniform float speed = 1.4;
instance uniform vec2 size = vec2(4.0, 10.0);

void fragment() {
	vec2 w = UV * size;
	float wob = sin(w.x * 2.3 + TIME * 1.7) * 0.35 + sin(w.x * 5.1) * 0.2;
	float s = sin((w.y * 1.6 - TIME * speed * 9.0) + wob * 3.0);
	float foam = smoothstep(0.55, 0.8, s);
	float edge = smoothstep(0.0, 0.35, w.x) * smoothstep(size.x, size.x - 0.35, w.x);
	float bottom = smoothstep(size.y, size.y - 1.2, w.y);
	foam = max(foam, 1.0 - bottom);
	ALBEDO = mix(water_color.rgb, foam_color.rgb, foam);
	ALPHA = mix(water_color.a, foam_color.a, foam) * edge;
}
