// Runs every reference vector in ../test-vectors against ../src and enforces
// the toolkit contract: every catalogued function exists and is covered by at
// least one reference vector, and every vector names a catalogued function.

import assert from 'node:assert/strict'
import { readdir, readFile } from 'node:fs/promises'
import test from 'node:test'
import { CATALOG } from '../src/catalog.mjs'

const vectorsDirectory = new URL('../test-vectors/', import.meta.url)
const vectorFiles = (await readdir(vectorsDirectory)).filter((name) => name.endsWith('.json'))
const suites = await Promise.all(
  vectorFiles.map(async (name) => JSON.parse(await readFile(new URL(name, vectorsDirectory), 'utf8'))),
)

const modules = new Map()
for (const suite of suites) {
  modules.set(suite.module, await import(new URL(`../src/${suite.module}.mjs`, import.meta.url)))
}

for (const suite of suites) {
  const implementation = modules.get(suite.module)

  for (const vector of suite.vectors) {
    test(`${vector.id} ${suite.module}.${vector.function}(${vector.args.join(', ')})${vector.field ? `.${vector.field}` : ''}`, () => {
      const fn = implementation[vector.function]
      assert.equal(typeof fn, 'function', `${suite.module}.${vector.function} is not exported`)
      const raw = fn(...vector.args)
      const actual = vector.field ? raw[vector.field] : raw
      assert.equal(typeof actual, 'number', 'result must be a number')
      assert.ok(
        Math.abs(actual - vector.expect) <= vector.tolerance,
        `expected ${vector.expect} ± ${vector.tolerance} ${vector.unit}, got ${actual}\nsource: ${vector.source}`,
      )
    })
  }
}

test('every catalogued function is exported and has at least one reference vector', () => {
  for (const entry of CATALOG) {
    const implementation = modules.get(entry.module)
    assert.ok(implementation, `no reference vectors exist for module "${entry.module}"`)
    assert.equal(typeof implementation[entry.function], 'function', `${entry.module}.${entry.function} is not exported`)
    const covered = suites.some(
      (suite) => suite.module === entry.module && suite.vectors.some((vector) => vector.function === entry.function),
    )
    assert.ok(covered, `${entry.module}.${entry.function} has no reference vector`)
  }
})

test('every reference vector targets a catalogued function and cites a source', () => {
  const ids = new Set()
  for (const suite of suites) {
    for (const vector of suite.vectors) {
      assert.ok(!ids.has(vector.id), `duplicate vector id ${vector.id}`)
      ids.add(vector.id)
      assert.ok(
        CATALOG.some((entry) => entry.module === suite.module && entry.function === vector.function),
        `${vector.id}: ${suite.module}.${vector.function} is not in the catalogue`,
      )
      assert.ok(vector.source && vector.source.length > 10, `${vector.id}: cite where the expected value comes from`)
      assert.ok(vector.tolerance >= 0, `${vector.id}: tolerance must be non-negative`)
    }
  }
})

test('every catalogue entry is complete enough to generate a tool page', () => {
  const ids = new Set()
  const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/
  for (const entry of CATALOG) {
    const where = `${entry.module}.${entry.function}`
    assert.match(entry.id ?? '', slug, `${where}: id must be a lowercase slug`)
    assert.ok(!ids.has(entry.id), `${where}: duplicate id ${entry.id}`)
    ids.add(entry.id)
    for (const key of ['title', 'domain', 'summary']) {
      assert.ok(typeof entry[key] === 'string' && entry[key].length > 2, `${where}: missing ${key}`)
    }
    assert.ok(Array.isArray(entry.equations) && entry.equations.length > 0, `${where}: needs at least one equation`)
    assert.ok(Array.isArray(entry.assumptions) && entry.assumptions.length > 0, `${where}: list its assumptions`)
    assert.ok(entry.inputs.length > 0, `${where}: needs inputs`)
    for (const input of entry.inputs) {
      for (const key of ['name', 'label', 'unit']) {
        assert.ok(typeof input[key] === 'string' && input[key].length > 0, `${where}.${input.name}: missing ${key}`)
      }
      assert.ok(input.min <= input.default && input.default <= input.max, `${where}.${input.name}: default must lie within [min, max]`)
    }
    assert.ok(entry.output.label && entry.output.unit, `${where}: output needs a label and unit`)
    if (entry.output.unit === 'object') {
      assert.ok(entry.output.fields?.length > 0, `${where}: object output must list its fields`)
      const sample = modules.get(entry.module)[entry.function](...entry.inputs.map((input) => input.default))
      for (const field of entry.output.fields) {
        assert.equal(typeof sample[field.name], 'number', `${where}: field ${field.name} is not returned`)
      }
    }
  }
})
