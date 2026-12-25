shader_type spatial;
// Ring auf dem Wasser, der sich ausbreitet und verblasst (Platschen, Bugwelle beim Schwimmen). Das Netz ist eine flache Scheibe;
// Größe und "fade" steuert ein Tween.
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0);
uniform float fade : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	float r = length(UV * 2.0 - 1.0);
	float outer = smoothstep(0.66, 0.82, r) * smoothstep(1.0, 0.88, r);
	float inner = smoothstep(0.30, 0.44, r) * smoothstep(0.58, 0.48, r) * 0.45;
	ALBEDO = tint.rgb;
	ALPHA = (outer + inner) * fade * tint.a;
}
