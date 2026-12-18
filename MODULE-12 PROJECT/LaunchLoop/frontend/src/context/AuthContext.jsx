import React, { createContext, useCallback, useEffect, useMemo, useState } from 'react'
import { authService } from '../services/authService.js'
import { clearStoredAuth, getStoredToken, getStoredUser, setStoredAuth } from '../utils/storage.js'

export const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getStoredUser())
  const [token, setToken] = useState(() => getStoredToken())
  const [loading, setLoading] = useState(Boolean(getStoredToken()))

  useEffect(() => {
    let active = true
    async function hydrate() {
      if (!token) {
        setLoading(false)
        return
      }
      try {
        const profile = await authService.getMe()
        if (active) {
          setUser(profile)
          setStoredAuth(token, profile)
        }
      } catch {
        if (active) {
          clearStoredAuth()
          setToken(null)
          setUser(null)
        }
      } finally {
        if (active) setLoading(false)
      }
    }
    hydrate()
    return () => {
      active = false
    }
  }, [token])

  const login = useCallback(async (credentials) => {
    const result = await authService.login(credentials)
    setStoredAuth(result.access_token, result.user)
    setToken(result.access_token)
    setUser(result.user)
    return result.user
  }, [])

  const register = useCallback(async (payload) => {
    const result = await authService.register(payload)
    setStoredAuth(result.access_token, result.user)
    setToken(result.access_token)
    setUser(result.user)
    return result.user
  }, [])

  const logout = useCallback(async () => {
    try {
      await authService.logout()
    } catch {
      // Clear local session regardless of network outcome.
    }
    clearStoredAuth()
    setToken(null)
    setUser(null)
  }, [])

  const value = useMemo(
    () => ({
      user,
      token,
      loading,
      isAuthenticated: Boolean(token && user),
      isAdmin: user?.role === 'admin',
      login,
      register,
      logout,
    }),
    [user, token, loading, login, register, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
