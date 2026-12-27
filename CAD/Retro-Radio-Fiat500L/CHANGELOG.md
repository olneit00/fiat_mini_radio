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

## Basis-Entscheidung 26.12.2026: **FiatRadioNeu** ist das richtige Modell

Der Nutzer hat klargestellt: Das richtige Gehäuse ist **FiatRadioNeu** (aus dem Repo,
`CAD/fiat-radio.solidcraft`), nicht das ältere `Retro-Radio-Fiat500L.solidcraft` aus `C:\Data`.
`FiatRadioNeu` ist zusätzlich lokal abgelegt:
- `cad/FiatRadioNeu_v1_original.solidcraft` (md5 `8f2c8b5dc06bb6a3600e427c584d32c2`)
- `C:\Data\01_CAD\SolidCraft\Retro-Radio-Fiat500L_FiatRadioNeu_v1.solidcraft` (Kopie)

Maße `FiatRadioNeu` (SolidCraft `measure`, 26.12.2026):

| Körper | Maße | Lage |
|---|---|---|
| FrontPanel | 105 × 51 × 3 (+4 Pins bis Z 5) | Z −3…0, Pins bei (±42, ±16) |
| Housing | 95 × 43 × 80, Wand 2 | Z 0…80, **Innenraum 91 × 39 × 80**; Eckblöcke 7×7×3 bei Z 0…3 und 77…80 (|X| 38,5…45,5, |Y| 12,5…19,5) mit 3,2-mm-Löchern |
| RearPanel | 95 × 43 × 2 (+4 Pins bis Z 75) | Z 80…83 |
| Front_Chromrahmen | 105 × 51 | Z −4,5…−3 |
| Drehknopf | ⌀25 × 16 | Z −19…−3, Achse X = −37, Y = 0 (nur links instanziiert) |
| Chromring | ⌀27 | Z −20,2…−19 |
| Test_010/020/030 | ⌀10 | Probedrucke (nicht Teil des Radios) |

Parameter: Front 105 × 51 × 3 (PR 5), Kammer 95 × 43 × 80 (Wand 2), Fenster **35 × 31,2** (Displaybezug:
Modul 39,22 × 27,78 quer / aktiv 23,4 × 23,4), Knopflöcher **⌀7 bei X = ±37** (KS 74), Knopf ⌀25 × 16,
Schaft ⌀6 / Flachung 4,5 / Einstecktiefe 10, Gewindeeinsatz ⌀4,2, Schraube M3, Montagespiel 0,25.

### Passt die Hauptplatine v03 (70 × 70) in die 80 mm?

**Ja – wenn sie unter den Encodern durchgeschoben wird.** Innen 91 × 39 × 80:
- X: 70 in 91 → 10,5 mm je Seite (Platine bei X ±35; Eckblöcke erst ab |X| 38,5 → kein Konflikt)
- Y: 39 hoch; Platine auf 3 mm Abstandshaltern (Y −16,5…−14,9), DevKit-Stapel 13,5 mm → Oberkante ≈ −1,4 → oben ~21 mm frei
- Z: 80; Platine z. B. **Z 8…78** (2 mm Luft zur Rückwand). Die 8 mm davor reichen für das Displaymodul
  hinter dem Fenster (Einbautiefe ~5–7 mm). Die Encoder (Körper bei Y ±6, Z 2…8,5) und die
  Adapterplatinen (vertikal, Unterkante Y ≈ −12…−14) liegen **über** der Platine (deren Oberkante −14,9)
  → sie dürfen in Z mit der Platine überlappen. Darum sind die 80 mm ausreichend.

Beim Einbau zu beachten:
1. **Encoder-Adapter Rev 2**: der 30 × 30-Entwurf passt in X (−14…+16 bzw. 14,5…44,5 bei ±37) und Y,
   aber der JST-Stecker zeigt dann nach oben/unten (Stecker ~12 mm → Wand). Rev 2: schmaler, Encoder
   ~12 mm vom unteren Platinenrand, J1 zur Gehäusemitte (X).
2. **Vordere Montageschrauben** (Löcher bei v = 4 → Z ≈ 12) nur von unten in Gewindeeinsätze der
   Trägerplatte, nicht von oben – sonst Kopf (Ø5,5, 2 mm hoch, Y ≈ −12,9) an der Adapterplatine (Y −12…+19).
