shader_type spatial;
// Rare-Wasser: kräftiges Türkis, sanfte Wellen, helle Schaumstreifen, am Rand durchsichtiger.
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_disabled;

uniform vec4 deep_color : source_color = vec4(0.12, 0.45, 0.75, 1.0);
uniform vec4 shallow_color : source_color = vec4(0.35, 0.8, 0.9, 1.0);
uniform vec4 foam_color : source_color = vec4(0.95, 1.0, 1.0, 1.0);
uniform sampler2D detail_tex : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float alpha : hint_range(0.0, 1.0) = 0.78;
uniform float wave_height = 0.08;
uniform float wave_speed = 1.2;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float w = sin(wpos.x * 0.7 + TIME * wave_speed) + sin(wpos.z * 0.9 + TIME * wave_speed * 1.3);
	VERTEX.y += w * wave_height;
	wpos.y += w * wave_height;
}

void fragment() {
	vec2 uv1 = wpos.xz * 0.12 + vec2(TIME * 0.03, TIME * 0.02);
	vec2 uv2 = wpos.xz * 0.2 - vec2(TIME * 0.025, -TIME * 0.035);
	float n = texture(detail_tex, uv1).r * texture(detail_tex, uv2).r;
	float foam = smoothstep(0.86, 0.92, n);
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	vec3 col = mix(shallow_color.rgb, deep_color.rgb, clamp(fres + (1.0 - n) * 0.3, 0.0, 1.0));
	ALBEDO = mix(col, foam_color.rgb, foam * 0.8);
	EMISSION = ALBEDO * 0.25;
	ROUGHNESS = 0.6;
	ALPHA = mix(alpha, 1.0, foam);
}
