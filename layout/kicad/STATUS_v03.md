# PipER32 Trägerplatine v03 – geroutet, DRC-geprüft (22.12.2026)

**Datei:** [`fiat_mini_radio_carrier_v03_routed.kicad_pcb`](fiat_mini_radio_carrier_v03_routed.kicad_pcb)
**Fertigungsdaten:** [`gerber_v03/`](gerber_v03/) bzw. `piper32_v03_gerber_fuer_jlcpcb.zip`
**DRC-Bericht:** [`drc_v03_report.txt`](drc_v03_report.txt)
**Routing-Werkzeuge:** [`tools/gen_skeleton.py`](tools/gen_skeleton.py), [`tools/route_board.py`](tools/route_board.py) (KiCad-10-pcbnew-Python)

## Ergebnis

| Prüfung (KiCad 10.0.9, `kicad-cli pcb drc`) | Ergebnis |
|---|---|
| Fehler (DRC errors) | **0** |
| Unverbundene Netze / Pads | **0** |
| Warnungen | 10 × `lib_footprint_issues` (Footprints sind eingebettet; nur Info, dass die Bibliothek in der lokalen KiCad-Konfiguration fehlt) |
| Boardgröße | 70 × 70 mm, 2 Lagen, 1,6 mm |
| Bohrungen | 66 × ⌀1,0 mm PTH (alle Steck-/Lötpads), 15 × Via ⌀0,4/0,8 mm, 4 × ⌀3,2 mm NPTH (M3) |
| Leiterbahnen | 0,25 mm Signal (18 Netze), 0,4 mm 3V3, Clearance 0,2 mm, Kupfer 0,5 mm vom Rand |
| Masse | GND-Zone auf **F.Cu und B.Cu** (gefüllt), Thermals, J2.1 (GND-Ecke) massiv angebunden |
| Gesamtlänge Routing | ca. 860 mm |

## Was gegenüber v01/v02 repariert wurde

v02 war ein algorithmischer Routing-Entwurf ohne DRC-Lauf. Der damalige Agent hatte **kein KiCad** zur Verfügung;
seine GitHub-Action (Ubuntu/KiCad-9-PPA) lief zwar durch, aber DRC-Ergebnisse/Artefakte waren nicht abrufbar
(kein Login) und der Stand war nie fertig geprüft. Ein Lauf mit KiCad 10 auf die v02-Datei ergab:

* 7× Kurzschluss (`shorting_items`), 2× Clearance-Fehler, 7× Lötstoppbrücke, 6× Lochabstand, 1× `starved_thermal`
* 4× unverbundene GND-Pads

Die v03 wurde deshalb **neu aufgebaut**: Platzierung und Netzliste aus v02 übernommen, alle 725 Altsegmente
gelöscht und mit einem eigenen 2-Lagen-Maze-Router (0,1 mm Raster, echte Clearance-Prüfung, Vias 0,8/0,4 mm)
sauber neu geroutet, danach GND-Zonen mit KiCad gefüllt und DRC geprüft.

Weitere Änderungen:

* **Board 70 × 70 mm** (README-Zielmaß); Montagebohrungen 4 mm von den Ecken: (4,4), (66,4), (4,66), (66,66).
* **J5 zurück an den linken Rand** (4,5 mm; y = 34…44,5 mm), Reihenfolge **A / B / SW / GND** → GPIO39 / GPIO40 / GPIO41 / GND.
  (v02 hatte J5 als Routing-Notlösung in die Mitte bei (40, 22) gelegt.)
* **Alle Steck-/Lötpads mit ⌀1,0-mm-Bohrung** (statt 0,9) für 0,64-mm-Quadratstifte.
* Beschriftungen 0,8 mm (DRC-Textminimimum), Pin-1-/Pin-22-Markierungen an J1/J2, Board-Text.
* Footprint-Referenzen der Montagebohrungen auf F.Fab (kein Silkscreen-Überstand an der Kante).

## Netzliste der Trägerplatine (＝ bestückte Pads, aus der Datei ausgelesen)

| Netz | Pads |
|---|---|
| 3V3 | J1.1, J1.2, J3.1 (DAC VIN), J6.1 (VCC), J6.8 (BLK) |
| GND | J1.22, J2.1, J2.21, J2.22, J3.2, J3.6 (SCK), J4.4, J5.4, J6.2 — über Massezone |
| GPIO4 | J1.4 → J3.5 (BCK) |
| GPIO5 | J1.5 → J3.4 (DIN) |
| GPIO6 | J1.6 → J3.3 (LCK) |
| GPIO7 | J1.7 → J4.3 (Enc1 SW) |
| GPIO47 | J2.17 → J4.1 (Enc1 A) |
| GPIO21 | J2.18 → J4.2 (Enc1 B) |
| GPIO39 | J2.9 → J5.1 (Enc2 A) |
| GPIO40 | J2.8 → J5.2 (Enc2 B) |
| GPIO41 | J2.7 → J5.3 (Enc2 SW) |
| GPIO18 | J1.11 → J6.3 (SCLK) |
| GPIO14 | J1.20 → J6.4 (MOSI) |
| GPIO17 | J1.10 → J6.5 (CS) |
| GPIO16 | J1.9 → J6.6 (DC) |
| GPIO15 | J1.8 → J6.7 (RST) |

