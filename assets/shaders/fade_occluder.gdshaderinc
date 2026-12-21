// Gemeinsamer Ausblend-Effekt für Objekte zwischen Kamera und Rusty.
// Raster-Ausblenden (Dithering) statt echter Transparenz: keine Sortierfehler, läuft in WebGL 2.
// Wird über den Per-Instanz-Wert "fade" (0 = sichtbar, 1 = weg) gesteuert.
instance uniform float fade : hint_range(0.0, 1.0) = 0.0;

void fade_occluder_discard(vec2 frag_coord) {
	if (fade <= 0.0) {
		return;
	}
	float noise = fract(52.9829189 * fract(dot(floor(frag_coord), vec2(0.06711056, 0.00583715))));
	if (noise < fade) {
		discard;
	}
}
