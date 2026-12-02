// Two-body orbital mechanics for circular, coplanar Earth orbits.
//
// Plain JavaScript (with JSDoc types): no build step, no dependencies, runs in
// browsers and Node.js. Every function is listed in ./catalog.mjs and
// verified against ../test-vectors/orbits.json.
// Units: kilometres, seconds, kilometres per second.

/** Earth's standard gravitational parameter, km^3/s^2 (WGS-84 / IERS). */
export const MU_EARTH = 398600.4418

/** Earth's equatorial radius, km (WGS-84). */
export const R_EARTH = 6378.137

/** Default parking-orbit altitude used for transfer estimates, km. */
export const PARKING_ALTITUDE_KM = 200

/**
 * Orbital radius (distance from Earth's centre) for an altitude.
 * @param {number} altitudeKm
 * @returns {number}
 */
export function radiusFromAltitude(altitudeKm) {
  return R_EARTH + altitudeKm
}

/**
 * Speed of a circular orbit, km/s.
 * @param {number} altitudeKm
 * @returns {number}
 */
export function circularSpeed(altitudeKm) {
  return Math.sqrt(MU_EARTH / radiusFromAltitude(altitudeKm))
}

/**
 * Period of a circular orbit, seconds.
 * @param {number} altitudeKm
 * @returns {number}
 */
export function orbitalPeriod(altitudeKm) {
  const r = radiusFromAltitude(altitudeKm)
  return 2 * Math.PI * Math.sqrt((r * r * r) / MU_EARTH)
}

/**
 * Two-impulse Hohmann transfer between circular, coplanar orbits.
 * @param {number} fromAltitudeKm
 * @param {number} toAltitudeKm
 * @returns {{ departureDv: number, arrivalDv: number, totalDv: number, transferTime: number, semiMajorAxis: number }}
 *   Delta-v magnitudes in km/s, transfer time in seconds, semi-major axis in km.
 */
export function hohmannTransfer(fromAltitudeKm, toAltitudeKm) {
  const r1 = radiusFromAltitude(fromAltitudeKm)
  const r2 = radiusFromAltitude(toAltitudeKm)
  const semiMajorAxis = (r1 + r2) / 2

  const v1 = Math.sqrt(MU_EARTH / r1)
  const v2 = Math.sqrt(MU_EARTH / r2)
  const transferAtR1 = Math.sqrt(MU_EARTH * (2 / r1 - 1 / semiMajorAxis))
  const transferAtR2 = Math.sqrt(MU_EARTH * (2 / r2 - 1 / semiMajorAxis))

  const departureDv = Math.abs(transferAtR1 - v1)
  const arrivalDv = Math.abs(v2 - transferAtR2)

  return {
    departureDv,
    arrivalDv,
    totalDv: departureDv + arrivalDv,
    transferTime: Math.PI * Math.sqrt(semiMajorAxis ** 3 / MU_EARTH),
    semiMajorAxis,
  }
}

/**
 * Map a 0..1 slider position to an altitude on a logarithmic scale, so low
 * orbits (where most spaceflight happens) get most of the slider travel.
 * @param {number} position 0..1
 * @param {number} minKm
 * @param {number} maxKm
 * @returns {number}
 */
export function altitudeFromSlider(position, minKm, maxKm) {
  const clamped = Math.min(1, Math.max(0, position))
  return minKm * Math.pow(maxKm / minKm, clamped)
}

/**
 * Inverse of {@link altitudeFromSlider}.
 * @param {number} altitudeKm
 * @param {number} minKm
 * @param {number} maxKm
 * @returns {number}
 */
export function sliderFromAltitude(altitudeKm, minKm, maxKm) {
  const clamped = Math.min(maxKm, Math.max(minKm, altitudeKm))
  return Math.log(clamped / minKm) / Math.log(maxKm / minKm)
}
