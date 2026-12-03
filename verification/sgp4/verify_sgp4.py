"""verify_sgp4.py - check our build of Vallado's SGP4 against the official reference output.

The AIAA-2006-6753 distribution ships verification output from the Fortran, MATLAB and Java
versions published with the paper. We build the C++ version and compare against all three.
These versions share an algorithm and a lineage, so agreement shows this build is numerically
correct (build, compiler, maths-library and porting errors); it is not independent
confirmation of the algorithm, and says nothing about SGP4's accuracy against real orbits.

Three properties of the official test set have to be handled explicitly, or they show up as
phantom failures:

  1. Satellite 20413 appears TWICE with different element sets and time spans, so blocks are
     compared in file order. Keying by satellite number silently merges them.
  2. Satellite 23599 is in the set precisely to exhibit the Lyddane/AcTan quadrant bug beyond
     t = 280.5 min (see the comment line above it in SGP4-VER.TLE). A reference that differs
     there is displaying the bug the case was written to expose, so it is reported apart from
     the pass/fail total.
  3. The MATLAB reference file ends with one unbroken line holding a complete duplicate of
     satellite 08195's ephemeris. It is parsed out and checked as a bonus, not merged.

Several cases decay or go invalid on purpose (error codes 1, 4, 6). Stopping at the right
place is part of being correct, so row counts are compared too.

    python verify_sgp4.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = [("Fortran", "vendor/tforverf.out"),
        ("MATLAB", "vendor/tmatverDec2015.out"),
        ("Java", "vendor/java_sgp4_ver.out")]
OURS = "out/tcppver.out"
LYDDANE_SAT, LYDDANE_T = "23599", 280.5
TOL_R, TOL_V = 1e-5, 1e-8              # 1 cm, 1e-3 cm/s - the limit of the printed digits
TRAILING = "(trailing duplicate)"


def _isnum(t):
    try:
        float(t)
        return True
    except ValueError:
        return False


def parse(path):
    """-> [(satnum, {tsince: state6}, [error tsince]), ...] in file order."""
    blocks, cur = [], None
    with open(os.path.join(HERE, path), encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if "error" in s.lower():
                if cur is not None:
                    tok = [t for t in s.replace("*", " ").split() if _isnum(t)]
                    cur[2].append(float(tok[0]) if tok else None)
                continue
            if s.startswith("#"):
                continue
            if s.lower().endswith("xx"):
                key = s[:-2].strip()
                try:
                    key = str(int(key))
                except ValueError:
                    pass
                cur = (key, {}, [])
                blocks.append(cur)
                continue
            if cur is None:
                continue
            nums = []
            for tok in s.split():
                if not _isnum(tok):
                    break                      # date/time fields end the numeric part
                nums.append(float(tok))
            if len(nums) > 21 and len(nums) % 7 == 0:
                cur = (TRAILING, {}, [])       # note 3: a whole ephemeris on one line
                blocks.append(cur)
                for j in range(0, len(nums), 7):
                    cur[1][round(nums[j], 8)] = tuple(nums[j + 1:j + 7])
                cur = None
            elif len(nums) >= 7:
                cur[1][round(nums[0], 8)] = tuple(nums[1:7])
    return blocks


def diff(a, b):
    """max |position| and |velocity| difference between two state dicts, over common times."""
    ts = sorted(set(a) & set(b))
    dr = dv = 0.0
    worst_t = None
    for t in ts:
        r = max(abs(a[t][j] - b[t][j]) for j in range(3))
        v = max(abs(a[t][3 + j] - b[t][3 + j]) for j in range(3))
        if r > dr:
            dr, worst_t = r, t
        dv = max(dv, v)
    return dr, dv, len(ts), worst_t


def compare(ours, refall, name):
    ref = [b for b in refall if b[0] != TRAILING]
    trailing = [b for b in refall if b[0] == TRAILING]
    print("\n=== ours vs {} ===".format(name))
    if len(ours) != len(ref):
        print("  !! block count differs: ours {}, {} {}".format(len(ours), name, len(ref)))

    worst_r = worst_v = 0.0
    worst_where = None
    n = 0
    flagged, rowdiff, lyddane = [], [], []

    for a, b in zip(ours, ref):
        if a[0] != b[0]:
            print("  !! order differs: ours {}, {} {}".format(a[0], name, b[0]))
            continue
        if a[0] == LYDDANE_SAT:
            for t in sorted(set(a[1]) & set(b[1])):
                d = max(abs(a[1][t][j] - b[1][t][j]) for j in range(3))
                if d > TOL_R:
                    lyddane.append((t, d))
                else:
                    n += 1
            if len(a[1]) != len(b[1]):
                rowdiff.append((a[0], len(a[1]), len(b[1])))
            continue
        dr, dv, cnt, wt = diff(a[1], b[1])
        n += cnt
        if dr > worst_r:
            worst_r, worst_where = dr, (a[0], wt)
        worst_v = max(worst_v, dv)
        if dr > TOL_R or dv > TOL_V:
            flagged.append((a[0], cnt, dr, dv))
        if len(a[1]) != len(b[1]):
            rowdiff.append((a[0], len(a[1]), len(b[1])))

    print("  {} blocks, {} state vectors compared".format(len(ref), n))
    print("  max position error {:.3e} km ({:.4f} cm)".format(worst_r, worst_r * 1e5))
    print("  max velocity error {:.3e} km/s".format(worst_v))
    if worst_where:
        print("  worst: satellite {} at t = {:.1f} min".format(worst_where[0], worst_where[1]))
    print("  stopping points: {}".format("all identical" if not rowdiff else "DIFFER"))
    for sat, na, nb in rowdiff:
        print("    satellite {}: ours {} rows, {} {} rows".format(sat, na, name, nb))
    if flagged:
        print("  ** exceeding tolerance:")
        for sat, cnt, dr, dv in sorted(flagged, key=lambda p: -p[2]):
            print("    {:>6}  {:>4} pts  dr {:.3e} km  dv {:.3e} km/s".format(sat, cnt, dr, dv))
    if lyddane:
        tmin = min(t for t, _ in lyddane)
        after = all(t > LYDDANE_T for t, _ in lyddane)
        print("  satellite {}, the Lyddane/AcTan case: {} points differ, earliest t = {:.1f} min, "
              "max dr {:.3f} km".format(LYDDANE_SAT, len(lyddane), tmin,
                                        max(d for _, d in lyddane)))
        print("    confined to t > {} min as documented: {}".format(
            LYDDANE_T, "YES" if after else "NO - UNEXPLAINED"))
    for tb in trailing:
        best = None
        for a in ours:
            dr, dv, cnt, _ = diff(a[1], tb[1])
            if cnt == len(tb[1]) and (best is None or dr < best[1]):
                best = (a[0], dr, cnt)
        if best:
            print("  trailing duplicate block: matches our satellite {} over {} points, "
                  "max dr {:.3e} km".format(best[0], best[2], best[1]))
    ok = (worst_r < TOL_R and worst_v < TOL_V and not flagged and not rowdiff
          and (not lyddane or all(t > LYDDANE_T for t, _ in lyddane)))
    return ok, worst_r, worst_v, n


def main():
    ours = parse(OURS)
    print("our build: {} blocks ({} distinct satellites), {} state vectors".format(
        len(ours), len(set(b[0] for b in ours)), sum(len(b[1]) for b in ours)))
    errs = [(b[0], b[2]) for b in ours if b[2]]
    print("  propagation stopped early (expected - the set includes decayed/invalid cases):")
    for sat, e in errs:
        print("    satellite {}: t = {} min".format(
            sat, ", ".join("{:.1f}".format(x) for x in e if x is not None)))

    results = []
    for name, path in REFS:
        if not os.path.exists(os.path.join(HERE, path)):
            print("  (reference {} not present, skipped)".format(name))
            continue
        results.append((name,) + compare(ours, parse(path), name))

    print("\n" + "=" * 74)
    for name, ok, wr, wv, n in results:
        print("{:>8}: {:>5} states  dr_max {:.2e} km  dv_max {:.2e} km/s  {}".format(
            name, n, wr, wv, "PASS" if ok else "FAIL"))
    ok = bool(results) and all(r[1] for r in results) and all(r[4] > 600 for r in results)
    print("\nSGP4 build check vs the AIAA 2006-6753 Fortran, MATLAB and Java outputs: {}".format(
        "PASS" if ok else "FAIL"))
    print("Tolerance {:.0e} km position, {:.0e} km/s velocity - the limit of the".format(
        TOL_R, TOL_V))
    print("8- and 9-decimal digits the reference files publish.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
