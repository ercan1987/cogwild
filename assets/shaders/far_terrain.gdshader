shader_type spatial;
// Fernform großer Landschaften (tools/blender/berg/build_berg.py): dieselben gemalten Texturen wie die nahen Felsen und Grasdecken,
// aber nur ihre mittlere Farbe (kleinste Texturstufe) – so passt der Farbton in jeder Fassung zum Nahbereich. Punktfarbe:
// R = Helligkeit wie beim nahen Netz, G = 1 auf Grasdecken, B = Farbwechsel des Grases. Licht wie die nahen Felsen.

#include "res://assets/shaders/toon.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D grass_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec4 dark_tint : source_color = vec4(0.66, 0.52, 0.48, 1.0);
uniform vec4 grass_tint : source_color = vec4(1.0, 0.90, 0.80, 1.0);
uniform vec4 warm_tint : source_color = vec4(1.12, 1.06, 0.72, 1.0);
uniform vec4 under_tint : source_color = vec4(0.32, 0.50, 0.30, 1.0);

void fragment() {
	vec3 fels = textureLod(albedo_tex, vec2(0.5), 12.0).rgb;
	fels = mix(fels * dark_tint.rgb, fels, smoothstep(0.15, 0.85, COLOR.r));
	vec3 gras = textureLod(grass_tex, vec2(0.5), 12.0).rgb * grass_tint.rgb * mix(vec3(1.0), warm_tint.rgb, COLOR.b);
	gras = mix(gras * under_tint.rgb, gras, smoothstep(0.35, 0.85, COLOR.r));
	ALBEDO = mix(fels, gras, COLOR.g);
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
	EMISSION += toon_rim(NORMAL, VIEW) * ALBEDO;
}
