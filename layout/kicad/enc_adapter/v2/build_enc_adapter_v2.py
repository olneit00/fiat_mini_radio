#!/usr/bin/env python3
"""PipER32 encoder adapter board v2 (22 x 29 mm, for FiatRadioNeu front panel, encoder axis X = +-34 mm) (one channel, Alps EC11E + JST-XH 4P).

Builds the board from scratch with pcbnew (KiCad 10):
  EC11E rotary encoder -> R 1k series -> C 10nF to GND -> JST-XH 4 pin (A,B,SW,GND)
Netlist matches the PipER32 carrier board J4/J5 pads: 1=A 2=B 3=SW 4=GND.

Usage: python build_enc_adapter.py out.kicad_pcb
"""
import sys, os, heapq, math, time
import numpy as np
import pcbnew

LIB = r"C:\Users\Oli\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"
BW, BH = 22.0, 29.0
G = 0.1
W = int(round(BW / G)); H = int(round(BH / G))
CLEAR = 0.2; TW = 0.25; VIA_DIA = 0.8; VIA_R = 0.4; VIA_DRILL = 0.4
EDGE = 0.5; HOLE_CLEAR = 0.3
L_F, L_B = 0, 1


def mm(v): return pcbnew.FromMM(v)
def tomm(v): return pcbnew.ToMM(v)

def cell_of(x, y):
    return (max(0, min(W - 1, int(round(x / G - 0.5)))), max(0, min(H - 1, int(round(y / G - 0.5)))))

def xy_of(i, j): return ((i + 0.5) * G, (j + 0.5) * G)

def raster_circle(arr, cx, cy, r):
    i0 = max(0, int((cx - r) / G - 1)); i1 = min(W - 1, int((cx + r) / G + 1))
    j0 = max(0, int((cy - r) / G - 1)); j1 = min(H - 1, int((cy + r) / G + 1))
    if i1 < i0 or j1 < j0: return
    xs = (np.arange(i0, i1 + 1) + 0.5) * G; ys = (np.arange(j0, j1 + 1) + 0.5) * G
    d2 = (xs[None, :] - cx) ** 2 + (ys[:, None] - cy) ** 2
    arr[j0:j1 + 1, i0:i1 + 1] |= (d2 < r * r)

def raster_rect(arr, cx, cy, hw, hh, r):
    i0 = max(0, int((cx - hw - r) / G - 1)); i1 = min(W - 1, int((cx + hw + r) / G + 1))
    j0 = max(0, int((cy - hh - r) / G - 1)); j1 = min(H - 1, int((cy + hh + r) / G + 1))
    if i1 < i0 or j1 < j0: return
    xs = (np.arange(i0, i1 + 1) + 0.5) * G; ys = (np.arange(j0, j1 + 1) + 0.5) * G
    dx = np.maximum(np.abs(xs[None, :] - cx) - hw, 0); dy = np.maximum(np.abs(ys[:, None] - cy) - hh, 0)
    arr[j0:j1 + 1, i0:i1 + 1] |= ((dx * dx + dy * dy) < r * r)

def raster_segment(arr, x1, y1, x2, y2, r):
    i0 = max(0, int((min(x1, x2) - r) / G - 1)); i1 = min(W - 1, int((max(x1, x2) + r) / G + 1))
    j0 = max(0, int((min(y1, y2) - r) / G - 1)); j1 = min(H - 1, int((max(y1, y2) + r) / G + 1))
    if i1 < i0 or j1 < j0: return
    xs = (np.arange(i0, i1 + 1) + 0.5) * G; ys = (np.arange(j0, j1 + 1) + 0.5) * G
    X, Y = np.meshgrid(xs, ys)
    dx, dy = x2 - x1, y2 - y1; L2 = dx * dx + dy * dy
    if L2 == 0:
        d2 = (X - x1) ** 2 + (Y - y1) ** 2
    else:
        t = np.clip(((X - x1) * dx + (Y - y1) * dy) / L2, 0, 1)
        d2 = (X - (x1 + t * dx)) ** 2 + (Y - (y1 + t * dy)) ** 2
    arr[j0:j1 + 1, i0:i1 + 1] |= (d2 < r * r)


