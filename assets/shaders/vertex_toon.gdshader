shader_type spatial;
// Rare-Look: Vertex-Farben, weiches "Wrap"-Licht mit farbigem (nicht grauem) Schatten,
// leichter Randlicht-Schimmer, optionale 128-px-Pinseltextur (weltbezogen, ohne UVs).
render_mode specular_disabled;

#include "res://assets/shaders/fade_occluder.gdshaderinc"

uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 shadow_tint : source_color = vec4(0.62, 0.55, 0.85, 1.0);
uniform float wrap : hint_range(0.0, 1.0) = 0.5;
uniform float shadow_strength : hint_range(0.0, 1.0) = 0.6;
uniform float rim_strength : hint_range(0.0, 1.0) = 0.18;
uniform sampler2D detail_tex : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float detail_scale = 0.5;
uniform float detail_strength : hint_range(0.0, 1.0) = 0.0;
// Wind: Pflanzen wiegen sich – je höher über dem Objekt-Ursprung, desto stärker.
uniform float wind_strength = 0.0;
uniform float wind_speed = 1.6;

varying vec3 wpos;
varying vec3 wnorm;

void vertex() {
	if (wind_strength > 0.0) {
		vec3 origin = MODEL_MATRIX[3].xyz;
		float k = max(VERTEX.y, 0.0) * wind_strength;
		float ph = TIME * wind_speed + origin.x * 0.31 + origin.z * 0.17;
		VERTEX.x += sin(ph) * k * 0.06;
		VERTEX.z += cos(ph * 0.8) * k * 0.04;
	}
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	fade_occluder_discard(FRAGCOORD.xy);
	vec3 base = COLOR.rgb * tint.rgb;
	if (detail_strength > 0.0) {
		vec3 n = pow(abs(wnorm), vec3(4.0));
		n /= (n.x + n.y + n.z);
		vec3 d = texture(detail_tex, wpos.zy * detail_scale).rgb * n.x
			+ texture(detail_tex, wpos.xz * detail_scale).rgb * n.y
			+ texture(detail_tex, wpos.xy * detail_scale).rgb * n.z;
		base *= mix(vec3(1.0), d, detail_strength);
	}
	ALBEDO = base;
	ROUGHNESS = 1.0;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = base * rim * rim_strength;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float w = clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0);
	vec3 lit = mix(shadow_tint.rgb * shadow_strength, vec3(1.0), w);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * lit / PI;
}
