/**
 * Whether Spotify is silent on the box - /local's `spotifySilent` (the display's "Läuft gerade" pill ends after a few
 * silent answers) and the play time (counted only while something plays).
 *
 * The display reports its own Web Playback SDK as silent (paused, or the playback not on it) - meant for a pause from a
 * phone over Spotify Connect. While Soloist plays (logged in through its local control) that SDK plays nothing at all
 * and always reports silent: the box counted playing Soloist music as silent, and the pill of a minimised player was
 * gone within ~9 s while the music went on. Then Soloist's own status tells it.
 *
 * @param {{ displaySilent?: boolean, soloistReady: boolean, soloistStatus?: string | null }} s
 * @returns {boolean}
 */
function spotifySilent({ displaySilent, soloistReady, soloistStatus }) {
  // (its state not known yet - right after the login or a start: not silent, the start is under way)
  if (soloistReady) return soloistStatus === 'paused' || soloistStatus === 'stopped'
  return displaySilent === true
}

module.exports = { spotifySilent }
