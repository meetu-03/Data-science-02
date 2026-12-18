import React from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import SearchHistory from '../components/SearchHistory.jsx'

describe('SearchHistory', () => {
  it('supports clicking, deleting one item, and clearing all items', async () => {
    const user = userEvent.setup()
    const onSelectWord = vi.fn()
    const onDeleteItem = vi.fn()
    const onClearAll = vi.fn()

    const items = [
      { id: 1, word: 'hello', phonetic: '/həˈləʊ/', audio_url: 'https://example.com/hello.mp3' },
      { id: 2, word: 'lucid', phonetic: '/ˈluːsɪd/', audio_url: null },
    ]

    render(
      <SearchHistory
        history={items}
        isAuthenticated={false}
        onSelectWord={onSelectWord}
        onDeleteItem={onDeleteItem}
        onClearAll={onClearAll}
      />,
    )

    expect(screen.getByText(/guest mode \(up to 10 words\)/i)).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Search hello again' }))
    expect(onSelectWord).toHaveBeenCalledWith('hello')

    await user.click(screen.getByRole('button', { name: 'Remove hello from search history' }))
    expect(onDeleteItem).toHaveBeenCalledWith(items[0])

    await user.click(screen.getByRole('button', { name: 'Clear all search history' }))
    expect(onClearAll).toHaveBeenCalledTimes(1)
  })
})
