shader_type spatial;
// Einschlagstelle am Boden: dunkle Mulde mit Rissen nach allen Seiten, bleibt kurz stehen und verblasst.
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.22, 0.14, 0.08, 0.62);
uniform float fade : hint_range(0.0, 1.0) = 1.0;
uniform float cracks = 9.0;

float hash(float n) {
	return fract(sin(n * 127.1) * 43758.5453);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float s = (atan(p.y, p.x) / TAU + 0.5) * cracks;
	float id = floor(s);
	float len = 0.42 + 0.5 * hash(id);                              // jeder Riss ist anders lang
	float bend = (hash(id + 7.0) - 0.5) * 0.55 * r;                 // und knickt leicht ab
	float width = 0.15 * max(1.0 - r / len, 0.0);                   // nach außen dünner
	float crack = (1.0 - smoothstep(width * 0.5, width, abs(fract(s) - 0.5 + bend))) * step(r, len) * step(0.001, width);
	float pit = (1.0 - smoothstep(0.14, 0.40, r)) * 0.85;
	ALBEDO = tint.rgb;
	ALPHA = clamp(max(crack, pit), 0.0, 1.0) * tint.a * fade;
}
