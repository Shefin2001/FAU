"""[OPUS] Read the Fluent report file written by the trackers (bisect/trackers.out) and print, per time step:
p max/min, |U| max, oil volume and bounds, hot-spot centre x/y/z = Int(px4)/Int(p4) etc. (mm), hot volume,
and the 4 local probes. Flags the first step where any |p| > 1e6 Pa and which probe went first.
usage: python trackers_read.py [../bisect/trackers.out]"""
import sys, re

f = sys.argv[1] if len(sys.argv) > 1 else "../bisect/trackers.out"
lines = open(f, encoding="latin1").read().splitlines()
hdr = next(l for l in lines if l.lstrip().startswith("(") and l.count('"') >= 4)
cols = re.findall(r'"([^"]+)"', hdr)
rows = [list(map(float, l.split())) for l in lines if l[:1].isdigit() or (l[:1] == "-" and l[1:2].isdigit())]
ix = {c: i for i, c in enumerate(cols)}
def g(r, n):
    for c, i in ix.items():
        if c == n or c.startswith(n): return r[i]
    return float("nan")

print(f"{'step':>6} {'pmax':>10} {'pmin':>10} {'Umax':>6} {'oil':>10} {'xhot':>7} {'yhot':>7} {'zhot':>7} {'Vhot':>9} {'pA':>9} {'pB':>9} {'pC':>9} {'pD':>9} {'uA':>6} {'uC':>6}")
first = None
for r in rows:
    p4 = g(r, "t-p4")
    xh, yh, zh = (g(r, n) / p4 * 1e3 if p4 else float("nan") for n in ("t-px4", "t-py4", "t-pz4"))
    vals = [g(r, n) for n in ("t-pmax", "t-pmin", "t-umax", "t-oilvol")]
    probes = {n: g(r, "t-" + n) for n in ("pa", "pb", "pc", "pd", "ua", "uc")}
    print(f"{r[0]:6.0f} {vals[0]:10.3g} {vals[1]:10.3g} {vals[2]:6.3f} {vals[3]:10.5g} {xh:7.3f} {yh:7.3f} {zh:7.3f} {g(r,'t-hot'):9.3g} "
          + " ".join(f"{probes[n]:9.3g}" for n in ("pa", "pb", "pc", "pd")) + f" {probes['ua']:6.3f} {probes['uc']:6.3f}")
    if first is None and max(abs(vals[0]), abs(vals[1])) > 1e6:
        first = (r[0], xh, yh, zh, probes)
if first:
    s, xh, yh, zh, pr = first
    print(f"\nFIRST BAD STEP {s:.0f}: hot-spot centre ({xh:.3f}, {yh:.3f}, {zh:.3f}) mm; probes " +
          ", ".join(f"{k}={v:.3g}" for k, v in pr.items()))
else:
    print("\nno step with |p| > 1e6 Pa in this file")