3. **Displayfenster 35 × 31,2** passt nicht ganz zum 1,3"-Modul (quer 39,22 × 27,78): Breite ok (35 < 39,22),
   Höhe 3,4 mm zu groß (31,2 > 27,78). Vorschlag: 24,6 × 24,6 (aktive Fläche + 0,6) oder 35 × 24,6.
4. **Trägerplatte**: 4 × M3-Löcher der Platine (Lochbild 62 × 62, 4 mm von den Ecken) → Platte mit 4 Stehbolzen,
   sitzt auf dem Gehäuseboden (Y −19,5), Z 6…79, X ±44; Platine Z 8…78.
5. Rückdeckel mit ⌀12-Kabeldurchführung vorhanden; kein Ausschnitt für USB-C im Deckel → USB-Kabel
   nach innen führen oder Deckelausschnitt ergänzen.

## Trägerplatte für die Hauptplatine (v1, 26.12.2026)

Datei: `Traegerplatte_FiatRadioNeu_v1.solidcraft` (+ `.stl`) – im Repo `CAD/Traegerplatte/`, lokal in `cad/`
und `C:\Data\01_CAD\SolidCraft\`. Gebaut in SolidCraft (run_script), eine Body „Traegerplatte".
Maße: X ±45,2 · Y −19,5…−14,5 · Z 0,4…79,6 (90,4 × 5,0 × 79,2 mm), Volumen 17 954 mm³.

| Element | Maß | Position |
|---|---|---|
| Grundplatte | 90,4 × 2,5 × 79,2 | Y −19,5…−17,0 (liegt auf dem Gehäuseboden), Z 0,4…79,6 |
| 4 Eck-Aussparungen | 6,9 × 5,1 | X ±(38,3…45,2), Z 0,4…5,5 (vorn) und 74,5…79,6 (hinten) – Platz für die unteren Eckblöcke (7×7×3) + Panel-Pins |
| 4 Stehbolzen | ⌀8 × 2,5 | X ±31, Z 12 und 74 (= Lochbild 62 × 62 der Platine, 4 mm von den Ecken) |
| 4 Gewindelöcher | ⌀2,6 × 4,5 tief | mittig in den Bolzen, für M3 selbstschneidend (Plastikschrauben) |
| Platinenlage | Unterseite Y −14,5, Oberkante −12,9 | Z 8…78 (2 mm Luft zur Rückwand), X ±35 |

**Befestigung der Platte im Gehäuse – ohne Schrauben:** Die Platte liegt auf dem Boden und ist
*eingefangen*: in Z zwischen Frontplatte (Z 0) und Rückwand (Z 80) (Länge 79,2), in X zwischen den
Seitenwänden (90,4 in 91), in Y vom Boden. Die 4 Eck-Aussparungen übergreifen die unteren Eckblöcke +
Panel-Pins → keine Drehung/Verschiebung. Einlegen, dann Front- und Heckpanel montieren. Gegen Klappern:
zwei Tropfen Heißkleber oder Klebeband. (Die 4 Löcher in den Eckblöcken sind von den Panel-Pins belegt.)

**Druck:** flach liegend drucken (im Slicer um 90° kippen, Bolzen nach oben), 0,2 mm, 2 Wandlinien,
20–30 % Infill, PETG/PLA, keine Stützen (Bolzen 2,5 mm hoch, ⌀2,6-Löcher als Sacklöcher – ggf. mit 2,6-mm-Bohrer
nachbohren). K1C-Bauraum (220 × 220) passt.

**Zusammenbau:** Platine mit 4 × M3×8 (Pan Head) von oben auf die Bolzen schrauben (Löcher (4,4), (66,4),
(4,66), (66,66) in Platinenkoordinaten → X ±31, Z 12/74). Schraubenkopf-Oberkante Y −10,9 → die
Adapterplatine Rev 2 muss mit ihrer Unterkante ≥ 10,5 mm unter der Encoder-Achse bleiben.
Encoder-Achsen nach Nutzer-Vorgabe 3 mm weiter innen: X = ±34 (Abstand 68 mm).

## Display-Modul recherchiert (27.12.2026)

DONGKER 113960 = **LCDWiki MSP1541**: 1,54" IPS, ST7789, 240 × 240, 8-Pin SPI, **32,00 × 43,72 mm** PCB,
~4 mm dick. Daten + CAD in `display/` und im Repo `CAD/Display_MSP1541/`:
- Maßzeichnung `MSP1541-size.png`, Manual, Spec, Schaltplan (lcdwiki)
- CAD: **PartReel MSP1541** (CC-BY-4.0): `msp1541.kicad_mod`, `msp1541.kicad_sym`, `msp1541.step`
  (Fußnote: Footprint hat die Bohrungen X = ±13,86 → 2,14 mm vom Rand; Zeichnung sagt 2,5 mm)

| Merkmal | Wert |
|---|---|
| PCB | 32,00 × 43,72 × 1,6 mm |
| Befestigungslöcher | 4 × ⌀2,0 mm, Mittelpunkt 2,5 mm von links/rechts und 2,5 mm von oben (2,42 von unten) → Raster 27,0 × 38,8 mm |
| Pin-Reihe | 1,50 mm von oben; Pad 1 (GND) 7,11 mm von links; 2,54 mm Raster → Pads X = 7,11…24,89; ⌀1,7 / Loch ⌀1,0 |
| Pinfolge | 1 GND · 2 VCC 3,3 V · 3 SCL · 4 SDA · 5 RES · 6 DC · 7 CS · 8 BLK (High = an) |
| LCD-Glas | 31,52 × 35,10 × 1,90 mm; Unterkante 5,24 mm über PCB-Unterkante |
| Aktive Fläche | 27,72 × 27,72 mm; 6,45 mm von der PCB-Oberkante; links/rechts 2,14 mm; Mitte 1,55 mm über PCB-Mitte |

**Passt nur quer ins FiatRadioNeu-Gehäuse** (hochkant 43,72 > 39 mm Innenhöhe). Fenster in der Front
sollte ≈ 28,0 × 28,0 mm sein (AA + 0,14) und auf die AA-Mitte zentriert (1,55 mm Versatz zur Platinenmitte).

## Encoder-Adapter v2 (27.12.2026)

Für FiatRadioNeu mit Encodern bei **X = ±34** (Nutzer: 3 mm weiter zur Mitte): `enc_adapter/v2/` +
Repo `layout/kicad/enc_adapter/v2/`. Platinengröße **22,0 × 29,0 mm**, EC11E-Schaft bei (11,0; 7,5),
JST-PH 4P (2,0 mm) zur Gehäusemitte, R/C 0603. Zwei Varianten (R/L, Stecker gespiegelt).
DRC: 0 Fehler / 0 unverbunden (beide). Gerber-Zips + 1:1-PDF dabei.

## FiatRadioNeu v2 (Frontplatte geändert, 27.12.2026)

Datei `FiatRadioNeu_v2.solidcraft` (Kopie von v1; v1 unverändert). Geändert in SolidCraft:
- `DW`/`DH` (Displayfenster) 35 × 31,2 → **28,4 × 28,4 mm** (AA 27,72 + 0,34 Rand je Seite), mittig
- Knopflöcher ⌀7: X = −37/+37 → **−34/+34** (Sketches KnobL/KnobR; Achsabstand 68 mm, wie vom Nutzer vorgegeben)
- alles andere wie v1 (105 × 51 × 3, Rippen vorn 18×, Eckenradius 5, 4 Pass-Stifte hinten bei ±42/±16)
- OFFEN: `Drehknopf`/`Chromring`/`DBore` (Einzelteile) stehen im v2-File noch bei X = −37 –
  ein Verschieben bricht die Kanten-Referenz der Rundung `KnobFront`; vor einem Gesamt-Export neu aufsetzen.

**Druck 27.12.2026 (K1C, PLA „JAYO PLA Meta @K1C"):** STL `FiatRadioNeu_v2_FrontPanel.stl`
(105 × 51 × 8, 33 784 Dreiecke). Slicer: 0,28 mm, 3 Wandlinien, 15 % Infill, 3 Deckschichten,
kein Brim, Brücke 80 mm/s, Layerzeit 4 s – **11,17 g / 22 min 50 s**, 29 Layer.
Ausrichtung: Vorderseite (mit Rippen) auf dem Bett, Stifte oben.
G-code `FiatRadioNeu_v2_Frontplatte_PLA.gcode` an Moonraker (192.168.178.50:4408, root=gcodes) → Druck gestartet.
