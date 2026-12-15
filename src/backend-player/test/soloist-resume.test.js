// Weiterhören mit Soloist: die Box spielt das Album und springt N Titel weiter. Soloist lädt das Album nach dem play
// einen Moment ('buffering', oft dann 'idle') und beginnt danach wieder beim ersten Titel - Sprünge in dieser Zeit
// gehen verloren (15.12.2026, Jakobs Box: 6 Sprünge zu Titel 7, die ersten 4 verloren -> Titel 3).
// Run: node --test test/soloist-resume.test.js
const { test } = require('node:test')
const assert = require('node:assert/strict')
const soloist = require('../src/soloist-local.js')

const TRACKS = Array.from({ length: 14 }, (_, i) => ({ uri: `spotify:track:t${i + 1}`, name: `Titel ${i + 1}` }))

// a stand-in for Soloist's WebSocket: answers like the real one did in the box's log
function fakeSoloist({ loadMs = 60 } = {}) {
  const fake = { readyState: 1, index: null, seekedTo: null, commands: [] }
  let loading = false
  const emit = (m) => setImmediate(() => soloist._receive(m))
  fake.send = (json) => {
    const cmd = JSON.parse(json)
    fake.commands.push(cmd.command)
    emit({ type: 'command_result', command: cmd.command })
    if (cmd.command === 'play' && cmd.uri) {
      loading = true
      emit({ type: 'playback_changed', status: 'buffering' })
      // (the track it played before - a track is "there", so the play looks started)
      emit({ type: 'track_changed', item: TRACKS[2] })
      setTimeout(() => {
        loading = false
        fake.index = 0
        emit({ type: 'playback_changed', status: 'idle' })
        emit({ type: 'playback_changed', status: 'paused' })
        emit({ type: 'track_changed', item: TRACKS[0] })
        emit({ type: 'playback_changed', status: 'playing' })
      }, loadMs)
    } else if (cmd.command === 'skip_next') {
      // while loading: answered and a track reported, but the album starts at its first track afterwards anyway
      if (loading) emit({ type: 'track_changed', item: TRACKS[3] })
      else {
        fake.index++
        emit({ type: 'track_changed', item: TRACKS[fake.index] })
      }
    } else if (cmd.command === 'seek') fake.seekedTo = loading ? null : cmd.position_ms
  }
  soloist._socket(fake)
  return fake
}

test('Weiterhören: landet auf dem gespeicherten Titel, auch wenn Soloist das Album erst lädt', async () => {
  const fake = fakeSoloist()
  await soloist.api.play({ context_uri: 'spotify:album:conni01', offset: { position: 6 }, position_ms: 168198 })
  assert.equal(fake.index, 6, `Titel ${fake.index + 1} statt Titel 7`)
  assert.equal(fake.seekedTo, 168198)
})

test('Weiterhören: Soloist ohne Ladepause - springt gleich, ohne zu warten', async () => {
  const fake = fakeSoloist({ loadMs: 0 })
  const t0 = Date.now()
  await soloist.api.play({ context_uri: 'spotify:album:conni01', offset: { position: 2 }, position_ms: 1000 })
  assert.equal(fake.index, 2)
  assert.ok(Date.now() - t0 < 2000, 'wartete unnötig')
})

test('ohne Weiterhören-Stelle: play wartet nicht auf das Laden', async () => {
  const fake = fakeSoloist({ loadMs: 3000 })
  const t0 = Date.now()
  await soloist.api.play({ context_uri: 'spotify:album:conni01' })
  assert.deepEqual(fake.commands, ['play'])
  assert.ok(Date.now() - t0 < 1000, 'wartete unnötig')
})
