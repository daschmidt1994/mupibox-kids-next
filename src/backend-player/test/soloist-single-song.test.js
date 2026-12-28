// Ein einzelnes Lied der Bibliothek (spotify:track:<id>): nur dieses Lied spielt. Spotify hängt an ein Lied ohne Album
// selbst fremde Lieder an (Autoplay) - der Player pausiert, sobald ein anderes Lied kommt.
// Run: node --test test/soloist-single-song.test.js
const { test } = require('node:test')
const assert = require('node:assert/strict')
const soloist = require('../src/soloist-local.js')

const SONG = { uri: 'spotify:track:feliz', name: 'Feliz Navidad' }
const BEFORE = { uri: 'spotify:track:vorher', name: 'Das Lied davor' }
const AUTOPLAY = { uri: 'spotify:track:fremd', name: 'Ein fremdes Lied' }
const ALBUM = Array.from({ length: 3 }, (_, i) => ({ uri: `spotify:track:a${i + 1}`, name: `Titel ${i + 1}` }))

function fakeSoloist(first) {
  const fake = { readyState: 1, commands: [] }
  const emit = (m) => setImmediate(() => soloist._receive(m))
  fake.emit = emit
  fake.send = (json) => {
    const cmd = JSON.parse(json)
    fake.commands.push(cmd.command)
    emit({ type: 'command_result', command: cmd.command })
    if (cmd.command === 'play' && cmd.uri) {
      emit({ type: 'playback_changed', status: 'buffering' })
      // (the song it played before, right after the play - seen in the box's log)
      emit({ type: 'track_changed', item: BEFORE })
      setTimeout(() => {
        emit({ type: 'playback_changed', status: 'playing' })
        emit({ type: 'track_changed', item: first })
      }, 30)
    }
  }
  soloist._socket(fake)
  return fake
}

const tick = (ms) => new Promise((r) => setTimeout(r, ms))

test('Einzelnes Lied: der Player pausiert, wenn Spotify danach ein fremdes Lied spielt', async () => {
  const fake = fakeSoloist(SONG)
  await soloist.api.play({ uris: [SONG.uri] })
  await tick(80)
  assert.ok(!fake.commands.includes('pause'), 'pausierte schon beim Start (das Lied davor)')
  fake.emit({ type: 'track_changed', item: AUTOPLAY })
  await tick(30)
  assert.equal(fake.commands.filter((c) => c === 'pause').length, 1, 'fremdes Lied lief weiter')
})

test('Einzelnes Lied: dieselben Meldungen zum Lied selbst lösen keine Pause aus', async () => {
  const fake = fakeSoloist(SONG)
  await soloist.api.play({ uris: [SONG.uri] })
  await tick(80)
  fake.emit({ type: 'track_changed', item: SONG })
  await tick(30)
  assert.ok(!fake.commands.includes('pause'))
})

test('Album: ein Titelwechsel pausiert nicht', async () => {
  const fake = fakeSoloist(ALBUM[0])
  await soloist.api.play({ context_uri: 'spotify:album:weihnachten' })
  await tick(80)
  fake.emit({ type: 'track_changed', item: ALBUM[1] })
  fake.emit({ type: 'track_changed', item: ALBUM[2] })
  await tick(30)
  assert.ok(!fake.commands.includes('pause'))
})

test('Nach einem einzelnen Lied pausiert ein danach gestartetes Album nicht', async () => {
  let fake = fakeSoloist(SONG)
  await soloist.api.play({ uris: [SONG.uri] })
  await tick(80)
  fake = fakeSoloist(ALBUM[0])
  await soloist.api.play({ context_uri: 'spotify:album:weihnachten' })
  await tick(80)
  fake.emit({ type: 'track_changed', item: ALBUM[1] })
  await tick(30)
  assert.ok(!fake.commands.includes('pause'))
})
