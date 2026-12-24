shader_type spatial;
// Federn aus tools/blender/odette: Farbe je Punkt, uv.x quer (0..1), uv.y längs in Metern, Alpha = Zufall je Feder.
// Zeichnet Kiel und schräge Federäste, franst die Ränder leicht aus und lässt Kanten seidig aufleuchten.
render_mode cull_disabled;

#include "res://assets/shaders/fur_light.gdshaderinc"

uniform float barb_width = 0.0075;
uniform float barb_strength : hint_range(0.0, 1.0) = 0.10;
uniform float sheen : hint_range(0.0, 2.0) = 1.0;
uniform float wind = 0.010;
uniform float light_scale = 1.0;

void vertex() {
	float free = smoothstep(0.15, 1.0, UV.y);
	// gemeinsame Richtung je Feder: entlang NORMAL würden sich dünne Federkörper aufblähen und umstülpen
	vec3 sway = normalize(vec3(cos(COLOR.a * 40.0), 0.25, sin(COLOR.a * 40.0)));
	VERTEX += sway * sin(TIME * 2.1 + VERTEX.x * 4.0 + VERTEX.y * 3.0 + COLOR.a * 6.0) * wind * free;
}

float hash1(float p) {
	return fract(sin(p * 127.1) * 43758.5453);
}

void fragment() {
	float side = clamp(UV.x * 2.0 - 1.0, -1.0, 1.0);
	float across = abs(side);
	float s = (UV.y - across * 0.020) / barb_width;
	float id = floor(s) + COLOR.a * 91.0 + sign(side) * 37.0;
	float edge_noise = hash1(floor(s * 0.45) + COLOR.a * 57.0 + sign(side) * 13.0);
	float fade = clamp(1.6 - fwidth(s) * 1.8, 0.0, 1.0);
	float barb = (abs(fract(s) - 0.5) * 2.0 - 0.5) * fade;
	float quill = 1.0 - smoothstep(0.03, 0.09, across);
	vec3 base = max(COLOR.rgb, vec3(0.0));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	base = pow(base, vec3(0.50));   // Browser/Handy zeigen dunkle Töne sonst fast schwarz
#endif
	NORMAL = normalize(NORMAL + vec3(0.0, 0.0, 0.0001));
	ALBEDO = base * (1.0 + barb * barb_strength + (hash1(id) - 0.5) * 0.08 * fade) * (1.0 - 0.22 * smoothstep(0.55, 1.0, across)) * (1.0 - 0.14 * quill);
	ROUGHNESS = 0.75;
	SPECULAR = 0.10;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	SPECULAR = 0.0;   // Himmelsspiegelung macht die Federn im Browser sonst grau
#endif
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	// ausgefranster Rand nur am PC: im Browser-Renderer entstehen durch discard helle Pünktchen
	if (across > 0.90 && UV.y > 0.10 && edge_noise > 0.80) {
		discard;
	}
#endif
	if (!FRONT_FACING) {
		ALBEDO *= 0.86;
	}
}

void light() {
	DIFFUSE_LIGHT += soft_diffuse(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION, 0.55) * light_scale;
	vec3 h = normalize(LIGHT + VIEW);
	SPECULAR_LIGHT += (ALBEDO + 0.02) * LIGHT_COLOR * ATTENUATION * sheen * pow(max(dot(NORMAL, h), 0.0), 16.0) * 0.35 * light_scale;
}
