shader_type spatial;
// Fell in Schichten: Dieselbe Oberfläche wird mehrfach leicht nach außen versetzt gezeichnet (next_pass,
// siehe src/visual/fur_shells.gd). Jede Schicht zeigt nur die Punkte, an denen dort noch ein Haar steht.
// shell = 0 ist die Haut darunter, shell = 1 die Haarspitzen. Fellkarte: R Länge, G Verdeckung, B Strähnen.
render_mode specular_disabled;

#include "res://assets/shaders/fur_light.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D fur_map : hint_default_white, filter_linear_mipmap;
uniform float shell : hint_range(0.0, 1.0) = 0.0;
uniform float fur_length = 0.042;
uniform float density = 900.0;
uniform float thickness : hint_range(0.0, 2.0) = 0.95;
uniform vec3 comb = vec3(0.0, -0.75, 0.25);
uniform float comb_strength : hint_range(0.0, 2.0) = 0.85;
uniform float root_shade : hint_range(0.0, 1.0) = 0.62;
uniform float wind = 0.05;
uniform float depth_of_color = 1.0;   // > 1 = sattere, tiefere Fellfarbe
uniform float light_scale = 1.0;   // Browser/Handy rechnen Licht heller, FurShells gleicht das aus

varying float fur_len;

void vertex() {
	fur_len = textureLod(fur_map, UV, 0.0).r;
	vec3 flat_comb = comb - NORMAL * dot(comb, NORMAL);
	float sway = sin(TIME * 1.7 + VERTEX.x * 3.0 + VERTEX.y * 2.0) * wind;
	vec3 lean = (flat_comb + vec3(sway, 0.0, sway * 0.5)) * comb_strength * shell * shell;
	VERTEX += normalize(NORMAL + lean) * fur_length * fur_len * shell;
	NORMAL = normalize(NORMAL + lean * 0.35);
}

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void fragment() {
	vec3 fur = texture(fur_map, UV).rgb;
	vec3 base = pow(texture(albedo_tex, UV).rgb, vec3(depth_of_color));
	float tint = 1.0;
	if (shell > 0.0) {
		// verdrehtes, versetztes Raster: keine sichtbaren Reihen
		vec2 s = mat2(vec2(0.819, 0.574), vec2(-0.574, 0.819)) * UV * density;
		s.x += 0.5 * mod(floor(s.y), 2.0);
		vec2 cell = floor(s);
		vec2 q = fract(s) - 0.5;
		float h = hash(cell);
		q += (vec2(hash(cell + 17.0), hash(cell + 41.0)) - 0.5) * 0.45;
		float top = mix(0.45, 1.0, h) * smoothstep(0.02, 0.25, fur.r);
		float r = thickness * 0.5 * (1.0 - pow(shell / max(top, 0.001), 1.6));
		if (shell > top || length(q) > r) {
			discard;
		}
		tint = mix(0.92, 1.08, hash(cell + 5.0));
	}
	float root = mix(1.0, mix(root_shade, 1.14, sqrt(shell)), smoothstep(0.03, 0.3, fur.r));
	ALBEDO = base * tint * root;
	AO = mix(0.35, 1.0, fur.g);
	AO_LIGHT_AFFECT = 0.45;
	ROUGHNESS = 0.9;
}

void light() {
	DIFFUSE_LIGHT += soft_diffuse(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION, 0.3 + shell) * light_scale;
}
