"""Settings audit: parse 'settings/Rampant Variables' of every case and print the solver-relevant entries side by side,
plus every solver variable that differs between v6e3 and v6e4. Also reads oil density / viscosity from each data header.
usage: python settings.py > settings.txt"""
import h5py, re, sys
from runs import RUNS, ORDER, datafiles


def entries(cas):
    s = h5py.File(cas, "r")["settings/Rampant Variables"][()]
    if not isinstance(s, (bytes, str)): s = s[0]
    s =s.decode("latin1") if isinstance(s, bytes) else str(s)
    out, depth, start = {}, 0, None
    for i, ch in enumerate(s):
        if ch == "(":
            depth += 1
            if depth == 3: start = i
        elif ch == ")":
            if depth == 3 and start is not None:
                e = s[start + 1:i].strip()
                m = re.match(r"([^\s()]+)\s+(.*)", e, re.S)
                if m: out[m.group(1)] = " ".join(m.group(2).split())
            depth -= 1
    return out


PAT = re.compile(r"every-iter|physical-time-step|time-step-size|unsteady|relax-unsteady|^mp/|vof|velocity-limit|limits/|"
                 r"max-vel|discretization|implicit|explicit|surface-tension|contact|courant|iter-per|max-iter|/scheme|"
                 r"interpolation|pressure-scheme|nita|second-order|first-order|gravity|operating|flow-time|cfl|"
                 r"compress|sharp|interface", re.I)
E = {}
for k in ORDER:
    try: E[k] = entries(RUNS[k][1])
    except Exception as ex: print(k, "ERR", ex); E[k] = {}
keys = sorted({n for d in E.values() for n in d if PAT.search(n)})
print("# selected solver variables (" + " | ".join(ORDER) + ")")
for n in keys:
    vals = [E[k].get(n, "-")[:40] for k in ORDER]
    if len(set(vals)) == 1 and vals[0] == "-": continue
    flag = "*" if len(set(vals)) > 1 else " "
    print(f"{flag} {n:55s} " + " | ".join(vals))

print("\n# ALL variables differing between v6e3 and v6e4")
a, b = E["v6e3"], E["v6e4"]
for n in sorted(set(a) | set(b)):
    if a.get(n) != b.get(n):
        print(f"  {n:55s} v6e3: {str(a.get(n))[:70]} | v6e4: {str(b.get(n))[:70]}")

print("\n# material properties from first data file (phase-2 density / viscosity, cell 0..2)")
for k in ORDER:
    fs = datafiles(k)
    if not fs: print(k, "no data"); continue
    t, f = fs[0]
    r = h5py.File(f, "r")["results/1"]
    out = []
    for ph in ("phase-1", "phase-2"):
        for q in ("SV_DENSITY", "SV_MU_LAM"):
            p = f"{ph}/cells/{q}/1"
            out.append(f"{ph}.{q}={r[p][0]:.4g}" if p in r else f"{ph}.{q}=n/a")
    print(f"  {k:5s} t={t} " + "  ".join(out))
