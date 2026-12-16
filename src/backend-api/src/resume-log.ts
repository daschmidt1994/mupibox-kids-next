/**
 * One log line for "Weiterhören" on the save side (/api/addresume): which album, which track and which position the
 * display just stored. The request side (player) logs what it was asked for and where it landed.
 */

function clock(ms: number): string {
  const total = Math.floor(Math.max(0, ms) / 1000)
  const h = Math.floor(total / 3600)
  const m = Math.floor((total % 3600) / 60)
  const s = total % 60
  const two = (n: number) => String(n).padStart(2, '0')
  return h > 0 ? `${h}:${two(m)}:${two(s)}` : `${m}:${two(s)}`
}

export function describeSavedResume(entry: Record<string, unknown>): string {
  const title = typeof entry.title === 'string' && entry.title ? `„${entry.title}“` : ''
  const type = String(entry.type ?? '')
  if (type === 'spotify') {
    const track = Number(entry.resumespotifytrack_number) || 0
    const ms = Number(entry.resumespotifyprogress_ms) || 0
    if (track === 0 && ms === 0) return ''
    return `${title ? `${title} ` : ''}Titel ${track} bei ${clock(ms)}`
  }
  if (type === 'library' || type === 'nas' || type === 'tidal' || type === 'rss') {
    const track = Number(entry.resumelocalcurrentTracknr) || 0
    const time = entry.resumelocalprogressTime ?? entry.resumerssprogressTime
    if (track === 0 && !time) return ''
    // (progressTime is mplayer's "m:ss" text, passed through as it is)
    return `${title ? `${title} ` : ''}${track > 0 ? `Titel ${track} ` : ''}bei ${String(time || '0:00')}`
  }
  return ''
}
