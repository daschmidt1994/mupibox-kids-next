// Logzeile fürs Weiterhören im Player: angeforderter Titel/Zeit und wo es gelandet ist.
// Run: node --test test/resume-log.test.js
const { test } = require('node:test')
const assert = require('node:assert/strict')
const { describeResumeRequest } = require('../src/resume-log.js')

test('Weiterhören: angeforderter Titel und Landung stehen in der Zeile', () => {
  const line = describeResumeRequest({
    skips: 6,
    positionMs: 168198,
    landedTitle: 'Max übernachtet bei Pauline - Teil 04',
    landedMs: 168400,
  })
  assert.equal(line, 'Weiterhören: Titel 7 bei 2:48 → gelandet: „Max übernachtet bei Pauline - Teil 04“ bei 2:48')
})

test('Weiterhören: ein einfacher Start (kein Sprung, kein seek) ergibt keine Zeile', () => {
  assert.equal(describeResumeRequest({ skips: 0, positionMs: 0, landedTitle: 'Intro', landedMs: 0 }), '')
})

test('Weiterhören: nur suchen ohne Titel der Landung', () => {
  assert.equal(describeResumeRequest({ skips: 1, positionMs: 4000 }), 'Weiterhören: Titel 2 bei 0:04')
})

test('Weiterhören: über eine Stunde', () => {
  assert.ok(describeResumeRequest({ skips: 0, positionMs: 3725000 }).includes('bei 1:02:05'))
})
