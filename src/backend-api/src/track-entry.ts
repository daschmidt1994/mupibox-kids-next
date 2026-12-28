// A single song in the library: an entry { type: 'spotify', trackid, title, artist, cover, ... }. Before, a song chosen
// in the parents' app came with its whole album ("Feliz Navidad" brought two whole Christmas albums). The entry carries
// its name and cover itself, so the display shows it without asking Spotify, and the player plays spotify:track:<id>
// (and pauses when Spotify hangs songs of its own on it, see backend-player soloist-local.js).

export interface SpotifyTrackInfo {
  id?: string
  name?: string
  artists?: Array<{ id?: string; name?: string }>
  album?: { id?: string; name?: string; images?: unknown[] } | null
}

export interface TrackEntry {
  type: 'spotify'
  trackid: string
  spotify_url: string
  title: string
  artist: string
  cover?: string
}

const text = (v: unknown) => (typeof v === 'string' ? v.trim() : '')

// the middle one of Spotify's covers (640, 300, 64 px): the size the display's tiles use
function coverOf(images: unknown[] | undefined): string {
  const urls = (Array.isArray(images) ? images : [])
    .map((i) => (i && typeof i === 'object' ? text((i as { url?: unknown }).url) : ''))
    .filter(Boolean)
  return urls[1] || urls[0] || ''
}

/** the library entry for a song (without category and source: the app's choice / /api/add add them) */
export function trackEntryFrom(track: SpotifyTrackInfo): TrackEntry | null {
  const id = text(track?.id)
  if (!/^[A-Za-z0-9]{10,64}$/.test(id)) return null
  const artist = (track.artists ?? [])
    .map((a) => text(a?.name))
    .filter(Boolean)
    .join(', ')
  const entry: TrackEntry = {
    type: 'spotify',
    trackid: id,
    spotify_url: `https://open.spotify.com/track/${id}`,
    title: text(track.name) || 'Lied',
    artist: artist || text(track.album?.name) || 'Spotify',
  }
  const cover = coverOf(track.album?.images ?? [])
  if (cover) entry.cover = cover
  return entry
}

/** the id of a song's link (https://open.spotify.com/[intl-xx/]track/<id>?si=...) or of spotify:track:<id>, else '' */
export function trackIdFromLink(link: string): string {
  const m =
    /^(?:https:\/\/open\.spotify\.com\/(?:intl-[a-z-]+\/)?track\/|spotify:track:)([A-Za-z0-9]{10,64})(?:[/?#]|$)/i.exec(
      text(link),
    )
  return m ? m[1] : ''
}
