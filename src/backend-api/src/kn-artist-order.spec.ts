// KN: the order of the artist subscriptions in the Smart-Sync (spotify-sync/artist-order.ts) - complete lists first,
// then new artists, then lists still being asked (shortest rest first) - and what the album store tells for it.
import assert from 'node:assert/strict'
import * as fs from 'node:fs'
import * as os from 'node:os'
import * as path from 'node:path'
import { after, before, describe, it } from 'node:test'

// (the store keeps its files under cache/ of the working directory, read when it is loaded)
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'kn-artist-order-'))
const cwd = process.cwd()
process.chdir(dir)

type Order = typeof import('./spotify-sync/artist-order')
type Store = typeof import('./artist-albums-store')
let order: Order
let store: Store

const albums = (n: number) => Array.from({ length: n }, (_, i) => ({ id: `a${i}` }))
function keep(file: string, kept: unknown) {
  fs.mkdirSync(path.join(dir, 'cache', 'artist-albums'), { recursive: true })
  fs.writeFileSync(path.join(dir, 'cache', 'artist-albums', file), JSON.stringify(kept))
}

before(async () => {
  const now = Date.now()
  // Julia's box, 13.12.2026: Bibi Blocksberg's list asked anew (70 of 249), the others complete, two new artists
  keep('bobo_album.json', { albums: albums(36), total: 36, fullAt: now - 1000 })
  keep('bibi_album.json', {
    albums: albums(247),
    total: 247,
    fullAt: now - 1000,
    progress: { albums: albums(70), total: 249, next: 70, startedAt: now - 1000 },
  })
  keep('tina_album.json', { albums: albums(182), total: 182, fullAt: now - 1000 })
  keep('leo_album.json', {
    albums: [],
    total: 0,
    fullAt: 0,
    progress: { albums: albums(10), total: 30, next: 10, startedAt: now - 1000 },
  })
  // (a list begun more than 3 days ago starts over - as nothing kept)
  keep('old_album.json', {
    albums: [],
    total: 0,
    fullAt: 0,
    progress: { albums: albums(10), total: 30, next: 10, startedAt: now - 4 * 24 * 3600 * 1000 },
  })
  // (complete, but its time for the whole list again is over: all of it to ask)
  keep('due_album.json', { albums: albums(20), total: 20, fullAt: now - 60 * 24 * 3600 * 1000 })
  order = await import('./spotify-sync/artist-order')
  store = await import('./artist-albums-store')
})
after(() => {
  process.chdir(cwd)
  fs.rmSync(dir, { recursive: true, force: true })
})

describe('artistAlbumsRemaining', () => {
  it('complete: 0, new: undefined, being asked: what is left', () => {
    assert.equal(store.artistAlbumsRemaining('bobo', 'album'), 0)
    assert.equal(store.artistAlbumsRemaining('wieso', 'album'), undefined)
    assert.equal(store.artistAlbumsRemaining('bibi', 'album'), 179)
    assert.equal(store.artistAlbumsRemaining('leo', 'album'), 20)
    assert.equal(store.artistAlbumsRemaining('old', 'album'), undefined)
    assert.equal(store.artistAlbumsRemaining('due', 'album'), 20)
    // (another group of albums is another list)
    assert.equal(store.artistAlbumsRemaining('bobo', 'album,single'), undefined)
  })
})

describe('orderArtistSubscriptions', () => {
  it('new artists no longer wait behind a big list being asked', () => {
    const subs = [{ id: 'bobo' }, { id: 'bibi' }, { id: 'tina' }, { id: 'leo' }, { id: 'wieso' }, { id: 'wasistwas' }]
    const got = order.orderArtistSubscriptions(subs, store.artistAlbumsRemaining).map((s) => s.id)
    assert.deepEqual(got, ['bobo', 'tina', 'wieso', 'wasistwas', 'leo', 'bibi'])
  })

  it('all complete: the parents order stays', () => {
    const subs = [{ id: 'tina' }, { id: 'bobo' }]
    assert.deepEqual(
      order.orderArtistSubscriptions(subs, () => 0).map((s) => s.id),
      ['tina', 'bobo'],
    )
  })

  it('uses the subscription album types, entries without id stay in front untouched', () => {
    const seen: string[] = []
    const subs = [{ id: 'x', album_types: 'album,single' }, {}, { id: 'y' }]
    const got = order.orderArtistSubscriptions(subs, (id, groups) => {
      seen.push(`${id}:${groups}`)
      return id === 'x' ? undefined : 0
    })
    assert.deepEqual(seen, ['x:album,single', 'y:album'])
    assert.deepEqual(got, [{}, { id: 'y' }, { id: 'x', album_types: 'album,single' }])
  })

  it('the sync reads the subscriptions in this order', () => {
    const src = fs.readFileSync(path.join(cwd, 'src', 'spotify-sync', 'playlists.ts'), 'utf8')
    assert.match(
      src,
      /for \(const sub of orderArtistSubscriptions\(config\.artists \?\? \[\], artistAlbumsRemaining\)\)/,
    )
  })
})
