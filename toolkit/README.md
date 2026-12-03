# SKYBRIDGE Mission Toolkit

Validated orbital-mechanics tools for SKYBRIDGE: small, dependency-free functions that
engineers can trust, inspect and build on. The same code powers the interactive
[Orbit Explorer](https://elion-global.github.io/elion-web/#orbit-explorer) on the ELION site.

**Status: v0.1, early.** Two-body circular orbits and Hohmann transfers today. Everything
else is open work. See [the toolkit tasks](https://github.com/ELION-Global/skybridge/issues?q=is%3Aissue+is%3Aopen+label%3A%22area%3A+toolkit%22).

## The contract: every tool proves itself

A function is part of the toolkit only when all of these hold, and CI enforces them:

1. **It is in the catalogue** ([`src/catalog.mjs`](src/catalog.mjs)) with its inputs, output,
   units and model assumptions. People read it as documentation; software (a UI, an API or
   an AI assistant) uses it to call the tool correctly and to show its assumptions next to
   every answer.
2. **It has reference vectors** in [`test-vectors/`](test-vectors/): input, expected output,
   tolerance, unit and a **cited source** for the expected value. A catalogued function
   without a vector fails the build.
3. **Expected values are independent of the implementation.** Take them from a published
   worked example, a physical identity (a geostationary period is one sidereal day) or an
   independent calculation, and say which. Never paste the function's own output.

The vectors are plain JSON so that ports to other languages (Python next) must pass the
exact same file.

## Use it

```js
import { hohmannTransfer, orbitalPeriod } from './src/orbits.mjs'

const transfer = hohmannTransfer(300, 35786)   // 300 km LEO to GEO
transfer.totalDv        // ≈ 3.893 km/s
orbitalPeriod(35786)    // ≈ 86164 s, one sidereal day
```

Units: kilometres, seconds and kilometres per second. Constants: μ = 398600.4418 km³/s²
and R⊕ = 6378.137 km (WGS-84).

## Run the tests

```sh
cd toolkit
npm test        # Node.js 20+, nothing to install
```

## Add a tool

1. Pick an [open toolkit task](https://github.com/ELION-Global/skybridge/issues?q=is%3Aissue+is%3Aopen+label%3A%22area%3A+toolkit%22)
   and comment that you are taking it.
2. Write the reference vectors **first**, with sources.
3. Implement the function (plain JavaScript with JSDoc types, no dependencies).
4. Add its catalogue entry, run `npm test`, and open a pull request.

## Related

- [`../verification/sgp4`](../verification/sgp4): a harness that checks an SGP4 build against
  the reference outputs published with AIAA 2006-6753, and handles three traps in that test
  set; rerun in CI on every change.
