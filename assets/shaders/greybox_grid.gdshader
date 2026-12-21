shader_type spatial;
// Greybox-Raster: 1-m-Linien in Weltkoordinaten, damit Abstände und Höhen ablesbar sind.
render_mode diffuse_lambert, specular_disabled;

#include "res://assets/shaders/fade_occluder.gdshaderinc"

uniform vec4 base_color : source_color = vec4(0.62, 0.62, 0.64, 1.0);
uniform vec4 line_color : source_color = vec4(0.32, 0.32, 0.36, 1.0);
uniform float cell = 1.0;
uniform float line_width = 0.035;

varying vec3 wpos;
varying vec3 wnorm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	fade_occluder_discard(FRAGCOORD.xy);
	vec3 n = abs(wnorm);
	vec2 uv = n.y > 0.5 ? wpos.xz : (n.x > n.z ? wpos.zy : wpos.xy);
	vec2 g = abs(fract(uv / cell - 0.5) - 0.5) * cell;
	float line = 1.0 - smoothstep(line_width * 0.5, line_width, min(g.x, g.y));
	vec2 g5 = abs(fract(uv / (cell * 5.0) - 0.5) - 0.5) * cell * 5.0;
	float major = 1.0 - smoothstep(line_width, line_width * 2.0, min(g5.x, g5.y));
	ALBEDO = mix(base_color.rgb, line_color.rgb, max(line * 0.6, major * 0.9));
	ROUGHNESS = 1.0;
}
