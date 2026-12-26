import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from sgp4.api import Satrec, WGS72, accelerated
tle, out, mode = sys.argv[1:]
print("accelerated:", accelerated)
lines = [l.rstrip("\r\n") for l in open(tle, encoding="latin-1") if l.strip() and not l.startswith("#")]
def row(t, r, v):
    return " ".join(["%17.8f" % x for x in (t,) + tuple(r)] + ["%12.9f" % x for x in v])
with open(out, "w") as f:
    for one, two in zip(lines[::2], lines[1::2]):
        sat = Satrec.twoline2rv(one, two[:69], WGS72)
        full = Satrec()
        full.sgp4init(WGS72, "a" if mode == "afspc" else "i", sat.satnum, sat.jdsatepoch + sat.jdsatepochF - 2433281.5,
                      sat.bstar, sat.ndot, sat.nddot, sat.ecco, sat.argpo, sat.inclo, sat.mo, sat.no_kozai, sat.nodeo)
        start, stop, step = map(float, two[69:].split())
        f.write(one[2:7] + " xx\n")
        e, r, v = full.sgp4_tsince(0.0)
        if e:
            f.write("# *** error: t:= 0.0 *** code = %d\n" % e)
            continue
        f.write(row(0.0, r, v) + "\n")
        t = start - step if abs(start) > 1e-8 else start
        while t < stop:
            t = min(t + step, stop)
            e, r, v = full.sgp4_tsince(t)
            if e:
                f.write("# *** error: t:= %f *** code = %d\n" % (t, e))
                break
            f.write(row(t, r, v) + "\n")
