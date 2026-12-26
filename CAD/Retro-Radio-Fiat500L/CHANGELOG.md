# CAD – Retro-Radio-Fiat500L – Versionshistorie

Basis: `Retro-Radio-Fiat500L.solidcraft` (SolidCraft, Format solidcraft/34), Original vom 24.10.2026,
Quelle `C:\Data\01_CAD\SolidCraft\Retro-Radio-Fiat500L.solidcraft` (unverändert übernommen).

**Regel:** Die Quelldatei des Nutzers wird nie überschrieben. Jede Änderung bekommt eine neue
Versionsdatei (`_v2`, `_v3`, …) und einen Eintrag hier. Die jeweils aktuelle Datei liegt zusätzlich
im GitHub-Repo unter `CAD/Retro-Radio-Fiat500L/`.

| Version | Datei | Datum | md5 | Änderung |
|---|---|---|---|---|
| v1 | `Retro-Radio-Fiat500L_v1_original.solidcraft` | 24.10.2026 (Original) | `15d9f016559e26b58f91c08fc45f94d8` | Unveränderter Ausgangsstand des Nutzers |

## v1 – Bestand (gemessen mit SolidCraft, 26.12.2026)

Körper (Bounding-Boxes aus `measure`):

| Körper | X | Y | Z | Anmerkung |
|---|---|---|---|---|
| FrontPanel | −62,5 … 62,5 (125) | −24 … 24 (48) | 0 … 3 | Display-Ausschnitt 54 × 27 mittig; 2 Knopf-Löcher ⌀27 (r 13,5) bei X = ±49, Y = 0; Rippen 2,5 mm / 0,6 tief |
| OuterTrim | 125 × 48 | | 0 … 3 | Rahmen (2 mm) |
| DisplayBezel | 58 × 31 | | 0 … 3 | Rahmen um das Displayfenster (2 mm) |
| MainHousing | −45 … 45 (90) | −19 … 19 (38) | 3 … 48 (45) | Wand 2 mm, vorn geschlossen (Wand 3 … 5), hinten offen; Innenraum **86 × 34 × 43** (Z 5 … 48) |
| RearCover | 90 × 38 | | 48 … 50 | ⌀12-Kabeldurchführung mittig (X 0, Y 0) |
| ElectronicsTray | 85,75 × 33,75 | | 8 … 10 | Platte 5 mm hinter der Front, 2 mm dick, 0,25 mm Spiel |
| BracketLeft / Right | 5 × 2 | | −28 … −3 | **vor** der Frontplatte (Z negativ) |
| KnobLeft / Right | ⌀27 | | 3 … 16 | Schaftloch ⌀6; **innerhalb** des Gehäuses (Z positiv) |

Parameter: front 125 × 48 × 3, body 90 × 38 × 45, wall 2, display_visible 54 × 27,
display_module 60 × 35 × 8, knob ⌀27 × 13, knob_axis_spacing 98, encoder_shaft ⌀6,
rib_pitch 2,5, rib_depth 0,6, trim 2, screw 3, insert 4,2, clearance 0,25.

## Offene Punkte für v2 (geprüft gegen Hauptplatine v03, 70 × 70 mm)

1. **Tiefe:** Innenraum 43 mm → Platine (70) + Frontzone (≈10: Displaymodul, Encoder + Adapter) braucht ≈80 mm.
   → `body_depth` 45 → **82** (Innen 80).
2. **Frontwand:** Die 2-mm-Wand des Gehäuses bei Z 3 … 5 sitzt hinter dem Display-Ausschnitt und verdeckt ihn
   → Ausschnitt durch das Gehäuse führen (oder Wand dort entfernen).
3. **Knopf-Löcher:** ⌀27 (für die großen Knöpfe) → Encoder-Hülse M7 braucht ≈ ⌀7,5; der ⌀27-Knopf wird auf den
   6-mm-Schaft gesteckt und liegt **vor** der Front (Z −13 … 0), nicht dahinter.
4. **Brackets:** liegen bei Z −28 … −3 (vor der Front) → nach innen (Z ≥ 5).
5. **Display:** Fenster 54 × 27 (Original) bzw. 35 × 31,2 (im „FiatRadioNeu“ im Repo). Die Firmware ist auf
   ST7789 240 × 240 eingestellt → Klärung, welches Modul verwendet wird.
6. **Encoder-Adapter:** 30 × 30 mm passt bei Schaftabstand 98 mm (±49) nicht in das 86 mm breite Gehäuse
   (Adapter würde bis X = 56,5 ragen) → Adapterplatine Rev 2 (Encoder mittiger, Stecker zur Mitte) nötig.
7. **Hauptplatinen-Befestigung:** 4 × M3-Löcher (3,2 mm NPTH) bei (4,4),(66,4),(4,66),(66,66) = Lochbild
   62 × 62 mm → Trägerplatte (oder ElectronicsTray entsprechend) mit 4 Stehbolzen.

## Zusatz-Befunde (26.12.2026)

**Display (aus dem Repo, `firmware/README.md`, `firmware/CHANGES.md`, `myoptions.h`):**
1,3" ST7789, 240 × 240, SPI2 (SCK 18 / MOSI 14), ROTATE_90 (quer), BLK an 3V3.
Modul-Außenmaß laut Datenblatt (MSP1308 / DM-TFT13-377): **27,78 × 39,22 mm** (hochkant),
quer also 39,22 × 27,78 mm; aktive Fläche 23,4 × 23,4 mm. Die Parameter `DPW`/`DPH` im
Repo-CAD (`fiat-radio.solidcraft`) sind genau diese 27,78 / 39,22 mm.
→ Das v1-Fenster **54 × 27** ist für dieses Modul zu breit (Fensterbreite 54 vs. Modul 39,2 / aktiv 23,4).

**Interferenz-Analyse v1 (`inspect.interference`, gegen \*):** 6 Überschneidungen, davon unbeabsichtigt:
- `MainHousing` ∩ `KnobLeft` / `KnobRight`: je 911 mm³, X −45…−35,5 bzw. 35,5…45, Z 3…16
  (Knöpfe durchdringen die 2-mm-Frontwand und die Seitenwand des Gehäuses)
- `KnobLeft` / `KnobRight` ∩ `ElectronicsTray`: je 254 mm³ (Tray bei Z 8…10 läuft durch die Knöpfe)
- (gewollt/dekorativ: `FrontPanel` ∩ `OuterTrim` 1803 mm³, `FrontPanel` ∩ `DisplayBezel` 971 mm³)

**Folgen für den Z-Stapel bei unveränderten Knöpfen (Z 3…16, ⌀27 in den Panel-Löchern):**
Encoder-Schaft (6 mm, 20 mm ab Stirnfläche) in der Knopf-Bohrung → Encoder-Stirnfläche bei Z ≈ 20,
Gehäuse 20…26,5, Lötstifte bis 30, Adapterplatine 30…31,6, Hauptplatine ab Z ≈ 32,5 → **body_depth ≈ 104**
(Innen 102). Encoderkörper (X 43,15…54,85) läuft in die Seitenwand (43…45) → Gehäuse schmaler
(body_width 90 → 86) oder Wand-Aussparung; Adapterplatine muss als Rev 2 in den Panel-Überhang
(|X| 45…62,5, also ≤ 17 mm breit).
