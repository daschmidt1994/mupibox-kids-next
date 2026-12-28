import assert from 'node:assert/strict'
import { describe, it } from 'node:test'
import { trackEntryFrom, trackIdFromLink } from './track-entry'

const FELIZ = {
  id: '0oPdaY4dXtc3ZsaG17V972',
  name: 'Feliz Navidad',
  artists: [{ id: 'a1', name: 'José Feliciano' }],
  album: {
    id: '4E8tfxh5YBsHLtTHA1tMTv',
    name: 'The Definite Best',
    images: [
      { url: 'https://i.scdn.co/image/640' },
      { url: 'https://i.scdn.co/image/300' },
      { url: 'https://i.scdn.co/image/64' },
    ],
  },
}

describe('trackEntryFrom', () => {
  it('makes an entry of the song alone, not of its album', () => {
    assert.deepEqual(trackEntryFrom(FELIZ), {
      type: 'spotify',
      trackid: '0oPdaY4dXtc3ZsaG17V972',
      spotify_url: 'https://open.spotify.com/track/0oPdaY4dXtc3ZsaG17V972',
      title: 'Feliz Navidad',
      artist: 'José Feliciano',
      cover: 'https://i.scdn.co/image/300',
    })
    assert.equal('id' in (trackEntryFrom(FELIZ) ?? {}), false, 'an id would make the display play the album')
  })

  it('names all artists, falls back to the album and leaves a missing cover out', () => {
    const e = trackEntryFrom({ ...FELIZ, artists: [{ name: 'A' }, { name: 'B' }], album: { name: 'X', images: [] } })
    assert.equal(e?.artist, 'A, B')
    assert.equal('cover' in (e ?? {}), false)
    assert.equal(trackEntryFrom({ ...FELIZ, artists: [], album: { name: 'Weihnachten' } })?.artist, 'Weihnachten')
  })

  it('refuses a song without a usable id', () => {
    assert.equal(trackEntryFrom({ ...FELIZ, id: '' }), null)
    assert.equal(trackEntryFrom({ ...FELIZ, id: '../x' }), null)
  })
})

describe('trackIdFromLink', () => {
  it('reads the links Spotify shares', () => {
    assert.equal(
      trackIdFromLink('https://open.spotify.com/track/0oPdaY4dXtc3ZsaG17V972?si=abc123'),
      '0oPdaY4dXtc3ZsaG17V972',
    )
    assert.equal(
      trackIdFromLink('https://open.spotify.com/intl-de/track/0oPdaY4dXtc3ZsaG17V972'),
      '0oPdaY4dXtc3ZsaG17V972',
    )
    assert.equal(trackIdFromLink('spotify:track:0oPdaY4dXtc3ZsaG17V972'), '0oPdaY4dXtc3ZsaG17V972')
  })

  it('is empty for everything else', () => {
    assert.equal(trackIdFromLink('https://open.spotify.com/album/4E8tfxh5YBsHLtTHA1tMTv'), '')
    assert.equal(trackIdFromLink('https://example.com/track/0oPdaY4dXtc3ZsaG17V972'), '')
  })
})
