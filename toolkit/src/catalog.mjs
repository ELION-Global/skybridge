// Machine-readable catalogue of every toolkit function.
//
// Each entry states what the tool computes, its inputs and outputs with units,
// and the model assumptions. Humans read it as documentation; software (a UI,
// an API or an AI assistant) can use it to call the tool correctly and to show
// its assumptions next to every answer. The test suite fails if a catalogued
// function is missing or has no reference vectors.

export const CATALOG = [
  {
    module: 'orbits',
    function: 'circularSpeed',
    summary: 'Speed of a circular Earth orbit.',
    inputs: [{ name: 'altitudeKm', unit: 'km', description: 'Altitude above the equatorial radius' }],
    output: { unit: 'km/s', description: 'Circular orbital speed' },
    assumptions: ['Two-body point-mass Earth', 'Circular orbit'],
  },
  {
    module: 'orbits',
    function: 'orbitalPeriod',
    summary: 'Period of a circular Earth orbit.',
    inputs: [{ name: 'altitudeKm', unit: 'km', description: 'Altitude above the equatorial radius' }],
    output: { unit: 's', description: 'Orbital period' },
    assumptions: ['Two-body point-mass Earth', 'Circular orbit'],
  },
  {
    module: 'orbits',
    function: 'hohmannTransfer',
    summary: 'Two-impulse Hohmann transfer between circular, coplanar orbits.',
    inputs: [
      { name: 'fromAltitudeKm', unit: 'km', description: 'Initial circular orbit altitude' },
      { name: 'toAltitudeKm', unit: 'km', description: 'Final circular orbit altitude' },
    ],
    output: {
      unit: 'object',
      description:
        'departureDv and arrivalDv and totalDv (km/s), transferTime (s), semiMajorAxis (km)',
    },
    assumptions: ['Two-body point-mass Earth', 'Circular, coplanar orbits', 'Impulsive burns'],
  },
]
