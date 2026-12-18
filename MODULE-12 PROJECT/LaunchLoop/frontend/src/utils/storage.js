const TOKEN_KEY = 'lexipulse_access_token'
const USER_KEY = 'lexipulse_user'
const GUEST_HISTORY_KEY = 'lexipulse_guest_history'
const THEME_KEY = 'lexipulse_theme'
const MAX_GUEST_HISTORY = 10

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setStoredAuth(token, user) {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  if (user) localStorage.setItem(USER_KEY, JSON.stringify(user))
}

export function clearStoredAuth() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
}

export function getStoredUser() {
  try {
    return JSON.parse(localStorage.getItem(USER_KEY) || 'null')
  } catch {
    return null
  }
}

export function getGuestHistory() {
  try {
    const items = JSON.parse(localStorage.getItem(GUEST_HISTORY_KEY) || '[]')
    return Array.isArray(items) ? items.slice(0, MAX_GUEST_HISTORY) : []
  } catch {
    return []
  }
}

export function addGuestHistoryItem(wordData) {
  const current = getGuestHistory()
  const entry = {
    id: `guest-${wordData.word}`,
    word: wordData.word,
    phonetic: wordData.phonetic || null,
    audio_url: wordData.audio_url || null,
    searched_at: new Date().toISOString(),
  }
  const filtered = current.filter((item) => item.word.toLowerCase() !== entry.word.toLowerCase())
  const updated = [entry, ...filtered].slice(0, MAX_GUEST_HISTORY)
  localStorage.setItem(GUEST_HISTORY_KEY, JSON.stringify(updated))
  return updated
}

export function removeGuestHistoryItem(wordOrId) {
  const current = getGuestHistory()
  const updated = current.filter((item) => item.id !== wordOrId && item.word !== wordOrId)
  localStorage.setItem(GUEST_HISTORY_KEY, JSON.stringify(updated))
  return updated
}

export function clearGuestHistory() {
  localStorage.removeItem(GUEST_HISTORY_KEY)
  return []
}

export function getStoredTheme() {
  const saved = localStorage.getItem(THEME_KEY)
  if (saved === 'dark' || saved === 'light') return saved
  if (typeof window !== 'undefined' && window.matchMedia?.('(prefers-color-scheme: dark)').matches) {
    return 'dark'
  }
  return 'light'
}

export function setStoredTheme(theme) {
  localStorage.setItem(THEME_KEY, theme)
}
