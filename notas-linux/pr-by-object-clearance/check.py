# Lists nozzle moves that cross an already finished object below its top (by-object G-code).
import re, sys
cfg = dict(re.findall(r"^; (\w+) = (.*)$", open(sys.argv[1], errors="replace").read(), re.M))
HEAD_R = float(cfg["extruder_clearance_radius"]) / 2; HEAD_H = float(cfg.get("nozzle_height", 4) or 4)
x = y = z = 0.0; e_abs = 0.0; rel_xyz = False; rel_e = True
finished = []; cur = None; name = None; hits = []; changes = []; in_change = False; chz = None
def seg_hits(x0, y0, x1, y1, b, m):
    ax, ay, bx, by = b[0]-m, b[1]-m, b[2]+m, b[3]+m
    t0, t1 = 0.0, 1.0; dx, dy = x1-x0, y1-y0
    for p, q in ((-dx, x0-ax), (dx, bx-x0), (-dy, y0-ay), (dy, by-y0)):
        if p == 0:
            if q < 0: return False
        else:
            r = q/p
            if p < 0: t0 = max(t0, r)
            else: t1 = min(t1, r)
            if t0 > t1: return False
    return True
tool = None; started = False
for no, line in enumerate(open(sys.argv[1], errors="replace"), 1):
    m = re.match(r"EXCLUDE_OBJECT_START NAME=(\S+)", line)
    ob = m and m.group(1)
    if ob and ob != name:
        if cur and cur[4] > 0: finished.append((name, cur))
        name, cur = ob, [1e9, 1e9, -1e9, -1e9, 0.0]
    c = line.split(";")[0].strip()
    if not c: continue
    w = c.split()
    if w[0] == "G90": rel_xyz = False
    elif w[0] == "G91": rel_xyz = True
    elif re.fullmatch(r"T\d+", w[0]):
        if tool != w[0] and tool is not None: changes.append((no, tool, w[0], round(z, 2), round(max([f[1][4] for f in finished], default=0), 2)))
        tool = w[0]
    elif w[0] in ("G0", "G1", "G2", "G3"):
        v = {t[0]: float(t[1:]) for t in w[1:] if re.fullmatch(r"[XYZEF]-?\d*\.?\d+", t)}
        nx, ny, nz = ((x+v.get("X",0), y+v.get("Y",0), z+v.get("Z",0)) if rel_xyz else (v.get("X",x), v.get("Y",y), v.get("Z",z)))
        if v.get("E", 0) > 0 and (nx, ny) != (x, y) and cur:
            for px, py in ((x, y), (nx, ny)):
                cur[0], cur[1], cur[2], cur[3] = min(cur[0], px), min(cur[1], py), max(cur[2], px), max(cur[3], py)
            cur[4] = max(cur[4], nz)
        low = min(z, nz)
        for n, b in finished:
            if (nx, ny) == (x, y): continue
            if low < b[4] and seg_hits(x, y, nx, ny, b, 0.0): kind = "NOZZLE"
            elif low + HEAD_H < b[4] and seg_hits(x, y, nx, ny, b, HEAD_R): kind = "head"
            elif low < b[4] + 0.3 and seg_hits(x, y, nx, ny, b, 0.0): kind = "scrape"
            else: continue
            hits.append((kind, no, c[:40], f"from X{x:.0f} Y{y:.0f} Z{low:.2f}", n[:22], f"top {b[4]:.1f}"))
        x, y, z = nx, ny, nz
print("finished objects:", [(n[:38], [round(v,1) for v in b]) for n, b in finished])
print("tool changes (line, from, to, Z at T, tallest finished):"); [print("  ", c) for c in changes[:12]]; print("   total", len(changes))
print(f"head radius {HEAD_R} height {HEAD_H}")
print("moves crossing a finished object:", len(hits)); [print("  ", h) for h in hits[:14]]
