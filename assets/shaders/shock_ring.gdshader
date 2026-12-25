shader_type spatial;
// Druckwelle am Boden: breiter heller Ring mit dunklem Saum, damit er auf hellem Sand wie auf dunklem Fels zu sehen ist.
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 edge : source_color = vec4(0.36, 0.24, 0.13, 0.6);
uniform float fade : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	float r = length(UV * 2.0 - 1.0);
	float band = smoothstep(0.64, 0.74, r) * (1.0 - smoothstep(0.90, 0.98, r));
	float seam = smoothstep(0.54, 0.64, r) * (1.0 - smoothstep(0.96, 1.0, r));
	ALBEDO = mix(edge.rgb, tint.rgb, band);
	ALPHA = max(band * tint.a, (seam - band) * edge.a) * fade;
}
