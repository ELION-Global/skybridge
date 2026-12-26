# AGENTS.md: SKYBRIDGE

For an AI working in this repository, and the person directing it. Everything here was true on
26 December 2026. If you find something that is not, fixing this file is a good contribution.

## Commands

```sh
# Orbit toolkit. Node 20.19.0 is what CI uses. No dependencies to install.
cd toolkit
npm test
node --test test/reference-vectors.test.mjs        # the only test file

# SGP4 harness. Python 3, standard library only.
cd verification/sgp4
python3 -m unittest test_checker                   # everything about the checker, under a second
python3 -m unittest test_checker.TheCheckerFails   # one class
python3 conformance/run_rung.py satellite-js       # one rung; needs Node and network access

# Only for the C++ build and for held-out cases: any C++11 compiler.
mkdir -p out
g++ -O2 -std=c++11 -Ivendor -o out/sgp4ver sgp4ver.cpp vendor/SGP4.cpp
./out/sgp4ver vendor/SGP4-VER.TLE out/afspc.out afspc
./out/sgp4ver vendor/SGP4-VER.TLE out/improved.out improved
python3 verify_sgp4.py
```

On Windows use `python` if `python3` is missing. CI runs all of this in
`.github/workflows/verify.yml`; if it is green, the change is correct as far as the checks go.

## Where things are

| Path | What |
|---|---|
| `toolkit/src/`, `toolkit/test-vectors/` | Orbit functions, and the cited values they must reproduce |
| `verification/sgp4/` | The SGP4 harness: start with its README |
| `verification/sgp4/conformance/` | One adapter per library. Most open tasks are here |
| `verification/sgp4/vendor/` | Vallado's code and the official files. Not ours |

## Never change without being asked to

- **Anything in `verification/sgp4/vendor/`.** Those files are byte-for-byte what CelesTrak
  publishes and CI compares their SHA-256. They are not covered by our licence.
  `vendor/ATTRIBUTION.md` says what each is, where it came from and on what terms. Copy its
  example whenever you add someone else's work: name, source, exact terms, hash.
- **A tolerance, or a published number.** If a check fails, the finding is that it failed.
  Widening a tolerance to get to green is the one thing that makes this repository worthless.
- **A case in a rung's `differs` list**, unless you state the measured difference and the reason.

## Agreement is not accuracy

This is the mistake you are most likely to make. This project made it too.

- The harness shows that implementations **agree** to about 0.0001 m.
- SGP4 itself is **accurate** to about 1,000 m at epoch, for a real TLE.

Never write that something here is "accurate to 0.1 mm", and never call these implementations
independent: they descend from the same code. Say "agrees with the official files to within ...".

## The five traps in the official test set

| Trap | If you miss it |
|---|---|
| Satellite 20413 is listed twice | Results keyed by number merge two runs |
| Fortran and MATLAB files are AFSPC mode, Java is improved mode | A correct port looks 0.96 km wrong at satellite 23599 |
| The MATLAB file's last line holds 24 rows | A line-by-line parser misreads it |
| Satellite 33334's row is a copy of 33333's | A port that correctly reports an error looks wrong |
| Four element sets are malformed | A strict parser rejects them before computing anything |

Evidence for each is in `verification/sgp4/README.md`. The first version of trap 2 was wrong for
three weeks because it was plausible and nobody tested the alternative. Test the alternative.

## In every pull request

1. What changed, and the command that shows it works.
2. **What it does not prove.** One honest sentence.
3. One deliberate mistake you tried, and that the check caught it.

Saying that you used an AI is welcome and never held against you. It is not required.

## Known problems

- There is no lint or formatting check here.
- Rungs pin one version of each library. Nothing tests newer versions automatically yet.
- SKYBRIDGE itself is a concept. The toolkit and the SGP4 harness are the working parts. Do not
  write that anything else exists.
