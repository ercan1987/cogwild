shader_type spatial;
// Strahlenschein hinter einem Sammelobjekt: eine Scheibe, die immer zur Kamera zeigt, weich leuchtend mit langsam drehenden Strahlen.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0, 0.82, 0.30, 1.0);
uniform float strength : hint_range(0.0, 2.0) = 0.6;

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float g = smoothstep(1.0, 0.0, length(p));
	float rays = 0.5 + 0.5 * sin(atan(p.y, p.x) * 8.0 + TIME * 1.4);
	ALBEDO = tint.rgb;
	ALPHA = (g * g * 0.7 + g * rays * 0.3) * strength;
}
