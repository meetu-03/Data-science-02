/**
 * Validate and sanitize a dictionary search word on the client before sending to FastAPI.
 */
const VALID_WORD_RE = /^[a-zA-Z][a-zA-Z\s'-]{0,79}$/

export function sanitizeWordInput(raw) {
  const cleaned = String(raw || '').trim().replace(/\s+/g, ' ')
  if (!cleaned) {
    return { valid: false, word: '', error: 'Please enter a word to search.' }
  }
  if (!VALID_WORD_RE.test(cleaned)) {
    return {
      valid: false,
      word: cleaned,
      error: 'Search term must contain only English letters, spaces, hyphens, or apostrophes.',
    }
  }
  return { valid: true, word: cleaned.toLowerCase(), error: null }
}
