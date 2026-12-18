import { useCallback, useEffect, useRef, useState } from 'react'
import { extractApiError } from '../services/api.js'
import { dictionaryService } from '../services/dictionaryService.js'
import { sanitizeWordInput } from '../utils/sanitize.js'
import {
  addGuestHistoryItem,
  clearGuestHistory,
  getGuestHistory,
  removeGuestHistoryItem,
} from '../utils/storage.js'
import { useAuth } from './useAuth.js'

export function useDictionary() {
  const { isAuthenticated } = useAuth()
  const [wordData, setWordData] = useState(null)
  const [history, setHistory] = useState(() => (isAuthenticated ? [] : getGuestHistory()))
  const [loading, setLoading] = useState(false)
  const [historyLoading, setHistoryLoading] = useState(false)
  const [error, setError] = useState(null)

  const sessionCacheRef = useRef(new Map())
  const abortControllerRef = useRef(null)

  const refreshHistory = useCallback(async () => {
    if (!isAuthenticated) {
      setHistory(getGuestHistory())
      return
    }
    setHistoryLoading(true)
    try {
      const result = await dictionaryService.getHistory(1, 20)
      setHistory(result.items || [])
    } catch {
      // Leave current history intact if refresh fails transiently.
    } finally {
      setHistoryLoading(false)
    }
  }, [isAuthenticated])

  useEffect(() => {
    refreshHistory()
  }, [refreshHistory])

  useEffect(() => {
    return () => {
      abortControllerRef.current?.abort()
    }
  }, [])

  const searchWord = useCallback(
    async (rawInput, { skipSessionCache = false } = {}) => {
      const check = sanitizeWordInput(rawInput)
      if (!check.valid) {
        setError({ code: 'INVALID_INPUT', message: check.error })
        return null
      }

      const key = check.word
      setError(null)

      if (!skipSessionCache && sessionCacheRef.current.has(key)) {
        const cached = sessionCacheRef.current.get(key)
        setWordData(cached)
        if (!isAuthenticated) {
          setHistory(addGuestHistoryItem(cached))
        } else {
          // Record the lookup in server-side history while serving instant session cache.
          dictionaryService.searchWord(key).then(() => refreshHistory()).catch(() => {})
        }
        return cached
      }

      abortControllerRef.current?.abort()
      const controller = new AbortController()
      abortControllerRef.current = controller

      setLoading(true)
      try {
        const data = await dictionaryService.searchWord(key, controller.signal)
        sessionCacheRef.current.set(key, data)
        setWordData(data)

        if (isAuthenticated) {
          await refreshHistory()
        } else {
          setHistory(addGuestHistoryItem(data))
        }
        return data
      } catch (err) {
        const parsed = extractApiError(err)
        if (!parsed.canceled) {
          setError({ code: parsed.code, message: parsed.message })
        }
        return null
      } finally {
        if (abortControllerRef.current === controller) {
          setLoading(false)
        }
      }
    },
    [isAuthenticated, refreshHistory],
  )

  const deleteHistoryItem = useCallback(
    async (item) => {
      if (!isAuthenticated) {
        setHistory(removeGuestHistoryItem(item.id || item.word))
        return
      }
      try {
        await dictionaryService.deleteHistoryItem(item.id)
        setHistory((prev) => prev.filter((entry) => entry.id !== item.id))
      } catch (err) {
        const parsed = extractApiError(err)
        if (!parsed.canceled) setError({ code: parsed.code, message: parsed.message })
      }
    },
    [isAuthenticated],
  )

  const clearAllHistory = useCallback(async () => {
    if (!isAuthenticated) {
      setHistory(clearGuestHistory())
      return
    }
    try {
      await dictionaryService.clearHistory()
      setHistory([])
    } catch (err) {
      const parsed = extractApiError(err)
      if (!parsed.canceled) setError({ code: parsed.code, message: parsed.message })
    }
  }, [isAuthenticated])

  return {
    wordData,
    history,
    loading,
    historyLoading,
    error,
    setError,
    searchWord,
    deleteHistoryItem,
    clearAllHistory,
    refreshHistory,
  }
}
