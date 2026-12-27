# Encoder-Adapterplatine v2 (je eine R und L)

Für das **FiatRadioNeu**-Gehäuse: Encoder sitzt klassisch an der Frontplatte (⌀7-Loch, M7-Mutter),
Knopf ⌀25 davor. Adapterplatine hinter der Frontplatte, Achsen bei **X = ±34** (Abstand 68 mm).

- Platinengröße **22,0 × 29,0 mm** (v1 war 30 × 30 und passte nicht mehr in den Panel-Überhang)
- EC11E, Schaft bei Platinenkoordinaten (11,0; 7,5) → Achse in Weltkoordinaten X = ±34, Y = 0
- R 1k (3×, 0603) + C 10n (3×, 0603), JST-PH 4P (2,0 mm) statt JST-XH 2,5 mm (kleiner)
- Steckeröffnung zeigt zur Gehäusemitte (−X bei R, +X bei L); Pinfolge 1 A · 2 B · 3 SW · 4 GND
- Platine liegt in Welt: X 23…45 (R) bzw. −45…−23 (L), Y −10…+19, Z ≈ 9,5…11 (hinter der Frontplatte)
- R und L sind nicht identisch (Stecker gespiegelt) → beim Bestellen je eine bestellen (oder 2× wenn du 2 Radios baust)
- DRC (kicad-cli, severity error): **0 Fehler, 0 unverbunden** (R und L)
- Gerber: `enc_adapter_v2_R_gerber.zip`, `enc_adapter_v2_L_gerber.zip` (2 Lagen, 1,6 mm)
- Generator: `build_enc_adapter_v2.py <out.kicad_pcb> R|L`

Befestigung: nur über den Encoder (Lötbeinchen) – die Platine hängt an der Encoder-Rückseite im
Gehäuse (kein Schraubloch nötig, 5 g). Alternativ doppelseitiges Klebeband an die Frontplattenrückseite.
