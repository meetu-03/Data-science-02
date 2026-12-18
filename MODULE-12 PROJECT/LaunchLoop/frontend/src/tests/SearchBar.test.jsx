import React from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import SearchBar from '../components/SearchBar.jsx'

describe('SearchBar', () => {
  it('submits entered word and clears input when clear button clicked', async () => {
    const user = userEvent.setup()
    const onSearch = vi.fn()
    render(<SearchBar onSearch={onSearch} />)

    const input = screen.getByRole('searchbox', { name: /search for an english word/i })
    await user.type(input, 'eloquent')
    await user.click(screen.getByRole('button', { name: 'Define' }))

    expect(onSearch).toHaveBeenCalledWith('eloquent')

    await user.click(screen.getByRole('button', { name: /clear search input/i }))
    expect(input).toHaveValue('')
  })
})
