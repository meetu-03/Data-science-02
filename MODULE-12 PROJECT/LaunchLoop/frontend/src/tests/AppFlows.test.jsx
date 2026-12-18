import React from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { AppRoutes } from '../App.jsx'
import { AuthProvider } from '../context/AuthContext.jsx'
import { dictionaryService } from '../services/dictionaryService.js'

vi.mock('../services/dictionaryService.js', () => ({
  dictionaryService: {
    searchWord: vi.fn(),
    getWord: vi.fn(),
    getRelatedWords: vi.fn(),
    getHistory: vi.fn().mockResolvedValue({ items: [], total: 0, page: 1, limit: 20 }),
    deleteHistoryItem: vi.fn(),
    clearHistory: vi.fn(),
    getAdminUsers: vi.fn(),
    getAdminWords: vi.fn(),
    deleteAdminWord: vi.fn(),
  },
}))

const HELLO_DATA = {
  id: 1,
  word: 'hello',
  phonetic: '/həˈləʊ/',
  audio_url: 'https://example.com/hello.mp3',
  source: 'https://api.dictionaryapi.dev',
  updated_at: '2026-12-07T00:00:00Z',
  cached: false,
  meanings: [
    {
      id: 1,
      part_of_speech: 'exclamation',
      definitions: [
        {
          id: 1,
          definition: 'Used as a greeting.',
          example: 'Hello there!',
          synonyms: ['greeting'],
          antonyms: ['goodbye'],
        },
      ],
    },
  ],
  synonyms: ['greeting'],
  antonyms: ['goodbye'],
}

const GREETING_DATA = {
  id: 2,
  word: 'greeting',
  phonetic: '/ˈɡriːtɪŋ/',
  audio_url: null,
  source: 'https://api.dictionaryapi.dev',
  updated_at: '2026-12-07T00:00:00Z',
  cached: true,
  meanings: [
    {
      id: 2,
      part_of_speech: 'noun',
      definitions: [
        {
          id: 2,
          definition: 'A polite word of welcome.',
          example: null,
          synonyms: ['hello'],
          antonyms: [],
        },
      ],
    },
  ],
  synonyms: ['hello'],
  antonyms: [],
}

describe('End-to-end UI flows', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  it('searches word, navigates by synonym, enforces guest history cap of 10, and toggles mobile menu', async () => {
    const user = userEvent.setup()
    dictionaryService.searchWord.mockImplementation(async (word) => {
      if (word === 'hello') return HELLO_DATA
      if (word === 'greeting') return GREETING_DATA
      return { ...GREETING_DATA, word }
    })

    render(
      <MemoryRouter initialEntries={['/']}>
        <AuthProvider>
          <AppRoutes />
        </AuthProvider>
      </MemoryRouter>,
    )

    const mobileToggle = screen.getByRole('button', { name: /open navigation menu/i })
    await user.click(mobileToggle)
    expect(mobileToggle).toHaveAttribute('aria-expanded', 'true')

    const searchInput = screen.getByRole('searchbox', { name: /search for an english word/i })
    await user.type(searchInput, 'hello')
    await user.click(screen.getByRole('button', { name: 'Define' }))

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: 'hello' })).toBeInTheDocument()
    })

    const synButtons = screen.getAllByRole('button', { name: 'Search synonym greeting' })
    await user.click(synButtons[0])

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: 'greeting' })).toBeInTheDocument()
    })

    for (let i = 1; i <= 11; i += 1) {
      await user.clear(searchInput)
      await user.type(searchInput, `word${String.fromCharCode(96 + i)}`)
      await user.click(screen.getByRole('button', { name: 'Define' }))
    }

    await waitFor(() => {
      const guestItems = JSON.parse(localStorage.getItem('lexipulse_guest_history') || '[]')
      expect(guestItems.length).toBe(10)
    })
  })

  it('displays error banner when searching empty input', async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter initialEntries={['/']}>
        <AuthProvider>
          <AppRoutes />
        </AuthProvider>
      </MemoryRouter>,
    )

    await user.click(screen.getByRole('button', { name: 'Define' }))
    expect(screen.getByRole('alert')).toHaveTextContent(/please enter a word to search/i)
  })
})
