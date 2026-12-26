# PipER32 – Encoder-Adapterplatine v1

Eine kleine Zusatzplatine **pro Drehencoder** (Alps EC11E mit Drucktaster): der Encoder wird direkt
auf diese Platine gelötet, die Platine per 4-adrigem Kabel mit **JST-XH**-Stecker an die
Lötaugen **J4** (Encoder 1) bzw. **J5** (Encoder 2) der PipER32-Trägerplatine gesteckt.
Damit ist der Encoder steckbar statt „fliegend“ verdrahtet und hat gleich RC-Entprellung.

| Datei | Inhalt |
|---|---|
| `enc_adapter.kicad_pcb` | KiCad-10-Projekt (30 × 30 mm, 2 Lagen, 1,6 mm) |
| `enc_adapter_gerber.zip` | Gerber + Excellon zum Bestellen (bei JLCPCB als 2-Lagen-Board, 5 Stück ≈ $2 + Versand) |
| `enc_adapter_1to1.pdf` | 1:1-Ausdruck (100 %) zur Kontrolle des Encoder-Footprints vor dem Bestellen/Löten |
| `render_top.png`, `render_bottom.png` | 3D-Ansichten |
| `gerber/` | Einzeldateien der Gerber |
| `build_enc_adapter.py` | Generator-Skript (pcbnew-Python, KiCad 10) – Layout + Routing + Zonen reproduzierbar |

## Schaltung (pro Kanal)

```
EC11E:  A ── R1 1k ──┬── J1.1  (A)
                    C1 10nF
                   GND
        B ── R2 1k ──┬── J1.2  (B)
                    C2 10nF
                   GND
       S1 ── R3 1k ──┬── J1.3  (SW)
                    C3 10nF
                   GND
   C, S2, Montage-Laschen (MP) ── GND ── J1.4 (GND)
```

* **R1–R3 = 1 kΩ** Serienwiderstand (Schutz + bildet mit C den Tiefpass)
* **C1–C3 = 10 nF** gegen GND (RC-Filter, ca. 16 kHz; bei Bedarf 1–100 nF)
* **Kabel:** 4 Adern, keine Versorgung nötig – die ESP32-**internen Pull-ups** sind in der Firmware aktiv
  (`ENC_INTERNALPULLUP`/`ENC2_INTERNALPULLUP = true`). Deshalb 4-polig statt 5-polig.
  (Auf der Platinenrückseite steht als Merkhilfe „+3V3 n/a – MCU pull-ups“.)
* **J1 = JST-XH 4P**, rechtwinklig (S4B-XH-A), Raster 2,5 mm; Kabel tritt an der rechten Kante aus.

## Anschluss an die Trägerplatine (J4 / J5)

| J1 (Adapter) | Signal | Trägerplatine J4 (Encoder 1) | Trägerplatine J5 (Encoder 2) |
|---|---|---|---|
| 1 | A  | Pad 1 → GPIO47 | Pad 1 → GPIO39 |
| 2 | B  | Pad 2 → GPIO21 | Pad 2 → GPIO40 |
| 3 | SW | Pad 3 → GPIO7  | Pad 3 → GPIO41 |
| 4 | GND| Pad 4 → GND   | Pad 4 → GND |

Die Pin-Nummern sind auf der **Unterseite** der Adapterplatine aufgedruckt (A / B / SW / GND, „1“ am
Rechteck-Pad) – sie sind also auch dann lesbar, wenn der Stecker eingesteckt ist.
Ader 1:1 durchverbinden (1→1, 2→2, 3→3, 4→4).

## Bestückung

| Ref | Wert | Footprint |
|---|---|---|
| ENC1 | Alps EC11E mit Schalter (oder kompatibler EC11, 5 Pins: A/C/B + 2 Taster, 2,5-mm-Raster, 2 Montagelaschen) | `RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm` |
| R1–R3 | 1 kΩ | 0603 |
| C1–C3 | 10 nF | 0603 |
| J1 | JST-XH 4P, rechtwinklig | `JST_XH_S4B-XH-A_1x04_P2.50mm_Horizontal` |

Alle Bauteile sind bedrahtet bzw. 0603 – von Hand lötbar. Der Encoder wird auf die Oberseite gelötet
(Achse senkrecht), die Montagelaschen (MP) sind mit GND verbunden. Zusätzliches Kabel nötig:
**JST-XH-4P-Buchse mit 4-adrigem Kabel** (oder Buchse + Litze AWG26–28).
Die Platine wird vom Encoder selbst gehalten (Gewindehülse + Mutter durch die Frontplatte).

## Mechanik / Prüfen

* **1:1-Ausdruck** (`enc_adapter_1to1.pdf`, 100 % drucken): die 3 Drehgeber-Pins müssen auf 2,5 mm Raster
  liegen (Reihe links, Pin 1 = Rechteck-Pad = A), die 2 Taster-Pins auf der rechten Seite bei 14,5 mm
  Abstand zur Pin-Reihe, die beiden Montagelaschen (2,8-mm-Bohrungen) 7,5 mm rechts der Pin-Reihe.
  Nicht jeder „EC11“-Klon hat dieses Alps-Maß – vorher mit dem eigenen Encoder vergleichen.
* Encoder-Pinreihenfolge ist A–C–B (Alps-Norm). Bei vertauschter Drehrichtung A und B tauschen oder in
  der Firmware invertieren.
* Platinengröße 30 × 30 mm; J1 öffnet nach rechts, der Stecker ragt über die rechte Kante hinaus.

## Prüfstatus

* KiCad 10 DRC: **0 Fehler, 0 unverbundene Elemente**, 0 Warnungen (26.12.2026)
* Netzliste aus der Datei ausgelesen und gegen die Tabelle oben geprüft
* 3 Vias (0,8/0,4 mm), 41 Leiterbahnsegmente (0,25 mm), GND-Zone auf F- und B.Cu, 0,2 mm Clearance
