"""check_output.py - does an SGP4 implementation reproduce the official reference files?

    python3 check_output.py OUTPUT --mode improved
    python3 check_output.py OUTPUT --against OTHER_OUTPUT

Exits 0 if every state agrees within tolerance and every case stops at the right step, and 1
otherwise. No judgement is involved. The output layout is described in conformance/README.md.
"""
import argparse
import os
import sys

import verify_sgp4 as v


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check SGP4 output against the official files.")
    parser.add_argument("output")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--mode", choices=v.MODES, help="compare with the official files run in this mode")
    target.add_argument("--against", help="compare with another output file (used for held-out cases)")
    args = parser.parse_args(argv)

    ours = v.parse(os.path.abspath(args.output))
    if args.mode:
        results = v.check(ours, args.mode)
    else:
        expected = v.parse(os.path.abspath(args.against))
        results = {"held-out": v.compare(ours, expected)}
        if not any(b[1] for b in expected):
            results["held-out"]["ok"] = False
            results["held-out"]["problems"].append("the comparison file has no states")
    for name, result in results.items():
        v.show(name, result)
    ok = bool(results) and all(r["ok"] for r in results.values())
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