class Router:
    def __init__(self, board):
        self.board = board
        self.segs = {L_F: [], L_B: []}
        self.vias = []
        self.pads = []
        self.netcode = {}
        for code, ni in board.GetNetInfo().NetsByNetcode().items():
            self.netcode[ni.GetNetname()] = code
        for fp in board.GetFootprints():
            for p in fp.Pads():
                pos = p.GetPosition(); bb = p.GetBoundingBox()
                d = dict(net=p.GetNetname(), x=tomm(pos.x), y=tomm(pos.y),
                         hw=tomm(bb.GetWidth()) / 2, hh=tomm(bb.GetHeight()) / 2,
                         r=math.hypot(tomm(bb.GetWidth()) / 2, tomm(bb.GetHeight()) / 2),
                         round=(p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE),
                         npth=(p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH),
                         onF=p.IsOnLayer(pcbnew.F_Cu), onB=p.IsOnLayer(pcbnew.B_Cu))
                self.pads.append(d)
        self.base = {L_F: np.zeros((H, W), bool), L_B: np.zeros((H, W), bool)}
        self.base_via = np.zeros((H, W), bool)
        for p in self.pads:
            if p['npth']:
                for L in (L_F, L_B): raster_circle(self.base[L], p['x'], p['y'], p['r'] + HOLE_CLEAR + TW / 2)
                raster_circle(self.base_via, p['x'], p['y'], p['r'] + HOLE_CLEAR + VIA_R)

    def obstacles(self, net, tw):
        blk = {L_F: self.base[L_F].copy(), L_B: self.base[L_B].copy()}
        vb = self.base_via.copy()
        lim = EDGE + tw / 2
        i0 = int(math.ceil(lim / G - 0.5))
        for L in (L_F, L_B):
            b = blk[L]; b[:i0 + 1, :] = True; b[H - 1 - i0:, :] = True; b[:, :i0 + 1] = True; b[:, W - 1 - i0:] = True
        for p in self.pads:
            if p['npth'] or p['net'] == net:
                continue
            margin = CLEAR + tw / 2
            for L, on in ((L_F, p['onF']), (L_B, p['onB'])):
                if not on:
                    continue
                if p['round']:
                    raster_circle(blk[L], p['x'], p['y'], p['hw'] + margin)
                else:
                    raster_rect(blk[L], p['x'], p['y'], p['hw'], p['hh'], margin)
            if p['round']:
                raster_circle(vb, p['x'], p['y'], p['hw'] + CLEAR + VIA_R)
            else:
                raster_rect(vb, p['x'], p['y'], p['hw'], p['hh'], CLEAR + VIA_R)
        for L in (L_F, L_B):
            for (x1, y1, x2, y2, w, code) in self.segs[L]:
                if code == self.netcode.get(net):
                    continue
                raster_segment(blk[L], x1, y1, x2, y2, w / 2 + CLEAR + tw / 2)
                raster_segment(vb, x1, y1, x2, y2, w / 2 + CLEAR + VIA_R)
        for (x, y, code) in self.vias:
            if code == self.netcode.get(net):
                continue
            for L in (L_F, L_B):
                raster_circle(blk[L], x, y, VIA_R + CLEAR + tw / 2)
            raster_circle(vb, x, y, VIA_R + CLEAR + VIA_R)
        return blk, vb

    def route(self, net, tw, targetF, targetB):
        blk, vb = self.obstacles(net, tw)
        target = targetF | targetB
        ys, xs = np.nonzero(target)
        tx0, tx1, ty0, ty1 = xs.min(), xs.max(), ys.min(), ys.max()
        def h(i, j):
            return (tx0 - i if i < tx0 else (i - tx1 if i > tx1 else 0)) + (ty0 - j if j < ty0 else (j - ty1 if j > ty1 else 0))
        g = {}; par = {}; pq = []; cnt = 0
        for pad in self.start_pads:
            i, j = cell_of(pad['x'], pad['y'])
            for L in ([L_F, L_B] if (pad['onF'] and pad['onB']) else ([L_F] if pad['onF'] else [L_B])):
                s = (L * 5 + 4) * H * W + j * W + i
                g[s] = 0.0; par[s] = -1
                heapq.heappush(pq, (1.3 * h(i, j), 0.0, cnt, s)); cnt += 1
        DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        goal = None
        while pq:
            f, gc, _, s = heapq.heappop(pq)
            if gc > g.get(s, 1e18) + 1e-9: continue
            lay = s // (H * W * 5); r = s % (H * W * 5); d = r // (H * W); r %= (H * W)
            j = r // W; i = r % W
            if (targetF if lay == L_F else targetB)[j, i]:
                goal = s; break
            b = blk[lay]
            for nd, (di, dj) in enumerate(DIRS):
                ni, nj = i + di, j + dj
                if ni < 0 or nj < 0 or ni >= W or nj >= H or b[nj, ni]: continue
                ng = gc + 1.0 + (0.0 if (d == nd or d == 4) else 0.6)
                ns = (lay * 5 + nd) * H * W + nj * W + ni
                if ng < g.get(ns, 1e18) - 1e-9:
                    g[ns] = ng; par[ns] = s
                    heapq.heappush(pq, (ng + 1.3 * h(ni, nj), ng, cnt, ns)); cnt += 1
            if lay < 2 and (not vb[j, i]) and (not blk[1 - lay][j, i]):
                ng = gc + 25.0
                ns = ((1 - lay) * 5 + 4) * H * W + j * W + i
                if ng < g.get(ns, 1e18) - 1e-9:
                    g[ns] = ng; par[ns] = s
                    heapq.heappush(pq, (ng + 1.3 * h(i, j), ng, cnt, ns)); cnt += 1
        if goal is None:
            return None
        path = []; s = goal
        while s != -1:
            lay = s // (H * W * 5); r = s % (H * W * 5); r %= (H * W)
            path.append((min(lay, 1), r % W, r // W)); s = par[s]
        path.reverse()
        return path


def add_path(board, router, netinfo, tw, path, start_xy, end_xy=None):
    netcode = netinfo.GetNetCode()
    pts = [(L, xy_of(i, j)[0], xy_of(i, j)[1]) for (L, i, j) in path]
    pts.insert(0, (pts[0][0], start_xy[0], start_xy[1]))
    if end_xy is not None:
        pts.append((pts[-1][0], end_xy[0], end_xy[1]))

    def emit(L, x1, y1, x2, y2):
        if abs(x1 - x2) < 1e-9 and abs(y1 - y2) < 1e-9: return
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        t.SetWidth(mm(tw)); t.SetLayer(pcbnew.F_Cu if L == L_F else pcbnew.B_Cu); t.SetNet(netinfo)
        board.Add(t); router.segs[L].append((x1, y1, x2, y2, tw, netcode))

    run = [pts[0]]
    for k in range(1, len(pts)):
        if pts[k][0] != pts[k - 1][0]:
            emit_run(run, emit)
            x, y = pts[k][1], pts[k][2]
            v = pcbnew.PCB_VIA(board); v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
            v.SetWidth(mm(VIA_DIA)); v.SetDrill(mm(VIA_DRILL)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(netinfo); board.Add(v)
            router.vias.append((x, y, netcode))
            run = [pts[k]]
        else:
            run.append(pts[k])
    emit_run(run, emit)


def emit_run(run, emit):
    if len(run) < 2: return
    pts = [run[0]]
    for k in range(1, len(run) - 1):
        x0, y0 = pts[-1][1], pts[-1][2]; x1, y1 = run[k][1], run[k][2]; x2, y2 = run[k + 1][1], run[k + 1][2]
        if abs((x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)) < 1e-9: continue
        pts.append(run[k])
    pts.append(run[-1])
    for k in range(1, len(pts)):
        emit(pts[k - 1][0], pts[k - 1][1], pts[k - 1][2], pts[k][1], pts[k][2])


def load(board, lib, name, ref, value, x, y, rot=0):
    fp = pcbnew.FootprintLoad(LIB + "\\" + lib + ".pretty", name)
    board.Add(fp)
    fp.SetReference(ref); fp.SetValue(value)
    fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); fp.SetOrientationDegrees(rot)
    return fp


def main(out, hand="R"):
    """hand: "R" (right encoder, X=+34, plug to -X) or "L" (left, X=-34, plug to +X)."""
    board = pcbnew.CreateEmptyBoard()
    for i, n in enumerate(["EA", "EB", "ESW", "A", "B", "SW", "GND"], start=1):
        ni = pcbnew.NETINFO_ITEM(board, n); board.Add(ni)

    # encoder: shaft at board (11.0, 7.5) -> board is placed with u=0 at X=23 (R) resp. X=-45 (L),
    # v=0 at Y=-10 -> shaft at world (X=+-34, Y=0)
    enc = load(board, "Rotary_Encoder", "RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm", "ENC1", "EC11E", 3.5, 5.0)
    enc.Reference().SetPosition(pcbnew.VECTOR2I(mm(1.0), mm(0.9)))
    enc.Value().SetVisible(False)
    if hand == "R":
        # opening at u=0 (towards -X = housing centre), pads (6.79, 19..25)
        jst = load(board, "Connector_JST", "JST_PH_S4B-PH-K_1x04_P2.00mm_Horizontal", "J1", "JST-PH 4P", 6.79, 19.0, 270)
        rcol, ccol = float(os.environ.get('V2_RCOL', 17.5)), float(os.environ.get('V2_CCOL', 12.5))
    else:
        # opening at u=22 (towards +X = housing centre), pads (15.21, 19.5..25.5)
        jst = load(board, "Connector_JST", "JST_PH_S4B-PH-K_1x04_P2.00mm_Horizontal", "J1", "JST-PH 4P", 15.21, 25.5, 90)
        rcol, ccol = float(os.environ.get('V2_RCOL', 4.5)), float(os.environ.get('V2_CCOL', 9.5))
    jst.Reference().SetPosition(pcbnew.VECTOR2I(mm(9.6), mm(15.6)))
    jst.Value().SetVisible(False)
    if hand == "R":
        vA, vSw = 18.5, 26.0   # J1 pads A=19 B=21 SW=23 -> same order as the rows
    else:
        vA, vSw = 26.0, 18.5   # J1 (rot 90) pads A=25.5 B=23.5 SW=21.5 -> reversed rows
    r1 = load(board, "Resistor_SMD", "R_0603_1608Metric", "R1", "1k", rcol, vA, 90)
    r2 = load(board, "Resistor_SMD", "R_0603_1608Metric", "R2", "1k", rcol, 22.5, 90)
    r3 = load(board, "Resistor_SMD", "R_0603_1608Metric", "R3", "1k", rcol, vSw, 90)
    c1 = load(board, "Capacitor_SMD", "C_0603_1608Metric", "C1", "10n", ccol, vA, 90)
    c2 = load(board, "Capacitor_SMD", "C_0603_1608Metric", "C2", "10n", ccol, 22.5, 90)
    c3 = load(board, "Capacitor_SMD", "C_0603_1608Metric", "C3", "10n", ccol, vSw, 90)
    for fp, xr in ((r1, rcol - 1.9), (r2, rcol - 1.9), (r3, rcol - 1.9), (c1, ccol + 1.2), (c2, ccol + 1.2), (c3, ccol + 1.2)):
        fp.Reference().SetPosition(pcbnew.VECTOR2I(mm(xr), fp.GetPosition().y))
        fp.Value().SetVisible(False)

    def px(fp, num):
        for p in fp.Pads():
            if p.GetNumber() == num:
                pos = p.GetPosition(); return tomm(pos.x), tomm(pos.y)
        raise KeyError(num)

    nets = {n: board.FindNet(n) for n in ["EA", "EB", "ESW", "A", "B", "SW", "GND"]}
    for num, n in [("A", "EA"), ("B", "EB"), ("C", "GND"), ("S1", "ESW"), ("S2", "GND")]:
        for p in enc.Pads():
            if p.GetNumber() == num: p.SetNet(nets[n])
    for p in enc.Pads():
        if p.GetNumber() == "MP": p.SetNet(nets["GND"])
    for p in jst.Pads():
        p.SetNet(nets[{"1": "A", "2": "B", "3": "SW", "4": "GND"}[p.GetNumber()]])
    for fp, encnet, signet in [(r1, "EA", "A"), (r2, "EB", "B"), (r3, "ESW", "SW")]:
        p1, p2 = px(fp, "1"), px(fp, "2")
        top, bot = ("1", "2") if p1[1] < p2[1] else ("2", "1")
        for p in fp.Pads():
            if p.GetNumber() == top: p.SetNet(nets[encnet])
            if p.GetNumber() == bot: p.SetNet(nets[signet])
    for fp, signet in [(c1, "A"), (c2, "B"), (c3, "SW")]:
        p1, p2 = px(fp, "1"), px(fp, "2")
        top, bot = ("1", "2") if p1[1] < p2[1] else ("2", "1")
        for p in fp.Pads():
            if p.GetNumber() == top: p.SetNet(nets[signet])
            if p.GetNumber() == bot: p.SetNet(nets["GND"])

    for fp in (c1, c2, c3):
        for p_ in fp.Pads():
            if p_.GetNetname() == "GND":
                p_.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

    sh = pcbnew.PCB_SHAPE(board); sh.SetShape(pcbnew.SHAPE_T_RECT)
    sh.SetStart(pcbnew.VECTOR2I(mm(0), mm(0))); sh.SetEnd(pcbnew.VECTOR2I(mm(BW), mm(BH)))
    sh.SetLayer(pcbnew.Edge_Cuts); sh.SetWidth(mm(0.1)); board.Add(sh)

    def text(txt, x, y, layer=pcbnew.F_SilkS, size=0.8, thick=0.12):
        t = pcbnew.PCB_TEXT(board); t.SetText(txt); t.SetLayer(layer)
        t.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(thick))
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        board.Add(t); return t

    lab = {"1": "A", "2": "B", "3": "SW", "4": "GND"}
    for num, txt in lab.items():
        p = px(jst, num)
        if hand == "R":
            text(txt, p[0] - 3.4, p[1], pcbnew.B_SilkS, 0.7, 0.12)
        else:
            text(txt, p[0] + 3.4, p[1], pcbnew.B_SilkS, 0.7, 0.12)
    text("PipER32 ENC ADAPTER v2 " + hand, 1.0, 28.2, pcbnew.B_SilkS, 0.75, 0.12)

    # --- routing
    router = Router(board)
    pad_groups = {}
    for p in router.pads:
        if p['npth'] or not p['net'] or p['net'] == 'GND': continue
        pad_groups.setdefault(p['net'], []).append(p)

    def pad_mask(p):
        m = np.zeros((H, W), bool)
        raster_rect(m, p['x'], p['y'], p['hw'], p['hh'], 0.02)
        return m

    for name in ["EA", "EB", "ESW", "A", "B", "SW"]:
        pads = pad_groups[name]
        ni = nets[name]
        treeF = np.zeros((H, W), bool); treeB = np.zeros((H, W), bool)
        def add_pad_to_tree(tp):
            nonlocal treeF, treeB
            m = pad_mask(tp)
            if tp['onF']: treeF = treeF | m
            if tp['onB']: treeB = treeB | m
        add_pad_to_tree(pads[0])
        for k in range(1, len(pads)):
            pad = pads[k]
            router.start_pads = [pad]
            path = router.route(name, TW, treeF, treeB)
            if path is None:
                raise SystemExit("routing failed for %s pad %d" % (name, k))
            end_xy = None
            L, gi, gj = path[-1]
            for tp in pads[:k]:
                onl = tp['onF'] if L == L_F else tp['onB']
                if onl and abs(tp['x'] - xy_of(gi, gj)[0]) < tp['hw'] + 0.05 and abs(tp['y'] - xy_of(gi, gj)[1]) < tp['hh'] + 0.05:
                    end_xy = (tp['x'], tp['y']); break
            add_path(board, router, ni, TW, path, (pad['x'], pad['y']), end_xy)
            for (L, i, j) in path:
                if L == L_F: treeF[j, i] = True
                else: treeB[j, i] = True
            add_pad_to_tree(pad)
        print('routed', name, len(pads), 'tree pads ok')

    # --- cap GND pads: short stub to a via (ties them to the B.Cu GND zone)
    gndni = nets["GND"]
    I_, J_ = np.meshgrid(np.arange(W), np.arange(H))
    CX = (I_ + 0.5) * G; CY = (J_ + 0.5) * G
    for fp in (c1, c2, c3):
        for pp in fp.Pads():
            if pp.GetNetname() != "GND":
                continue
            xy = (tomm(pp.GetPosition().x), tomm(pp.GetPosition().y))
            blk, vb = router.obstacles("GND", TW)
            ok = (~blk[L_F]) & (~blk[L_B]) & (~vb)
            d = np.hypot(CX - xy[0], CY - xy[1])
            cand = ok & (d > 1.0) & (d < 4.0)
            if not cand.any():
                raise SystemExit("no via spot for GND pad of %s" % fp.GetReference())
            router.start_pads = [dict(x=xy[0], y=xy[1], onF=True, onB=False)]
            path = router.route("GND", TW, cand, cand)
            if path is None:
                raise SystemExit("GND stub routing failed for %s" % fp.GetReference())
            L, gi, gj = path[-1]
            add_path(board, router, gndni, TW, path, xy, None)
            vx, vy = xy_of(gi, gj)
            v = pcbnew.PCB_VIA(board); v.SetPosition(pcbnew.VECTOR2I(mm(vx), mm(vy)))
            v.SetWidth(mm(VIA_DIA)); v.SetDrill(mm(VIA_DRILL)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(gndni); board.Add(v)
            router.vias.append((vx, vy, gndni.GetNetCode()))
            print('GND stub', fp.GetReference(), '->via', round(vx, 2), round(vy, 2))

    # --- GND zones on both layers
    for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board); z.SetLayer(lay); z.SetNet(nets["GND"])
        z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.3))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetAssignedPriority(0)
        ol = z.Outline(); ol.NewOutline()
        for (x, y) in [(0.5, 0.5), (BW - 0.5, 0.5), (BW - 0.5, BH - 0.5), (0.5, BH - 0.5)]:
            ol.Append(mm(x), mm(y))
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out, board)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "R")
