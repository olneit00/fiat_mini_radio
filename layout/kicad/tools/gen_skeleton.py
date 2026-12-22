#!/usr/bin/env python3
"""Build the PipER32 carrier board skeleton (placement + nets, no tracks) from
the legacy v02 draft file.

Usage: python gen_skeleton.py fiat_mini_radio_carrier_v02_encoder_near_esp_DRAFT.kicad_pcb out_skel.kicad_pcb

Changes vs v02:
  * all auto-routed tracks removed (routed later by route_board.py)
  * board outline 70 x 70 mm (README target), mounting holes 4 mm from corners
  * J5 (encoder 2 solder pads) back to its intended left-edge position (4.5, 34)
    with pin order A / B / SW / GND
  * all connector holes 1.0 mm (0.64 mm square header pins)
  * silkscreen pin labels 0.8 mm (KiCad DRC text-height minimum)
  * pin-1 / pin-22 markers, board label
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

# 1. drop all tracks / vias
s = '\n'.join(l for l in s.split('\n') if not l.strip().startswith('(segment '))

# 2. outline 70 x 70
s = s.replace('(gr_rect (start 0 0) (end 70 65) (stroke (width 0.05)',
              '(gr_rect (start 0 0) (end 70 70) (stroke (width 0.1)')

# 3. drop draft marker text
s = re.sub(r'\n  \(gr_text "DRAFT[^\n]*\n', '\n', s)

# 4. mounting holes to the corners of the 70 x 70 outline, references to F.Fab
s = s.replace('(at 4 61) (uuid "a1000000-0000-4000-8000-000000000003")',
              '(at 4 66) (uuid "a1000000-0000-4000-8000-000000000003")')
s = s.replace('(at 66 61) (uuid "a1000000-0000-4000-8000-000000000004")',
              '(at 66 66) (uuid "a1000000-0000-4000-8000-000000000004")')
s = re.sub(r'(\(property "Reference" "H\d" \(at 0 -3.5\) \(layer )"F\.SilkS"',
           r'\1"F.Fab"', s)

# 5. J5 back to the left edge, pin order A(GPIO39) / B(GPIO40) / SW(GPIO41) / GND
a = s.index('(footprint "FiatMiniRadio:SolderPads_1x4" (layer "F.Cu") (at 40 22)')
b = s.index('\n  (footprint', a)
j5 = s[a:b]
j5 = j5.replace('(at 40 22)', '(at 4.5 34)')
j5 = j5.replace('(pad "1" thru_hole circle (at 0.00 0.00) (size 1.8 1.8) (drill 0.9) (layers "*.Cu" "*.Mask") (net 27 "GPIO41"))',
                '(pad "1" thru_hole circle (at 0.00 0.00) (size 1.8 1.8) (drill 1.0) (layers "*.Cu" "*.Mask") (net 24 "GPIO39"))')
j5 = j5.replace('(pad "2" thru_hole circle (at 0.00 3.50) (size 1.8 1.8) (drill 0.9) (layers "*.Cu" "*.Mask") (net 26 "GPIO40"))',
                '(pad "2" thru_hole circle (at 0.00 3.50) (size 1.8 1.8) (drill 1.0) (layers "*.Cu" "*.Mask") (net 26 "GPIO40"))')
j5 = j5.replace('(pad "3" thru_hole circle (at 0.00 7.00) (size 1.8 1.8) (drill 0.9) (layers "*.Cu" "*.Mask") (net 24 "GPIO39"))',
                '(pad "3" thru_hole circle (at 0.00 7.00) (size 1.8 1.8) (drill 1.0) (layers "*.Cu" "*.Mask") (net 27 "GPIO41"))')
j5 = j5.replace('(pad "4" thru_hole circle (at 0.00 10.50) (size 1.8 1.8) (drill 0.9)',
                '(pad "4" thru_hole circle (at 0.00 10.50) (size 1.8 1.8) (drill 1.0)')
j5 = j5.replace('(fp_text user "SW" (at 4 0)', '(fp_text user "A" (at 4 0)')
j5 = j5.replace('(fp_text user "A" (at 4 7)', '(fp_text user "SW" (at 4 7)')
s = s[:a] + j5 + s[b:]

# 6. connector holes 1.0 mm
s = s.replace('(drill 0.9)', '(drill 1.0)')

# 7. pin labels 0.8 mm text
s = s.replace('(font (size 0.65 0.65) (thickness 0.10))', '(font (size 0.8 0.8) (thickness 0.12))')

# 8. drop legacy zone (route_board.py creates fresh zones)
s = re.sub(r'\n  \(zone \(net 3\).*?\n  \)\n', '\n', s, flags=re.S)

# 9. silk helpers: pin 1 / pin 22 markers and board label
def text(txt, x, y, layer='F.SilkS', size=0.8, thick=0.12):
    return ('  (gr_text "%s" (at %s %s) (layer "%s") (effects (font (size %s %s) (thickness %s))))\n'
            % (txt, x, y, layer, size, size, thick))

extra = text('1', 8.3, 5.9) + text('22', 7.6, 59.0) + text('1', 32.8, 5.9) + text('22', 32.1, 59.0)
extra += text('PipER32 carrier v03', 24, 66.8, size=1.0, thick=0.15)
s = s.replace('  (footprint "Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical" (layer "F.Cu") (at 10.75 5.5)',
              extra + '  (footprint "Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical" (layer "F.Cu") (at 10.75 5.5)', 1)

open(dst, 'w', encoding='utf-8', newline='\n').write(s)
print('wrote', dst, len(s), 'bytes;', s.count('(segment'), 'segments,', s.count('(zone'), 'zones')
