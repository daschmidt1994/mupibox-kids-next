// Logzeile fürs Weiterhören auf der Speichern-Seite (/api/addresume): Titel, Track und Stelle der gespeicherten Einträge.
import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { describeSavedResume } from './resume-log'

describe('describeSavedResume', () => {
  it('Spotify-Hörbuch: Albumtitel, Track und Zeit', () => {
    assert.equal(
      describeSavedResume({
        type: 'spotify',
        title: '02: Max geht nicht mit Fremden mit / Max übernachtet bei Pauline',
        resumespotifytrack_number: 8,
        resumespotifyprogress_ms: 4575,
      }),
      '„02: Max geht nicht mit Fremden mit / Max übernachtet bei Pauline“ Titel 8 bei 0:04',
    )
  })

  it('Spotify ohne Track/Zeit: keine Zeile', () => {
    assert.equal(describeSavedResume({ type: 'spotify', title: 'Conni' }), '')
  })

  it('lokales Album: Track und progressTime wie geliefert', () => {
    assert.equal(
      describeSavedResume({
        type: 'library',
        title: 'Conni geht zelten',
        resumelocalcurrentTracknr: 3,
        resumelocalprogressTime: '1:05',
      }),
      '„Conni geht zelten“ Titel 3 bei 1:05',
    )
  })
})
