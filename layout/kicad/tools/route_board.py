#!/usr/bin/env python3
"""PipER32 carrier board: clean 2-layer routing + GND zones.

Usage: python route_board.py input.kicad_pcb output.kicad_pcb
Run with KiCad's bundled python (pcbnew module required).
"""
import sys, heapq, math, time
import numpy as np
import pcbnew

G = 0.1                 # grid pitch in mm
W = H = 700             # grid size (70 x 70 mm)
CLEAR = 0.2             # copper clearance (mm)
TW = 0.25               # signal track width
TW_PWR = 0.4            # power track width
VIA_DIA = 0.8
VIA_R = VIA_DIA / 2
VIA_DRILL = 0.4
EDGE = 0.5              # copper-to-edge clearance
HOLE_CLEAR = 0.3        # copper to NPTH hole
ANT = (9.0, 37.0, 0.0, 9.5)  # antenna keep-out for the GND zone (x0,x1,y0,y1)

L_F = 0   # F.Cu index
L_B = 1   # B.Cu index


def mm(v):
    return pcbnew.FromMM(v)


def cell_of(x, y):
    i = int(round(x / G - 0.5))
    j = int(round(y / G - 0.5))
    return max(0, min(W - 1, i)), max(0, min(H - 1, j))


def xy_of(i, j):
    return (i + 0.5) * G, (j + 0.5) * G


def raster_circle(arr, cx, cy, r):
    i0 = max(0, int((cx - r) / G - 1)); i1 = min(W - 1, int((cx + r) / G + 1))
    j0 = max(0, int((cy - r) / G - 1)); j1 = min(H - 1, int((cy + r) / G + 1))
    if i1 < i0 or j1 < j0:
        return
    xs = (np.arange(i0, i1 + 1) + 0.5) * G
    ys = (np.arange(j0, j1 + 1) + 0.5) * G
    d2 = (xs[None, :] - cx) ** 2 + (ys[:, None] - cy) ** 2
    arr[j0:j1 + 1, i0:i1 + 1] |= (d2 < r * r)


def raster_segment(arr, x1, y1, x2, y2, r):
    i0 = max(0, int((min(x1, x2) - r) / G - 1)); i1 = min(W - 1, int((max(x1, x2) + r) / G + 1))
    j0 = max(0, int((min(y1, y2) - r) / G - 1)); j1 = min(H - 1, int((max(y1, y2) + r) / G + 1))
    if i1 < i0 or j1 < j0:
        return
    xs = (np.arange(i0, i1 + 1) + 0.5) * G
    ys = (np.arange(j0, j1 + 1) + 0.5) * G
    X, Y = np.meshgrid(xs, ys)
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 == 0:
        d2 = (X - x1) ** 2 + (Y - y1) ** 2
    else:
        t = np.clip(((X - x1) * dx + (Y - y1) * dy) / L2, 0, 1)
        d2 = (X - (x1 + t * dx)) ** 2 + (Y - (y1 + t * dy)) ** 2
    arr[j0:j1 + 1, i0:i1 + 1] |= (d2 < r * r)


