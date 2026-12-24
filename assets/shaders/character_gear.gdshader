shader_type spatial;
// Kleidung, Ausrüstung und Haut der Figuren: Farbe aus Vertex-Farben, Alpha = Glanz (0 matt, 1 spiegelnd).
render_mode cull_disabled;

uniform float grain : hint_range(0.0, 0.5) = 0.10;
uniform float grain_scale = 95.0;
uniform float simple_gamma : hint_range(0.3, 1.0) = 0.72;   // Aufhellung dunkler Töne in der vereinfachten Fassung (Browser/Handy)

varying vec3 local_pos;

void vertex() {
	local_pos = VERTEX;
}

float hash3(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

void fragment() {
	float gloss = COLOR.a;
	float fabric = hash3(floor(local_pos * grain_scale)) * 0.6 + hash3(floor(local_pos * grain_scale * 2.3)) * 0.4;
	vec3 base = max(COLOR.rgb, vec3(0.0));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	base = pow(base, vec3(simple_gamma));   // Browser/Handy zeigen dunkle Töne sonst fast schwarz
#endif
	ALBEDO = base * (1.0 + (fabric - 0.5) * grain * 2.0 * (1.0 - gloss));
	ROUGHNESS = mix(0.95, 0.12, gloss);
	SPECULAR = mix(0.25, 0.6, gloss);
	RIM = 0.35 * (1.0 - gloss);
	RIM_TINT = 0.7;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	SPECULAR *= gloss;   // matte Stoffe im Browser nicht vom Himmel ausbleichen lassen
	RIM = 0.0;
#endif
}
