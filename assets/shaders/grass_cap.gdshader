shader_type spatial;
// Grasdecke über Fels und Erde: oben gemaltes Gras, an Kante und Unterseite dunkler. Punktfarbe: R = Helligkeit (Unterseite dunkel),
// G = Erde (festgetretener Weg), B = Farbwechsel in großen Flecken.

#include "res://assets/shaders/toon.gdshaderinc"

uniform sampler2D grass_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float tile_size = 3.2;
uniform vec4 tint : source_color = vec4(1.0, 0.90, 0.80, 1.0);
uniform vec4 warm_tint : source_color = vec4(1.12, 1.06, 0.72, 1.0);     // sonnige Flecken: gelblicher
uniform vec4 under_tint : source_color = vec4(0.32, 0.50, 0.30, 1.0);    // Unterseite und Lappen
uniform vec4 dirt_tint : source_color = vec4(0.74, 0.66, 0.66, 1.0);

varying vec3 wpos;
varying vec3 wnorm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 w = pow(abs(wnorm), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec3 col = texture(grass_tex, wpos.zy / tile_size).rgb * w.x + texture(grass_tex, wpos.xz / tile_size).rgb * w.y + texture(grass_tex, wpos.xy / tile_size).rgb * w.z;
	col *= tint.rgb * mix(vec3(1.0), warm_tint.rgb, COLOR.b);
	col = mix(col * under_tint.rgb, col, smoothstep(0.35, 0.85, COLOR.r));
	col = mix(col, texture(dirt_tex, wpos.xz / 2.6).rgb * dirt_tint.rgb, COLOR.g * 0.85);
	ALBEDO = col;
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
	EMISSION += toon_rim(NORMAL, VIEW) * ALBEDO;
}
