// Whether Spotify is silent on the box (/local's spotifySilent, the play time): while Soloist plays, the display's
// Web Playback SDK plays nothing and reports "silent" - that must not count. Run: node --test test/spotify-silence.test.js
const { test } = require('node:test')
const assert = require('node:assert/strict')
const { spotifySilent } = require('../src/spotify-silence.js')

test('Soloist plays: not silent, although the display reports silent', () => {
  assert.equal(spotifySilent({ displaySilent: true, soloistReady: true, soloistStatus: 'playing' }), false)
  assert.equal(spotifySilent({ displaySilent: true, soloistReady: true, soloistStatus: 'buffering' }), false)
})

test('Soloist paused or stopped (also from a phone): silent', () => {
  assert.equal(spotifySilent({ displaySilent: false, soloistReady: true, soloistStatus: 'paused' }), true)
  assert.equal(spotifySilent({ displaySilent: true, soloistReady: true, soloistStatus: 'stopped' }), true)
})

test('Soloist logged in, its state not known yet: not taken as silent', () => {
  assert.equal(spotifySilent({ displaySilent: true, soloistReady: true, soloistStatus: null }), false)
})

test('without Soloist the display player tells it, as before', () => {
  assert.equal(spotifySilent({ displaySilent: true, soloistReady: false, soloistStatus: 'playing' }), true)
  assert.equal(spotifySilent({ displaySilent: false, soloistReady: false, soloistStatus: null }), false)
  assert.equal(spotifySilent({ displaySilent: undefined, soloistReady: false, soloistStatus: null }), false)
})

test('the player module: /local and the play time use it (no display silence while Soloist plays)', () => {
  const src = require('node:fs').readFileSync(require('node:path').join(__dirname, '../src/spotify-control.js'), 'utf8')
  assert.match(src, /require\('\.\/spotify-silence'\)/)
  // (the display's report is kept apart, not written into currentMeta directly)
  assert.doesNotMatch(src, /currentMeta\.spotifySilent = req\.params\.on/)
})
