// KN: the order in which the Smart-Sync reads the artist subscriptions.
//
// The box's own limits (spotify-budget.ts) allow only a few Spotify requests an hour, and a run ends at the first limit
// (playlists.ts, resolveSyncItems). Read in the parents' order, a big artist whose whole list was still being asked
// (Bibi Blocksberg: 25 pages of 10) used up every run - the subscriptions added after it were never read, and their
// albums did not come to the box for days (Julia's box, 13.12.2026: "Wieso? Weshalb? Warum? Junior", "Was Ist Was
// Junior").
//
// Now: first the artists whose list is complete (one request at most - their new albums come at once), then the new
// ones (nothing kept yet - they are usually small), then the lists still being asked, the shortest rest first. Within
// each group the parents' order stays, so once every list is complete the order is the parents' again.

export interface ArtistSubscriptionLike {
  id?: string
  album_types?: string
}

/** Albums still to be asked for the artist's list: 0 complete, undefined nothing kept yet (artist-albums-store.ts). */
export type RemainingAlbums = (artistId: string, groups: string) => number | undefined

export function orderArtistSubscriptions<T extends ArtistSubscriptionLike>(
  subs: readonly T[],
  remaining: RemainingAlbums,
): T[] {
  const rank = (sub: T): [number, number] => {
    if (!sub?.id) return [0, 0]
    const left = remaining(sub.id, sub.album_types ?? 'album')
    if (left === 0) return [0, 0]
    if (left === undefined) return [1, 0]
    return [2, left]
  }
  return subs
    .map((sub, index) => ({ sub, index, rank: rank(sub) }))
    .sort((a, b) => a.rank[0] - b.rank[0] || a.rank[1] - b.rank[1] || a.index - b.index)
    .map((x) => x.sub)
}
