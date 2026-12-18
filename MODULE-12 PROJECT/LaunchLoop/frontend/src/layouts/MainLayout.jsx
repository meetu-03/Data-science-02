import React, { useEffect, useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { BookOpenText, LogOut, Menu, Moon, Shield, Sun, User, X } from 'lucide-react'
import { useAuth } from '../hooks/useAuth.js'
import { getStoredTheme, setStoredTheme } from '../utils/storage.js'

export default function MainLayout({ children }) {
  const { user, isAuthenticated, isAdmin, logout } = useAuth()
  const [theme, setTheme] = useState(() => getStoredTheme())
  const [menuOpen, setMenuOpen] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    setStoredTheme(theme)
  }, [theme])

  const handleLogout = async () => {
    await logout()
    setMenuOpen(false)
    navigate('/')
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="header-inner">
          <Link to="/" className="brand-link" onClick={() => setMenuOpen(false)}>
            <span className="brand-icon" aria-hidden="true">
              <BookOpenText size={20} />
            </span>
            <span className="brand-name">
              Lexi<span className="brand-accent">Pulse</span>
            </span>
          </Link>

          <button
            type="button"
            className="mobile-nav-toggle"
            onClick={() => setMenuOpen((prev) => !prev)}
            aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
            aria-expanded={menuOpen}
          >
            {menuOpen ? <X size={20} aria-hidden="true" /> : <Menu size={20} aria-hidden="true" />}
          </button>

          <nav className={`site-nav ${menuOpen ? 'open' : ''}`} aria-label="Main navigation">
            <NavLink to="/" end onClick={() => setMenuOpen(false)}>
              Dictionary
            </NavLink>

            {isAuthenticated ? (
              <>
                <NavLink to="/profile" onClick={() => setMenuOpen(false)}>
                  <User size={15} aria-hidden="true" />
                  {user?.name || 'Profile'}
                </NavLink>
                {isAdmin && (
                  <NavLink to="/admin" onClick={() => setMenuOpen(false)}>
                    <Shield size={15} aria-hidden="true" />
                    Admin
                  </NavLink>
                )}
                <button type="button" className="nav-btn" onClick={handleLogout}>
                  <LogOut size={15} aria-hidden="true" />
                  Sign out
                </button>
              </>
            ) : (
              <>
                <NavLink to="/login" onClick={() => setMenuOpen(false)}>
                  Sign in
                </NavLink>
                <NavLink to="/register" className="nav-cta" onClick={() => setMenuOpen(false)}>
                  Create account
                </NavLink>
              </>
            )}

            <button
              type="button"
              className="theme-toggle"
              onClick={() => setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))}
              aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
              title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
            >
              {theme === 'dark' ? <Sun size={17} aria-hidden="true" /> : <Moon size={17} aria-hidden="true" />}
            </button>
          </nav>
        </div>
      </header>

      <main className="main-content">{children}</main>

      <footer className="site-footer">
        <div className="footer-inner">
          <span>LexiPulse — Dictionary &amp; Pronunciation Platform</span>
          <span>Powered by FastAPI, MySQL &amp; Free Dictionary API</span>
        </div>
      </footer>
    </div>
  )
}
