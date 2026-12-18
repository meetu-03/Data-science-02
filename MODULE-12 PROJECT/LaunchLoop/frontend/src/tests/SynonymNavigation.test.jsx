import React from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import MeaningCard from '../components/MeaningCard.jsx'

describe('SynonymNavigation', () => {
  it('renders synonyms as interactive buttons and triggers search on click', async () => {
    const user = userEvent.setup()
    const onSynonymClick = vi.fn()
    const meaning = {
      part_of_speech: 'noun',
      definitions: [
        {
          id: 10,
          definition: 'A friendly greeting.',
          example: 'She offered a warm hello.',
          synonyms: ['greeting', 'salutation'],
          antonyms: ['farewell'],
        },
      ],
    }

    render(<MeaningCard meaning={meaning} onSynonymClick={onSynonymClick} />)

    const synBtn = screen.getByRole('button', { name: 'Search synonym greeting' })
    await user.click(synBtn)
    expect(onSynonymClick).toHaveBeenCalledWith('greeting')
    expect(screen.getByText('farewell')).toBeInTheDocument()
  })
})