class Router:
    def __init__(self, board):
        self.board = board
        # copper already on the board: list per layer of ('c', x,y,r) or ('s', x1,y1,x2,y2,w)
        self.segs = {L_F: [], L_B: []}      # (x1,y1,x2,y2,width,netcode)
        self.vias = []                       # (x,y,netcode)
        self.pads = []                       # dicts
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                pos = pad.GetPosition()
                x, y = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
                sz = pad.GetSize()
                w, h = pcbnew.ToMM(sz.x), pcbnew.ToMM(sz.y)
                r = max(w, h) / 2.0
                self.pads.append(dict(net=pad.GetNetname(), code=pad.GetNetCode(), x=x, y=y, r=r,
                                      npth=(pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH),
                                      shape=pad.GetShape()))
        self.blocked = {L_F: np.zeros((H, W), bool), L_B: np.zeros((H, W), bool)}
        self.via_blocked = np.zeros((H, W), bool)
        # static obstacles (everything that is not a routed track)
        for p in self.pads:
            for L in (L_F, L_B):
                if p['npth']:
                    raster_circle(self.blocked[L], p['x'], p['y'], p['r'] + HOLE_CLEAR + TW / 2 + 0.1)
                    raster_circle(self.via_blocked, p['x'], p['y'], p['r'] + HOLE_CLEAR + VIA_R)
                else:
                    # blocked per-net later; store everything in a per-net way
                    pass
        # board edge margin (per net added in build_obstacles)

    def build_obstacles(self, netname, tw):
        """Return (blocked[2], via_ok) for routing a net with track width tw."""
        blk = {L_F: self.blocked[L_F].copy(), L_B: self.blocked[L_B].copy()}
        vb = self.via_blocked.copy()
        lim = EDGE + tw / 2
        i0 = int(math.ceil(lim / G - 0.5)); i1 = W - 1 - i0
        j0 = i0; j1 = H - 1 - i0
        for L in (L_F, L_B):
            b = blk[L]
            b[:j0 + 1, :] = True; b[j1:, :] = True; b[:, :i0 + 1] = True; b[:, i1:] = True
        for p in self.pads:
            if p['npth']:
                continue
            if p['net'] == netname:
                continue
            for L in (L_F, L_B):
                raster_circle(blk[L], p['x'], p['y'], p['r'] + CLEAR + tw / 2)
            raster_circle(vb, p['x'], p['y'], p['r'] + CLEAR + VIA_R)
        for L in (L_F, L_B):
            for (x1, y1, x2, y2, w, netcode) in self.segs[L]:
                if netcode == self.netcodes.get(netname):
                    continue
                raster_segment(blk[L], x1, y1, x2, y2, w / 2 + CLEAR + tw / 2)
                raster_segment(vb, x1, y1, x2, y2, w / 2 + CLEAR + VIA_R)
        for (x, y, netcode) in self.vias:
            if netcode == self.netcodes.get(netname):
                continue
            for L in (L_F, L_B):
                raster_circle(blk[L], x, y, VIA_R + CLEAR + tw / 2)
            raster_circle(vb, x, y, VIA_R + CLEAR + VIA_R)
        return blk, vb

    def route(self, netname, tw, tree_mask, starts, targets_pad=None, allow_via=True):
        """A* from any start cell to any tree cell. Returns list of (layer,i,j) or None."""
        t0 = time.time()
        blk, vb = self.build_obstacles(netname, tw)
        # heuristic distance to target set bbox
        ys, xs = np.nonzero(tree_mask)
        if len(xs) == 0:
            return None
        tx0, tx1, ty0, ty1 = xs.min(), xs.max(), ys.min(), ys.max()

        def hcost(i, j):
            dx = tx0 - i if i < tx0 else (i - tx1 if i > tx1 else 0)
            dy = ty0 - j if j < ty0 else (j - ty1 if j > ty1 else 0)
            return dx + dy

        INF = 1e18
        g = {}
        parent = {}
        pq = []
        cnt = 0
        for L, i, j in starts:
            s = (L * 5 + 4) * H * W + j * W + i  # dir=4 means 'none'
            g[s] = 0.0
            parent[s] = -1
            heapq.heappush(pq, (1.3 * hcost(i, j), 0.0, cnt, s))
            cnt += 1
        DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # i,j deltas: E, S, W, N
        goal = None
        expanded = 0
        while pq:
            f, gc, _, s = heapq.heappop(pq)
            if gc > g.get(s, INF) + 1e-9:
                continue
            lay = s // (H * W * 5); r = s % (H * W * 5)
            d = r // (H * W); r = r % (H * W)
            j = r // W; i = r % W
            expanded += 1
            if tree_mask[j, i]:
                goal = s
                break
            b = blk[lay]
            for nd, (di, dj) in enumerate(DIRS):
                ni, nj = i + di, j + dj
                if ni < 0 or nj < 0 or ni >= W or nj >= H:
                    continue
                if b[nj, ni]:
                    continue
                step = 1.0 + (0.0 if (d == nd or d == 4) else 0.6)
                ng = gc + step
                ns = (lay * 5 + nd) * H * W + nj * W + ni
                if ng < g.get(ns, INF) - 1e-9:
                    g[ns] = ng
                    parent[ns] = s
                    heapq.heappush(pq, (ng + 1.3 * hcost(ni, nj), ng, cnt, ns))
                    cnt += 1
            # layer change (via)
            if allow_via and lay < 2 and (not vb[j, i]):
                if not blk[1 - lay][j, i]:
                    ng = gc + 25.0
                    ns = ((1 - lay) * 5 + 4) * H * W + j * W + i
                    if ng < g.get(ns, INF) - 1e-9:
                        g[ns] = ng
                        parent[ns] = s
                        heapq.heappush(pq, (ng + 1.3 * hcost(i, j), ng, cnt, ns))
                        cnt += 1
        if goal is None:
            print('   FAILED net=%s expanded=%d t=%.1fs' % (netname, expanded, time.time() - t0))
            return None
        path = []
        s = goal
        while s != -1:
            lay = s // (H * W * 5); r = s % (H * W * 5)
            d = r // (H * W); r = r % (H * W)
            j = r // W; i = r % W
            path.append((min(lay, 1), i, j))
            s = parent[s]
        path.reverse()
        print('   net=%-8s len=%d cells expanded=%d t=%.1fs' % (netname, len(path), expanded, time.time() - t0))
        return path


