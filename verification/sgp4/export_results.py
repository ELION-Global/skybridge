"""export_results.py - write the SGP4 verification results as JSON for publication.

Reuses verify_sgp4.py's own parser and its compare() pass/fail logic, so the
published numbers can never disagree with the verification itself. Run it after
verify_sgp4.py's prerequisites exist (out/tcppver.out has been produced):

    python3 export_results.py results.json "GCC 13.2 (Linux)"
"""
import contextlib
import io
import json
import platform
import sys
from datetime import datetime, timezone

import verify_sgp4 as v


def per_satellite(ours, reference):
    """Max position difference per block, in file order, excluding the trailing duplicate."""
    ref = [b for b in reference if b[0] != v.TRAILING]
    rows = []
    for a, b in zip(ours, ref):
        if a[0] != b[0]:
            continue
        if a[0] == v.LYDDANE_SAT:
            common = [t for t in sorted(set(a[1]) & set(b[1])) if t <= v.LYDDANE_T]
            dr = max((max(abs(a[1][t][j] - b[1][t][j]) for j in range(3)) for t in common), default=0.0)
            rows.append({"satellite": a[0], "maxPositionKm": dr, "states": len(common), "lyddaneWindowOnly": True})
        else:
            dr, _, count, _ = v.diff(a[1], b[1])
            rows.append({"satellite": a[0], "maxPositionKm": dr, "states": count, "lyddaneWindowOnly": False})
    return rows


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "results.json"
    compiler = sys.argv[2] if len(sys.argv) > 2 else "unspecified"

    ours = v.parse(v.OURS)
    references = []
    satellites = {}
    for name, path in v.REFS:
        parsed = v.parse(path)
        with contextlib.redirect_stdout(io.StringIO()):
            ok, worst_r, worst_v, count = v.compare(ours, parsed, name)
        references.append({
            "name": name,
            "statesCompared": count,
            "maxPositionKm": worst_r,
            "maxVelocityKmS": worst_v,
            "pass": bool(ok),
        })
        for index, row in enumerate(per_satellite(ours, parsed)):
            entry = satellites.setdefault(index, {"satellite": row["satellite"], "lyddaneWindowOnly": row["lyddaneWindowOnly"], "maxPositionKm": {}})
            entry["maxPositionKm"][name] = row["maxPositionKm"]

    stopped_early = [{"satellite": b[0], "atMinutes": [t for t in b[2] if t is not None]} for b in ours if b[2]]
    result = {
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "build": {"compiler": compiler, "platform": platform.platform(), "python": platform.python_version()},
        "tolerance": {"positionKm": v.TOL_R, "velocityKmS": v.TOL_V},
        "ourBuild": {
            "blocks": len(ours),
            "distinctSatellites": len(set(b[0] for b in ours)),
            "stateVectors": sum(len(b[1]) for b in ours),
            "stoppedEarly": stopped_early,
        },
        "references": references,
        "satellites": [satellites[i] for i in sorted(satellites)],
        "lyddaneCase": {"satellite": v.LYDDANE_SAT, "documentedAfterMinutes": v.LYDDANE_T},
        "pass": all(r["pass"] for r in references) and all(r["statesCompared"] > 600 for r in references),
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print("wrote {} ({} references, overall {})".format(out_path, len(references), "PASS" if result["pass"] else "FAIL"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
