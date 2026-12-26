"""run_rung.py - run one rung of the conformance ladder and decide, without opinion, if it holds.

    python3 conformance/run_rung.py satellite-js                    official files and mutations
    python3 conformance/run_rung.py satellite-js --heldout SEED     also cases nobody published

A rung is a folder with a rung.json and a small adapter that calls the library. This script:

  1. installs the pinned library and runs the adapter on the official element sets, with
     their broken checksums repaired so that strict parsers accept them;
  2. compares the result with every official file run in the same mode. The cases that differ
     must be exactly the ones rung.json lists under "differs": normally none;
  3. damages that result on purpose and requires every damaged copy to be noticed;
  4. with --heldout, repeats step 2 on redrawn orbits, against a fresh build of Vallado's C++
     (needs out/sgp4ver, see ../README.md).

Exits 0 only if all of it holds.
"""
import argparse
import copy
import json
import os
import shutil
import subprocess
import sys

LADDER = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.dirname(LADDER)
sys.path.insert(0, HARNESS)

import make_heldout                                      # noqa: E402
import verify_sgp4 as v                                  # noqa: E402

OTHER = {"afspc": "improved", "improved": "afspc"}


def call(command, folder):
    program = shutil.which(command[0])
    if program is None:
        sys.exit("needs {} on the PATH".format(command[0]))
    subprocess.run([program] + command[1:], cwd=folder, check=True)


def propagate(rung, folder, tle, out, mode):
    call([part.format(tle=tle, out=out, mode=mode) for part in rung["run"]], folder)


def holds(results, differs):
    """Every case agrees except the documented ones, and every documented one still differs."""
    return bool(results) and all(
        r["complete"] and set(r["differing"]) == set(differs) for r in results.values())


def report(results, differs):
    for name, result in results.items():
        agreeing = [r for r, label in zip(result["rows"], v.labels([(r["satellite"], 0, 0) for r in result["rows"]]))
                    if label not in result["differing"]]
        print("  {:>8}: {} of {} cases agree, {} states, within {:.2e} km".format(
            name, len(agreeing), v.CASES, sum(r["states"] for r in agreeing),
            max((r["maxPositionKm"] for r in agreeing), default=0.0)))
        for problem in result["problems"]:
            print("            - " + problem)
        for label in sorted(set(differs) - set(result["differing"])):
            print("            - {} is documented as differing, but agrees".format(label))


def damaged(blocks):
    """Copies of a result, each with one mistake a careless port could really make."""
    def position(b):
        b[0][1][0.0] = (b[0][1][0.0][0] + 2e-5,) + b[0][1][0.0][1:]

    def row(b):
        b[0][1].popitem()

    def twin(b):
        first, second = [i for i, block in enumerate(b) if block[0] == "20413"]
        b[first][1].update(b[second][1])
        del b[second]

    def stale(b):
        i = next(i for i, block in enumerate(b) if block[0] == "33334")
        b[i][1][0.0] = list(b[i - 1][1].values())[-1]

    for name, case, damage in (("one coordinate moved by 2 cm", "5", position),
                               ("one row missing", "5", row),
                               ("the two runs of 20413 merged", "20413", twin),
                               ("a state reported for 33334", "33334", stale)):
        broken = copy.deepcopy(blocks)
        damage(broken)
        yield name, case, broken


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run one rung of the conformance ladder.")
    parser.add_argument("rung")
    parser.add_argument("--heldout", metavar="SEED")
    parser.add_argument("--json", metavar="FILE", help="also write the measured numbers here")
    args = parser.parse_args(argv)

    folder = os.path.join(LADDER, args.rung)
    with open(os.path.join(folder, "rung.json"), encoding="utf-8") as handle:
        rung = json.load(handle)
    differs = rung.get("differs", {})
    out_dir = os.path.join(HARNESS, "out")
    os.makedirs(out_dir, exist_ok=True)
    official = os.path.join(out_dir, "official.tle")
    with open(official, "w", encoding="ascii", newline="\n") as handle:
        handle.writelines(line + "\n" for pair in make_heldout.strict_pairs() for line in pair)
    if rung.get("setup"):
        call(rung["setup"], folder)

    verdicts = []
    measured = {"library": rung["library"], "version": rung["version"], "differs": differs, "modes": {}}
    for mode in rung["modes"]:
        print("\n{} {}, {} mode, official cases".format(rung["library"], rung["version"], mode), flush=True)
        out = os.path.join(out_dir, "{}-{}.out".format(args.rung, mode))
        propagate(rung, folder, official, out, mode)
        blocks = v.parse(out)
        results = v.check(blocks, mode)
        report(results, differs)
        verdicts.append(holds(results, differs))
        measured["modes"][mode] = {
            name: {k: r[k] for k in ("states", "maxPositionKm", "maxVelocityKmS", "differing")}
            for name, r in results.items()}

        if verdicts[-1]:
            print("  mutations, each of which has to be noticed:")
            trials = [(name, v.check(broken, mode)) for name, case, broken in damaged(blocks) if case not in differs]
            trials.append(("compared with the other mode", v.check(blocks, OTHER[mode])))
            for name, outcome in trials:
                noticed = not holds(outcome, differs)
                print("    {:<34} {}".format(name, "noticed" if noticed else "MISSED"))
                verdicts.append(noticed)

        if args.heldout:
            driver = shutil.which(os.path.join(out_dir, "sgp4ver"))
            if driver is None:
                sys.exit("--heldout needs the C++ build at out/sgp4ver (see ../README.md)")
            tle = os.path.join(out_dir, "heldout.tle")
            expected = os.path.join(out_dir, "heldout-{}.out".format(mode))
            theirs = os.path.join(out_dir, "{}-heldout-{}.out".format(args.rung, mode))
            make_heldout.main([tle, "--seed", args.heldout])
            subprocess.run([driver, tle, expected, mode], check=True, stderr=subprocess.DEVNULL)
            propagate(rung, folder, tle, theirs, mode)

            def comparable(path):
                parsed = v.parse(path)
                return [b for b, label in zip(parsed, v.labels(parsed)) if label not in differs]

            results = {"C++": v.compare(comparable(theirs), comparable(expected))}
            report(results, {})
            verdicts.append(holds(results, {}) and results["C++"]["states"] > 100)

    if args.json:
        with open(args.json, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(measured, handle, indent=2)
            handle.write("\n")
    ok = bool(verdicts) and all(verdicts)
    print("\n{}: {}".format(args.rung, "HOLDS" if ok else "DOES NOT HOLD"))
    if differs:
        print("Documented differences: " + ", ".join(differs))
    print("Does not prove: " + rung["doesNotProve"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
