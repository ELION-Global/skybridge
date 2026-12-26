"""verify_sgp4.py - check SGP4 output against the official AIAA 2006-6753 reference files.

Used three ways: as a script it checks this repository's build of Vallado's C++ in both of
SGP4's operation modes; check_output.py uses it to check any implementation; and
export_results.py uses it to publish the numbers.

Four properties of the official set have to be handled, or they show up as phantom failures.
README.md gives the evidence for each:

  1. Satellite 20413 is listed twice with the same elements and different time spans.
     Blocks are compared in file order, never keyed by satellite number.
  2. The reference files were not all run in the same operation mode. Fortran and MATLAB
     follow AFSPC mode, Java follows improved mode. Only satellite 23599 shows it, by 0.96 km.
     Each reference is compared with output produced in its own mode.
  3. The MATLAB file ends with one line holding 24 more rows of satellite 08195.
  4. Satellite 33334 fails at epoch, but all three files print a row for it: a copy of
     satellite 33333's last row. That row is removed, and a correct implementation must
     report no state for 33334.

What a pass means: numerical agreement with these files. It says nothing about SGP4's
accuracy against real orbits, which is of order one kilometre at epoch.

    python3 verify_sgp4.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = [("Fortran", "vendor/tforverf.out", "afspc"),
        ("MATLAB", "vendor/tmatverDec2015.out", "afspc"),
        ("Java", "vendor/java_sgp4_ver.out", "improved")]
OURS = {"afspc": "out/afspc.out", "improved": "out/improved.out"}
MODES = ("afspc", "improved")

# Why these numbers. Correct implementations in the same mode differ by up to 1.2e-7 km
# (last-digit rounding and maths libraries). The subtlest real mistake we measured, the
# superseded WGS-72 constants, moves the worst case by 1.9e-3 km. 1e-5 km (1 cm) sits
# between the two: about 80 times above the noise and 190 times below that mistake.
# Velocities agree to every printed digit, so 1e-8 km/s is ten units of the last digit.
TOL_R, TOL_V = 1e-5, 1e-8
CASES, STATES = 33, 665
TRAILING = "(trailing duplicate)"


def _isnum(token):
    try:
        float(token)
        return True
    except ValueError:
        return False


def parse(path):
    """-> [(satnum, {minutes: state6}, [error minutes]), ...] in file order."""
    blocks, cur = [], None
    with open(os.path.join(HERE, path), encoding="utf-8", errors="replace") as handle:
        for line in handle:
            s = line.strip()
            if not s:
                continue
            if "error" in s.lower():
                if cur is not None:
                    tokens = [t for t in s.replace("*", " ").split() if _isnum(t)]
                    cur[2].append(float(tokens[0]) if tokens else None)
                continue
            if s.startswith("#"):
                continue
            if s.lower().endswith("xx"):
                key = s[:-2].strip()
                key = str(int(key)) if key.isdigit() else key
                cur = (key, {}, [])
                blocks.append(cur)
                continue
            if cur is None:
                continue
            nums = []
            for token in s.split():
                if not _isnum(token):
                    break                      # date/time fields end the numeric part
                nums.append(float(token))
            if len(nums) > 21 and len(nums) % 7 == 0:
                cur = (TRAILING, {}, [])       # trap 3: a whole ephemeris on one line
                blocks.append(cur)
                for j in range(0, len(nums), 7):
                    cur[1][round(nums[j], 8)] = tuple(nums[j + 1:j + 7])
                cur = None
            elif len(nums) >= 7:
                cur[1][round(nums[0], 8)] = tuple(nums[1:7])
    return blocks


def reference(path):
    """An official file, ready to compare: -> (blocks, trailing blocks, stale satellites)."""
    parsed = parse(path)
    blocks = [b for b in parsed if b[0] != TRAILING]
    trailing = [b for b in parsed if b[0] == TRAILING]
    stale = []
    for index in range(1, len(blocks)):
        sat, states, _ = blocks[index]
        before = blocks[index - 1][1]
        # Trap 4: a lone epoch row that is the previous satellite's last row, digit for digit.
        if list(states) == [0.0] and before and states[0.0] == list(before.values())[-1]:
            blocks[index] = (sat, {}, [0.0])
            stale.append(sat)
    return blocks, trailing, stale


def diff(a, b):
    """Largest position and velocity component differences over the times both have."""
    common = sorted(set(a) & set(b))
    dr = dv = 0.0
    worst = None
    for t in common:
        if not all(math.isfinite(x) for x in a[t] + b[t]):
            return math.inf, math.inf, len(common), t   # NaN never compares as a pass
        r = max(abs(a[t][j] - b[t][j]) for j in range(3))
        v = max(abs(a[t][3 + j] - b[t][3 + j]) for j in range(3))
        if r > dr:
            dr, worst = r, t
        dv = max(dv, v)
    return dr, dv, len(common), worst


def labels(blocks):
    """Case names that stay unique: the second listing of 20413 is "20413#2"."""
    seen, names = {}, []
    for sat, _, _ in blocks:
        seen[sat] = seen.get(sat, 0) + 1
        names.append(sat if seen[sat] == 1 else "{}#{}".format(sat, seen[sat]))
    return names


def compare(ours, ref):
    """Compare block by block. Every problem is listed; no problems means a pass."""
    problems, rows, differing = [], [], []
    if [b[0] for b in ours] != [b[0] for b in ref]:
        problems.append("cases differ: expected {} in file order, got {}".format(
            len(ref), len(ours)))
    for (sat, a, _), (ref_sat, b, _), label in zip(ours, ref, labels(ref)):
        before = len(problems)
        if sat != ref_sat:
            problems.append("expected satellite {}, got {}".format(ref_sat, sat))
            differing.append(label)
            continue
        dr, dv, count, worst = diff(a, b)
        rows.append({"satellite": sat, "maxPositionKm": dr, "maxVelocityKmS": dv, "states": count})
        if set(a) != set(b):
            extra, missing = sorted(set(a) - set(b)), sorted(set(b) - set(a))
            problems.append("satellite {}: {} missing and {} unexpected rows{}".format(
                sat, len(missing), len(extra),
                " (this case fails at epoch: report no state)" if not b else
                ", first at t = {} min".format((missing + extra)[0])))
        if not (dr < TOL_R and dv < TOL_V):
            problems.append("satellite {}: differs by {:.3e} km and {:.3e} km/s, worst at t = {} min".format(
                sat, dr, dv, worst))
        if len(problems) > before:
            differing.append(label)
    return {
        "ok": not problems,
        "problems": problems,
        "differing": differing,
        "complete": [b[0] for b in ours] == [b[0] for b in ref],
        "rows": rows,
        "states": sum(r["states"] for r in rows),
        "maxPositionKm": max((r["maxPositionKm"] for r in rows), default=0.0),
        "maxVelocityKmS": max((r["maxVelocityKmS"] for r in rows), default=0.0),
    }


def check(ours, mode):
    """Compare output with every official file run in this mode. -> {reference name: result}"""
    results = {}
    for name, path, ref_mode in REFS:
        if ref_mode != mode:
            continue
        blocks, trailing, stale = reference(path)
        result = compare(ours, blocks)
        # The reference side must itself be what we documented, or the comparison means nothing.
        if len(blocks) != CASES or sum(len(b[1]) for b in blocks) != STATES or stale != ["33334"]:
            result["ok"] = result["complete"] = False
            result["problems"].append("the {} reference file is not as documented".format(name))
        for block in trailing:
            twin = next(b for b in blocks if b[0] == "8195")
            if any(twin[1].get(t) != state for t, state in block[1].items()):
                result["ok"] = result["complete"] = False
                result["problems"].append("the {} trailing line no longer matches 08195".format(name))
        results[name] = result
    return results


def show(name, result):
    print("  {:>8}: {:>4} states  dr_max {:.2e} km  dv_max {:.2e} km/s  {}".format(
        name, result["states"], result["maxPositionKm"], result["maxVelocityKmS"],
        "PASS" if result["ok"] else "FAIL"))
    for problem in result["problems"]:
        print("            - " + problem)


def main():
    ok = True
    for mode in MODES:
        print("{} mode".format(mode))
        for name, result in check(parse(OURS[mode]), mode).items():
            show(name, result)
            ok = ok and result["ok"]
    print("SGP4 build check against the AIAA 2006-6753 reference files: {}".format("PASS" if ok else "FAIL"))
    print("This is agreement between implementations. It is not a measure of SGP4's accuracy.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
