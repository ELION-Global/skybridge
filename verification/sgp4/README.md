# SGP4 build verification against the AIAA 2006-6753 reference outputs

The official SGP4 verification set, published with Vallado et al., *Revisiting Spacetrack
Report #3* (AIAA 2006-6753), is how SGP4 builds and ports are checked. It has three
properties that make a straightforward comparison go wrong. This directory documents them
and provides a harness that handles each one. That knowledge, rather than the agreement
figures further down, is the useful part.

## Three traps in the official test set

Each of these was confirmed against the files in [`vendor/`](vendor/), which are the
official files, unmodified.

1. **Satellite 20413 appears twice.** Both entries in `SGP4-VER.TLE` carry identical element
   sets; they differ only in the time span requested: 1,440 to 4,320 minutes in 120-minute
   steps, then 1,844,000 to 1,845,100 minutes in 5-minute steps (where the second run stops
   early, at 1,844,345 minutes, by design). Keying results by satellite number silently merges
   the two runs into one. The harness compares blocks in file order instead.

2. **Satellite 23599 exists to expose the Lyddane/AcTan quadrant bug.** The comment line above
   it in `SGP4-VER.TLE` reads `Lyddane bug at > 280.5 min for AcTan()`. A reference that differs
   from a correct build after 280.5 minutes is showing the bug the case was written to expose,
   not a fault in the build. In this suite the Java reference differs at 16 points, the earliest
   at t = 420 minutes, by up to 0.96 km; the Fortran and MATLAB references do not differ. The
   harness reports these points separately from the pass/fail total and fails if any of them
   falls at or before 280.5 minutes.

3. **The MATLAB reference file ends with one unbroken line.** The last line of
   `tmatverDec2015.out` is 2,568 characters long and holds 24 rows: satellite 08195's ephemeris
   from t = 120 to 2,880 minutes, duplicating rows already present earlier in the file (every
   row except the epoch row). A parser that expects one row per line mis-reads it. The harness parses it separately and checks it against satellite 08195
   rather than merging it.

## What the harness does

- `sgp4ver.cpp` is a portable replacement for the MSVC-only official `TestSGP4.cpp` driver. It
  calls the vendored SGP4 functions without modification and reproduces the official driver
  loop: WGS-72 gravity and AFSPC operation mode, as the official driver uses.
- `verify_sgp4.py` (Python 3, standard library only) compares every state vector, block by
  block in file order, against each reference: position, velocity, the number of rows, and
  the step at which each deliberately decaying or invalid case stops (error codes 1, 4 and 6).
- Tolerance: 1 × 10⁻⁵ km in position and 1 × 10⁻⁸ km/s in velocity, which is the limit of the
  8 and 9 decimal digits the reference files publish. The script exits with code 0 only if
  every comparison passes.
- The suite runs on Linux (GCC, in CI on every change) and on Windows (MinGW-w64 GCC). Running
  it on both catches compiler and maths-library differences, which show up as different
  last-digit rounding in the printed output.

## What the agreement shows, and what it does not

The C++ build is compared, state vector by state vector, with the official Fortran, MATLAB
and Java outputs published alongside it in AIAA 2006-6753.

These four implementations share an algorithm and a lineage — they were published together
as companion code to the same paper. Agreement between them demonstrates that this build is
numerically correct: it catches build errors, compiler and maths-library differences, and
porting mistakes. It is not independent confirmation of the algorithm, and an error common
to the lineage would not be caught here.

What this does not measure: SGP4's accuracy. A position propagated from a published TLE is
typically around a kilometre from the true position at epoch, and the error grows from
there. The sub-millimetre figures below describe agreement between implementations, not
knowledge of where a satellite actually is. The two differ by roughly seven orders of
magnitude. (For the accuracy figure, see AIAA 2006-6753 and the
[Skyfield documentation](https://rhodesmill.org/skyfield/earth-satellites.html).)

| Reference | State vectors compared | Max position difference, Linux (GCC, CI) | Max position difference, Windows (MinGW-w64 GCC) | Max velocity difference | Result |
|---|---:|---:|---:|---:|---|
| Fortran | 666 | 9.0 × 10⁻⁸ km (0.09 mm) | 7.0 × 10⁻⁸ km (0.07 mm) | 0 | PASS |
| MATLAB | 666 | 1.2 × 10⁻⁷ km (0.12 mm) | 0 | 0 | PASS |
| Java | 650 | 1.2 × 10⁻⁷ km (0.12 mm) | 1.0 × 10⁻⁸ km (0.01 mm) | 0 | PASS |

The platform differences are last-digit rounding in the 8-decimal printed output. Every
figure is at least 80 times inside the tolerance. Where a case is meant to decay or fail, the
build stops at exactly the same step as every reference.

## Run it yourself

Requirements: a C++11 compiler and Python 3 (standard library only).

```sh
cd verification/sgp4
mkdir -p out
g++ -O2 -std=c++11 -Ivendor -o sgp4ver sgp4ver.cpp vendor/SGP4.cpp
./sgp4ver vendor/SGP4-VER.TLE out/tcppver.out
python3 verify_sgp4.py
```

## Files

| File | Author | License |
|---|---|---|
| `sgp4ver.cpp` | Jissal Gigi ([@JISSAL-GIGI](https://github.com/JISSAL-GIGI)) | Apache-2.0 |
| `verify_sgp4.py` | Jissal Gigi ([@JISSAL-GIGI](https://github.com/JISSAL-GIGI)) | Apache-2.0 |
| `vendor/*` | David A. Vallado et al. | No license, free use with citation ([details](vendor/ATTRIBUTION.md)) |

## Where this came from

The harness was written by [@JISSAL-GIGI](https://github.com/JISSAL-GIGI) for
SpectrumGuard-3U, a CubeSat RF-monitoring payload project, where satellite positions from
SGP4 are used to attribute detected emissions to catalogued objects. It is contributed
here as a general tool for anyone checking an SGP4 build against the official test set.

## Ideas for contributors

- Run the same harness against other SGP4 implementations (for example the `sgp4` Python
  package or `satellite.js`) and publish the comparison.
- Add the improved (`'i'`) operation mode as a second checked configuration.
