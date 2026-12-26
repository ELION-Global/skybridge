"""export_results.py - write the SGP4 check results as JSON for publication.

Uses verify_sgp4.py's own comparison, so the published numbers can never disagree with the
check. Run it after out/afspc.out and out/improved.out exist:

    python3 export_results.py results.json "GCC 13.2 (Linux)"
"""
import json
import platform
import sys
from datetime import datetime, timezone

import verify_sgp4 as v


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "results.json"
    compiler = sys.argv[2] if len(sys.argv) > 2 else "unspecified"

    ours = {mode: v.parse(path) for mode, path in v.OURS.items()}
    checked = {name: result for mode in v.MODES for name, result in v.check(ours[mode], mode).items()}
    modes = {name: mode for name, _, mode in v.REFS}

    satellites = []
    for index, block in enumerate(ours["afspc"]):
        satellites.append({
            "satellite": block[0],
            "maxPositionKm": {name: result["rows"][index]["maxPositionKm"] for name, result in checked.items()},
        })

    # Trap 2, measured: our own build in one mode against itself in the other.
    split = {}
    for a, b in zip(ours["afspc"], ours["improved"]):
        apart = {t: max(abs(a[1][t][j] - b[1][t][j]) for j in range(3)) for t in set(a[1]) & set(b[1])}
        apart = {t: d for t, d in apart.items() if d > v.TOL_R}
        if apart:
            split[a[0]] = {"rows": len(apart), "fromMinutes": min(apart), "maxPositionKm": max(apart.values())}

    result = {
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "build": {"compiler": compiler, "platform": platform.platform(), "python": platform.python_version()},
        "tolerance": {"positionKm": v.TOL_R, "velocityKmS": v.TOL_V},
        "ourBuild": {
            "blocks": len(ours["afspc"]),
            "distinctSatellites": len(set(b[0] for b in ours["afspc"])),
            "stateVectors": sum(len(b[1]) for b in ours["afspc"]),
            "stoppedEarly": [{"satellite": b[0], "atMinutes": b[2]} for b in ours["afspc"] if b[2]],
        },
        "references": [{
            "name": name,
            "mode": modes[name],
            "statesCompared": r["states"],
            "maxPositionKm": r["maxPositionKm"],
            "maxVelocityKmS": r["maxVelocityKmS"],
            "pass": r["ok"],
        } for name, r in checked.items()],
        "satellites": satellites,
        "modeSplit": split,
        "pass": all(r["ok"] for r in checked.values()),
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print("wrote {} ({} references, overall {})".format(
        out_path, len(checked), "PASS" if result["pass"] else "FAIL"))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
