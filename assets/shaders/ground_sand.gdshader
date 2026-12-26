shader_type spatial;
// Grundgelände einer ganzen Insel: Sand und Meeresboden wie beach_sand, an Steilhängen (Kaimauer, Seebecken, Höhlengraben) geht
// der Sand in gemalten Fels über – ein Netz ohne Naht. Punktfarbe: R = Nässe, G = Farbwechsel, B = Tiefe unter Wasser.

#include "res://assets/shaders/toon.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D light_net : filter_linear_mipmap, repeat_enable;
uniform sampler2D rock_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_size = 3.6;
uniform float rock_size = 4.2;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 wet_tint : source_color = vec4(0.80, 0.70, 0.56, 1.0);
uniform vec4 shade_tint : source_color = vec4(0.88, 0.80, 0.70, 1.0);
uniform vec4 rock_tint : source_color = vec4(0.86, 0.80, 0.76, 1.0);
uniform float net_strength : hint_range(0.0, 2.0) = 0.5;
uniform float ripple_depth : hint_range(0.0, 2.0) = 0.9;

varying vec3 wpos;
varying vec3 wnorm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 uv = wpos.xz / tile_size;
	vec3 col = texture(albedo_tex, uv).rgb * tint.rgb;
	col *= mix(shade_tint.rgb, vec3(1.0), COLOR.g);
	float steep = smoothstep(0.80, 0.58, wnorm.y);                        // ab etwa 40° Neigung Fels
	vec3 w = pow(abs(wnorm), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec3 rock = texture(rock_tex, wpos.zy / rock_size).rgb * w.x + texture(rock_tex, wpos.xz / rock_size).rgb * w.y + texture(rock_tex, wpos.xy / rock_size).rgb * w.z;
	col = mix(col, rock * rock_tint.rgb, steep);
	col = mix(col, col * wet_tint.rgb, COLOR.r);
	float net = texture(light_net, wpos.xz * 0.23 + vec2(TIME * 0.035, TIME * 0.02)).r * texture(light_net, wpos.xz * 0.31 - vec2(TIME * 0.03, -TIME * 0.025)).r;
	ALBEDO = col;
	EMISSION = col * net * net_strength * smoothstep(0.02, 0.25, COLOR.b);
	// Rippeln von oben aufgelegt und in der Welt verrechnet: das Netz hat keine Tangenten
	vec3 t = texture(normal_tex, uv).xyz * 2.0 - 1.0;
	vec3 n = normalize(wnorm + vec3(t.x, 0.0, t.y) * ripple_depth * (1.0 - steep));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ROUGHNESS = mix(0.95, 0.35, COLOR.r * (1.0 - steep));
	SPECULAR = 0.3;
	EMISSION += toon_rim(NORMAL, VIEW) * ALBEDO;
}
