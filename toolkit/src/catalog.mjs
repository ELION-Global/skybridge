// Machine-readable catalogue of every toolkit function.
//
// Each entry states what the tool computes, its inputs and outputs with units,
// valid input ranges, the governing equations (LaTeX) and the model
// assumptions. Humans read it as documentation; software (the ELION website,
// an API or an AI assistant) uses it to build a calculator, call the tool
// correctly and show its assumptions next to every answer. The ELION website
// generates one page per entry automatically.
//
// The test suite fails if a catalogued function is missing, has no reference
// vectors, or has an incomplete or inconsistent entry.

export const CATALOG = [
  {
    id: 'circular-orbit-speed',
    module: 'orbits',
    function: 'circularSpeed',
    title: 'Circular orbit speed',
    domain: 'Orbits',
    summary: 'How fast a satellite must travel to stay in a circular orbit at a given altitude.',
    inputs: [
      {
        name: 'altitudeKm',
        label: 'Altitude',
        unit: 'km',
        description: 'Altitude above the equatorial radius',
        default: 400,
        min: 0,
        max: 400000,
      },
    ],
    output: { label: 'Orbital speed', unit: 'km/s', description: 'Circular orbital speed' },
    equations: ['r = R_\\oplus + h', 'v = \\sqrt{\\dfrac{\\mu}{r}}'],
    assumptions: ['Two-body point-mass Earth', 'Circular orbit'],
  },
  {
    id: 'orbital-period',
    module: 'orbits',
    function: 'orbitalPeriod',
    title: 'Orbital period',
    domain: 'Orbits',
    summary: 'How long one full orbit takes at a given altitude.',
    inputs: [
      {
        name: 'altitudeKm',
        label: 'Altitude',
        unit: 'km',
        description: 'Altitude above the equatorial radius',
        default: 400,
        min: 0,
        max: 400000,
      },
    ],
    output: { label: 'Orbital period', unit: 's', description: 'Orbital period' },
    equations: ['r = R_\\oplus + h', 'T = 2\\pi\\sqrt{\\dfrac{r^3}{\\mu}}'],
    assumptions: ['Two-body point-mass Earth', 'Circular orbit'],
  },
  {
    id: 'hohmann-transfer',
    module: 'orbits',
    function: 'hohmannTransfer',
    title: 'Hohmann transfer',
    domain: 'Transfers',
    summary: 'The classic two-burn transfer between two circular, coplanar orbits: burn budget and flight time.',
    inputs: [
      {
        name: 'fromAltitudeKm',
        label: 'Initial orbit altitude',
        unit: 'km',
        description: 'Altitude of the starting circular orbit',
        default: 300,
        min: 0,
        max: 400000,
      },
      {
        name: 'toAltitudeKm',
        label: 'Target orbit altitude',
        unit: 'km',
        description: 'Altitude of the destination circular orbit',
        default: 35786,
        min: 0,
        max: 400000,
      },
    ],
    output: {
      label: 'Transfer',
      unit: 'object',
      description: 'Burns, total delta-v, transfer time and transfer-orbit size',
      fields: [
        { name: 'departureDv', label: 'Departure burn', unit: 'km/s' },
        { name: 'arrivalDv', label: 'Arrival burn', unit: 'km/s' },
        { name: 'totalDv', label: 'Total delta-v', unit: 'km/s' },
        { name: 'transferTime', label: 'Transfer time', unit: 's' },
        { name: 'semiMajorAxis', label: 'Transfer semi-major axis', unit: 'km' },
      ],
    },
    equations: [
      'a_t = \\dfrac{r_1 + r_2}{2}',
      '\\Delta v_1 = \\sqrt{\\mu\\left(\\dfrac{2}{r_1} - \\dfrac{1}{a_t}\\right)} - \\sqrt{\\dfrac{\\mu}{r_1}}',
      '\\Delta v_2 = \\sqrt{\\dfrac{\\mu}{r_2}} - \\sqrt{\\mu\\left(\\dfrac{2}{r_2} - \\dfrac{1}{a_t}\\right)}',
      't_{transfer} = \\pi\\sqrt{\\dfrac{a_t^3}{\\mu}}',
    ],
    assumptions: ['Two-body point-mass Earth', 'Circular, coplanar orbits', 'Impulsive burns'],
  },
]