Alle übrigen ESP32-Pads (RST, TX, RX, GPIO0–3, 8–13, 19, 20, 35–38, 42, 45, 46, 48, 5V) bleiben frei.
`SPI2.begin(18, -1, 14, -1)` aus `firmware/src/core/display.cpp` bestätigt SCLK=GPIO18, MOSI=GPIO14.

## J1/J2-Pinbelegung

Die Pad-Zuordnung entspricht der offiziellen **ESP32-S3-DevKitC-1**-Beschriftung (Espressif User Guide, Tabelle „Header J1/J3“):

* J1 (links, oben → unten): 3V3, 3V3, RST, GPIO4, 5, 6, 7, 15, 16, 17, 18, 8, 3, 46, 9, 10, 11, 12, 13, 14, 5V, GND
* J2 (rechts, oben → unten): GND, TX, RX, GPIO1, 2, 42, 41, 40, 39, 38, 37, 36, 35, 0, 45, 48, 47, 21, 20, 19, GND, GND
* Pin 1 jeweils oben (Antennenseite), Pin 22 unten am USB-C-Ende („USB-C END“ auf dem Silkscreen).

Reihenabstand 24,5 mm (Nutzer-Messung), Pitch 2,54 mm.

## Vor dem Bestellen / Löten prüfen (nicht per Software lösbar)

1. **1:1-Ausdruck** (`piper32_v03_1to1_check.pdf`, 100 % Skalierung) oder direkt das gerenderte Bild ansehen:
   Lochbild des HW-678/DevKitC-1 gegen die Sockelreihen J1/J2 legen — besonders Reihenabstand 24,5 mm und die
   Lage von Pin 1 (Antennenseite).
2. **DAC-Modul** (PCM5100/5102A-Breakout, ca. 17,3 × 31,6 mm): Steckrichtung und Überstand der 3,5-mm-Klinkenbuchse prüfen.
   J3 liegt bei x = 43…55,7 mm, y = 10 mm; das Modul ragt voraussichtlich nach unten (in +y) über die Platine.
   Pinfolge J3 von links: VIN, GND, LCK, DIN, BCK, SCK.
3. **VIN des DAC-Moduls** ist auf 3V3 gelegt (wie in der bisherigen Verdrahtung). Falls das Modul 5 V verlangt,
   müsste J3.1 auf J1.21 (5V-Pin des DevKits) umgelegt werden — dann ist eine Brücke auf der Platinenrückseite nötig.
4. **Display J6**: 1 VCC(3V3), 2 GND, 3 SCL/SCLK(GPIO18), 4 SDA/MOSI(GPIO14), 5 CS(17), 6 DC(16), 7 RST(15), 8 BLK(3V3).
   BLK direkt auf 3V3 (Modul ohne eigenen Treiber); bei Modulen mit Treiber-Transistor ist das ebenfalls ok.
5. **Antenne:** Die GND-Zonen liegen vollflächig unter dem DevKit (auch unter der Antenne). Für Reichweiten-Tests ok,
   bei Bedarf Antennenbereich später aussparen.
6. **Bestückung:** 2 × 22-polige Buchsenleiste (2,54 mm, als zwei einzelne 1×22-Streifen, damit der 24,5-mm-Reihenabstand passt),
   1 × 6-polige Buchsenleiste (2,54 mm), 16 Lötpads für Kabel (Encoder 1/2, Display) — sonst nichts.

## Bestellangaben (z. B. JLCPCB)

* 2 Lagen, 70 × 70 mm, Dicke 1,6 mm, FR-4
* Kupfer 1 oz, Oberfläche HASL (bleifrei)
* Min. Leiterbahn/Abstand 0,25 / 0,2 mm — JLCPCB-Standard (0,127 mm) deutlich unterschritten
* Via 0,4 mm Bohrer / 0,8 mm Pad (Standard); PTH ⌀1,0 mm; NPTH ⌀3,2 mm
* 1 Design, 5 Stück (Mindestmenge), Silkscreen weiß beidseitig
* Datei: `piper32_v03_gerber_fuer_jlcpcb.zip` (enthält .gtl/.gbl/.gts/.gbs/.gto/.gbo/.gm1/.drl/.gbrjob)

## DRC-Befehle (reproduzierbar)

```sh
# KiCad 10 (z. B. C:\Users\Oli\AppData\Local\Programs\KiCad\10.0\bin)
python tools/gen_skeleton.py layout/kicad/fiat_mini_radio_carrier_v02_encoder_near_esp_DRAFT.kicad_pcb /tmp/skel.kicad_pcb
python tools/route_board.py /tmp/skel.kicad_pcb /tmp/routed.kicad_pcb
kicad-cli pcb drc /tmp/routed.kicad_pcb
```
