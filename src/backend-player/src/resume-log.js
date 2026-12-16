/**
 * One log line for "Weiterhören" (resume) in the player: what track and position were asked for, and what Soloist
 * really played afterwards (title and position). The save side is logged by the API server (/api/addresume).
 *
 * @param {{ skips: number, positionMs: number, landedTitle?: string, landedMs?: number }} r
 *   skips = number of skip_next sent after the play (0-based offset), positionMs = seek position asked for,
 *   landedTitle/landedMs = what Soloist reports after the skips and the seek
 * @returns {string} the message, '' when this was not a resume (no skips, no seek)
 */
function describeResumeRequest({ skips, positionMs, landedTitle, landedMs }) {
  const s = Math.max(0, Number(skips) || 0)
  const ms = Math.max(0, Number(positionMs) || 0)
  if (s === 0 && ms === 0) return ''
  const parts = [`Titel ${s + 1} bei ${clock(ms)}`]
  if (landedTitle !== undefined || landedMs !== undefined) {
    parts.push(
      `gelandet: ${landedTitle ? `„${landedTitle}“` : 'kein Titel'} bei ${clock(Math.max(0, Number(landedMs) || 0))}`,
    )
  }
  return `Weiterhören: ${parts.join(' → ')}`
}

/** milliseconds as m:ss (h:mm:ss above one hour) */
function clock(ms) {
  const total = Math.floor(Math.max(0, Number(ms) || 0) / 1000)
  const h = Math.floor(total / 3600)
  const m = Math.floor((total % 3600) / 60)
  const s = total % 60
  const two = (n) => String(n).padStart(2, '0')
  return h > 0 ? `${h}:${two(m)}:${two(s)}` : `${m}:${two(s)}`
}

module.exports = { describeResumeRequest, clock }
