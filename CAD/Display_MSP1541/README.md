# Display-Modul 1,54" IPS ST7789 240x240 (8-Pin) – DONGKER 113960 = LCDWiki MSP1541

Recherche 27.12.2026. Quelle: lcdwiki.com/1.54inch_IPS_Module (Maßzeichnung MSP1541-size.png,
User Manual, TFT1541-Spec) + PartReel (KiCad-Footprint, STEP).

## Mechanik (PCB, Draufsicht, Ursprung unten links, X nach rechts, Y nach oben)

| Merkmal | Wert |
|---|---|
| Platinengröße | **32,00 × 43,72 mm** (B × H), 1,6 mm FR4; Ecke oben links 45° angefast (~1,5 mm) |
| Gesamtdicke | ca. **4 mm** (PCB 1,6 + LCD 1,9 + FPC) |
| LCD-Glas | 31,52 × 35,10 mm, 1,90 mm dick; Glas-Unterkante **5,24 mm** über Platinenunterkante (links 0,24 mm) |
| Aktive Fläche (AA) | **27,72 × 27,72 mm**; X 2,14 … 29,86 (mittig); **6,45 mm von der Oberkante** → 6,45 … 34,17 von oben (9,55 … 37,27 von unten) |
| AA-Mitte | X = 16,00; Y = 20,31 von oben = 23,41 von unten → **1,55 mm über** der Platinenmitte (21,86 von unten) |
| Buchsenleiste | 8 × 2,54 mm Raster, Reihe **1,50 mm** von der Platinenkante oben; Pad 1 (GND) **7,11 mm** von links → Pads bei X = 7,11 + 2,54·k (k=0…7), Y = 42,22; Bohrlöcher ⌀1,0, Pad ⌀1,7 |
| Pinfolge | 1 GND · 2 VCC (3,3 V) · 3 SCL · 4 SDA (MOSI) · 5 RES · 6 DC · 7 CS · 8 BLK (High = Licht an) |
| Befestigungslöcher | **4 × ⌀2,0 mm** (R 1,0), Mittelpunkt **2,5 mm** von links/rechts und 2,5 mm von oben bzw. 2,42 mm von unten → Raster **27,0 × 38,8 mm** |
| Steckrichtung | Pins zeigen aus der Platinenebene nach hinten (THT-Leiste) |

Hinweis: Der PartReel-Footprint (`msp1541.kicad_mod`) hat die Löcher bei X = ±13,86 (2,14 mm vom Rand) –
das weicht von der Maßzeichnung ab (Pixelmessung: 2,5 mm). Für eigene Footprints X auf 2,5 mm korrigieren.

## Passung zum FiatRadioNeu-Gehäuse

- Innenraum 91 × 39 × 80 → das Modul **hochkant (43,72 hoch) passt nicht** (39 mm), nur **quer**
  (43,72 breit × 32 hoch) → Rippen/FPC-Seite links oder rechts, Pins seitlich.
- Displayfenster FiatRadioNeu (35 × 31,2) passt nicht zur AA (27,72 × 27,72) → Vorschlag **28,0 × 28,0**
  (AA + 0,14 mm Rand) oder 27,4 × 27,4; Fenstermitte = AA-Mitte, also 1,55 mm versetzt zur Platinenmitte.
