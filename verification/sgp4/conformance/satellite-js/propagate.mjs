// Runs satellite.js on a file of element sets and writes the states in the layout of
// the official reference files (../README.md).   node propagate.mjs TLE_FILE OUT_FILE
import { readFileSync, writeFileSync } from 'node:fs'
import { sgp4, twoline2satrec } from 'satellite.js'

const [, , tleFile, outFile] = process.argv
const lines = readFileSync(tleFile, 'latin1')
  .split(/\r?\n/)
  .filter((line) => line.trim() && !line.startsWith('#'))
const out = []

const row = (minutes, { position: r, velocity: v }) =>
  [
    ...[minutes, r.x, r.y, r.z].map((n) => n.toFixed(8).padStart(17)),
    ...[v.x, v.y, v.z].map((n) => n.toFixed(9).padStart(12)),
  ].join(' ')
const failure = (minutes, code) => `# *** error: t:= ${minutes.toFixed(6)} *** code = ${code}`

for (let i = 0; i + 1 < lines.length; i += 2) {
  const satrec = twoline2satrec(lines[i], lines[i + 1])
  // The verification set carries the time span after column 69: start, stop, step, in minutes.
  const [start, stop, step] = lines[i + 1].slice(69).trim().split(/\s+/).map(Number)
  out.push(`${lines[i].slice(2, 7)} xx`)

  const epoch = sgp4(satrec, 0)
  if (!epoch) {
    out.push(failure(0, satrec.error))
    continue
  }
  out.push(row(0, epoch))
  let minutes = Math.abs(start) > 1e-8 ? start - step : start
  while (minutes < stop) {
    minutes = Math.min(minutes + step, stop)
    const state = sgp4(satrec, minutes)
    if (!state) {
      out.push(failure(minutes, satrec.error))
      break
    }
    out.push(row(minutes, state))
  }
}
writeFileSync(outFile, `${out.join('\n')}\n`)
