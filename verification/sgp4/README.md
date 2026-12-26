# SGP4: five traps in the official test set, and a harness that handles them

The verification set published with Vallado et al., *Revisiting Spacetrack Report #3*
(AIAA 2006-6753), is how SGP4 builds and ports are checked. Five properties of it make a
straightforward comparison go wrong. They are documented here, each is asserted by a test
([`test_checker.py`](test_checker.py)), and the harness handles all five.

**Testing your own implementation?** Go to [`conformance/`](conformance/).

## The five traps

1. **Satellite 20413 is listed twice.** The elements are identical; only the time span differs
   (1,440 to 4,320 minutes, then 1,844,000 to 1,845,100). Key results by satellite number and
   the two runs silently merge. *Compare in file order.*

2. **The reference files were not all run in the same mode.** SGP4 has two operation modes,
   AFSPC and improved. The Fortran and MATLAB files follow AFSPC mode; the Java file follows
   improved mode. The `.out` files carry no label, but the publisher does say which: see
   [where the modes are stated](#where-the-modes-are-stated). Only satellite 23599 shows it:
   from t = 420 minutes, 16 rows differ by up to 0.960 km. In AFSPC mode its position jumps by
   about 0.9 km at t = 419.5 minutes, where the node angle passes below zero and is wrapped to
   360°; in improved mode the track is smooth. *Compare each file with output produced in its
   own mode.*

3. **The MATLAB file ends with one 2,568-character line** holding 24 more rows of satellite
   08195, which repeat rows already in the file. *Do not expect one row per line.*

4. **The only row for satellite 33334 is not its own.** The case fails at epoch, but all three
   files print a row for it: satellite 33333's last row, digit for digit, left over in the
   driver's variables. A correct implementation reports an error there and looks wrong.
   *Expect no state for 33334.*

5. **Four of the 33 element sets are malformed.** Five lines of 33333, 33334 and 33335 have
   wrong checksums, and 11801 has a blank ephemeris type. Strict parsers reject them. Neither
   field enters the computation. *Repair the checksums, or a strict library fails before it
   starts.*

That leaves 33 cases and **665 real states**.

### Correction, 26 December 2026

Until this date this page said there were three traps, and explained trap 2 wrongly. It said
the Java file showed a known bug at satellite 23599 and that a correct build would differ from
it. The reverse is closer to the truth: the jump is in AFSPC mode, which our own build and the
Fortran and MATLAB files use, and the Java file is the smooth one. We found it when
satellite.js, which runs in improved mode, matched the Java file exactly. We also counted the
stale row of trap 4 as a real state (666 instead of 665), and said the 1 cm tolerance was the
limit of the printed digits, which it is not.

**A second correction, the same day.** We then wrote that nothing says which file is in which
mode. That was wrong too: the publisher says so, in the places listed below. We had read the
output files and not the paper's revisions or the Java source. We also wrote that we did not
know what `Lyddane bug at > 280.5 min for AcTan()` in the official input file refers to. The
paper discusses this satellite (page 7 and Figure 2): we read the comment as describing the
original 1980 code's own `ACTAN` function, a related but different effect. We have not
reproduced it.

### Where the modes are stated

- **C++.** AIAA 2006-6753 Appendix E, from Rev 1 on: the printed listing was "run using the 'a'
  option to best emulate AFSPC operation", and satellite 23599 "had small changes as a result of
  the consistency with AFSPC option". The original 2006 paper prints the other values.
- **MATLAB.** `sgp4_CodeReadme.pdf` in the official ZIP says to enter "a", then compare with
  `tmatverDec2015.out`.
- **Java.** `SGP4verification.java`, inside `sgp4/java/JAVA SGP4 v2.allow` (a ZIP archive) in the
  official ZIP, writes `java_sgp4_ver.out` with `OPSMODE_IMPROVED`.
- **Fortran.** We have not found it stated for `tforverf.out` itself; it matches AFSPC mode in
  every row.

## Results

Vallado's C++, built here without modification, against each file in that file's own mode:

| Reference | Mode | States | Max difference, Linux | Max difference, Windows | Result |
|---|---|---:|---:|---:|---|
| Fortran | AFSPC | 665 | 9.0 × 10⁻⁸ km (0.09 mm) | 7.0 × 10⁻⁸ km (0.07 mm) | PASS |
| MATLAB | AFSPC | 665 | 1.2 × 10⁻⁷ km (0.12 mm) | 3.0 × 10⁻⁸ km (0.03 mm) | PASS |
| Java | improved | 665 | 1.2 × 10⁻⁷ km (0.12 mm) | 3.0 × 10⁻⁸ km (0.03 mm) | PASS |

Velocities agree to every printed digit. Both platforms run in CI on every change (GCC 15.2 and
MinGW-w64 GCC 15.2 for this table).

**Tolerance: 10⁻⁵ km (1 cm) and 10⁻⁸ km/s.** Why those numbers: correct implementations in the
same mode differ by up to 1.2 × 10⁻⁷ km, from rounding and maths libraries. The subtlest real
mistake we measured, using the superseded WGS-72 constants, moves the worst case by
1.9 × 10⁻³ km. One centimetre is about 80 times above the first and 190 times below the second.

## What this does not prove

**It is not a measure of SGP4's accuracy.** A position from a real TLE is typically about a
kilometre from the satellite at epoch, and drifts from there. Agreement to 0.1 mm and accuracy
to 1 km differ by about seven powers of ten and are different things. (See AIAA 2006-6753 and
the [Skyfield documentation](https://rhodesmill.org/skyfield/earth-satellites.html).)

**It is not independent confirmation of the algorithm.** The C++, Fortran, MATLAB and Java
versions were published together and share a lineage. An error common to all of them would not
be caught.

## Run it

A C++11 compiler and Python 3 (standard library only):

```sh
cd verification/sgp4
python3 -m unittest test_checker          # the checker, and the five traps
mkdir -p out
g++ -O2 -std=c++11 -Ivendor -o out/sgp4ver sgp4ver.cpp vendor/SGP4.cpp
./out/sgp4ver vendor/SGP4-VER.TLE out/afspc.out afspc
./out/sgp4ver vendor/SGP4-VER.TLE out/improved.out improved
python3 verify_sgp4.py                    # exits 0 only if everything agrees
```

## Files

| File | What it is |
|---|---|
| `verify_sgp4.py` | Parser, comparison and tolerances; as a script, checks our C++ build |
| `check_output.py` | Checks any implementation's output file |
| `conformance/` | One small adapter per library, run and judged by CI |
| `make_heldout.py` | Element sets whose answers are published nowhere |
| `sgp4ver.cpp` | Portable driver; the official `TestSGP4.cpp` needs MSVC |
| `test_checker.py` | Tests of all of the above |
| `vendor/` | Vallado's files, unmodified, **not** Apache-2.0: see [`vendor/ATTRIBUTION.md`](vendor/ATTRIBUTION.md) |

The harness was written by [@JISSAL-GIGI](https://github.com/JISSAL-GIGI), first for
SpectrumGuard-3U, a CubeSat RF-monitoring payload project. Apache-2.0.