def add_path_to_board(router, netinfo, tw, path, exact_start=None, exact_end=None):
    """Convert grid path into tracks + vias and register them as obstacles."""
    board = router.board
    netcode = netinfo.GetNetCode()
    # split into runs on same layer
    pts = []
    for (L, i, j) in path:
        x, y = xy_of(i, j)
        pts.append((L, x, y))
    if exact_start is not None:
        pts.insert(0, (pts[0][0], exact_start[0], exact_start[1]))
    if exact_end is not None:
        pts.append((pts[-1][0], exact_end[0], exact_end[1]))

    def emit(L, x1, y1, x2, y2):
        if abs(x1 - x2) < 1e-9 and abs(y1 - y2) < 1e-9:
            return
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        t.SetWidth(mm(tw))
        t.SetLayer(pcbnew.F_Cu if L == L_F else pcbnew.B_Cu)
        t.SetNet(netinfo)
        board.Add(t)
        router.segs[L].append((x1, y1, x2, y2, tw, netcode))

    # merge collinear grid points, emit segments; handle layer changes with vias
    run = [pts[0]]
    for k in range(1, len(pts)):
        L, x, y = pts[k]
        pL, px, py = pts[k - 1]
        if L != pL:
            # finish current run
            emit_run(router, netinfo, tw, run, emit)
            # via at last point of previous layer / first of new
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
            v.SetWidth(mm(VIA_DIA))
            v.SetDrill(mm(VIA_DRILL))
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            v.SetNet(netinfo)
            board.Add(v)
            router.vias.append((x, y, netcode))
            run = [(L, x, y)]
        else:
            run.append((L, x, y))
    emit_run(router, netinfo, tw, run, emit)


def emit_run(router, netinfo, tw, run, emit):
    if len(run) < 2:
        return
    # remove collinear intermediate points
    pts = [run[0]]
    for k in range(1, len(run) - 1):
        x0, y0 = pts[-1][1], pts[-1][2]
        x1, y1 = run[k][1], run[k][2]
        x2, y2 = run[k + 1][1], run[k + 1][2]
        if abs((x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)) < 1e-9:
            continue
        pts.append(run[k])
    pts.append(run[-1])
    for k in range(1, len(pts)):
        emit(pts[k - 1][0], pts[k - 1][1], pts[k - 1][2], pts[k][1], pts[k][2])
    # register intermediate points for tree mask usage by caller


def main(inp, outp):
    board = pcbnew.LoadBoard(inp)
    router = Router(board)
    router.netcodes = {}
    nets = {}
    for code, netinfo in board.GetNetInfo().NetsByNetcode().items():
        nets[netinfo.GetNetname()] = netinfo
    router.netcodes = {name: ni.GetNetCode() for name, ni in nets.items()}
    # pad groups
    pad_groups = {}
    for p in router.pads:
        if p['npth'] or p['net'] == '':
            continue
        pad_groups.setdefault(p['net'], []).append(p)

    tree = {}  # netname -> bool mask

    def pad_mask(p):
        m = np.zeros((H, W), bool)
        raster_circle(m, p['x'], p['y'], p['r'])
        return m

    order = [
        ('3V3', TW_PWR),
        ('GPIO4', TW), ('GPIO5', TW), ('GPIO6', TW),
        ('GPIO14', TW), ('GPIO15', TW), ('GPIO16', TW), ('GPIO17', TW), ('GPIO18', TW),
        ('GPIO7', TW), ('GPIO47', TW), ('GPIO21', TW),
        ('GPIO39', TW), ('GPIO40', TW), ('GPIO41', TW),
    ]
    for name, tw in order:
        pads = pad_groups.get(name, [])
        if len(pads) < 2:
            print('skip', name)
            continue
        netinfo = nets[name]
        tm = np.zeros((H, W), bool)
        # start with first pad
        first = pads[0]
        tm |= pad_mask(first)
        tree[name] = tm
        for k in range(1, len(pads)):
            p = pads[k]
            # start cells: nearest grid cells to pad centre, on both layers
            si, sj = cell_of(p['x'], p['y'])
            starts = [(L_F, si, sj), (L_B, si, sj)]
            path = None
            for attempt in range(2):
                path = router.route(name, tw, tree[name], starts)
                if path is not None:
                    break
            if path is None:
                raise SystemExit('routing failed for net %s pad %d' % (name, k))
            add_path_to_board(router, netinfo, tw, path, exact_start=(p['x'], p['y']))
            for (L, i, j) in path:
                tm[j, i] = True
            tm |= pad_mask(p)

    # GND zones on both layers
    gnd = nets['GND']
    # J2.1 (GND, corner pin) cannot fit two thermal spokes -> solid connection
    for fp in board.GetFootprints():
        if fp.GetReference() == 'J2':
            for pad in fp.Pads():
                if pad.GetNetname() == 'GND':
                    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(lay)
        z.SetNet(gnd)
        z.SetLocalClearance(mm(0.25))
        z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.25))
        z.SetThermalReliefSpokeWidth(mm(0.3))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetAssignedPriority(0)
        ol = z.Outline()
        ol.NewOutline()
        ix, iy = 0.5, 0.5
        ex, ey = 69.5, 69.5
        pts = [(ix, iy), (ex, iy), (ex, ey), (ix, ey)]
        for (x, y) in pts:
            ol.Append(mm(x), mm(y))
        board.Add(z)

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(outp, board)
    print('saved', outp)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
