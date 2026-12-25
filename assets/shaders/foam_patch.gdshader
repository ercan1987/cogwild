shader_type spatial;
// Schaumteppich auf dem Wasser: unregelmäßige weiße Scheibe mit blauem Rand, die sich beim Verblassen in Flecken auflöst.
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 rim : source_color = vec4(0.42, 0.78, 0.95, 1.0);
uniform float fade : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float outline = 0.80 + 0.09 * sin(a * 7.0) + 0.05 * sin(a * 13.0 + 2.0);
	float disc = 1.0 - smoothstep(outline - 0.05, outline, r);
	float cells = 0.5 + 0.5 * sin(p.x * 11.0 + sin(p.y * 7.0) * 1.5) * sin(p.y * 11.0 + sin(p.x * 6.0) * 1.5);
	float gone = 1.0 - fade;
	float holes = smoothstep(gone, gone + 0.22, cells * 0.75 + 0.25 * (1.0 - r));
	float edge = smoothstep(outline - 0.22, outline - 0.05, r);
	ALBEDO = mix(tint.rgb, rim.rgb, edge * 0.7);
	ALPHA = disc * holes * tint.a * smoothstep(0.0, 0.15, fade);
}
