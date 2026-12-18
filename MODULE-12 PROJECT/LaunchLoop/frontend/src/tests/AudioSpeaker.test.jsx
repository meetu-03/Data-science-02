import React from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import AudioSpeaker from '../components/AudioSpeaker.jsx'

describe('AudioSpeaker', () => {
  let originalAudio
  let originalSpeechSynthesis
  let originalUtterance

  beforeEach(() => {
    originalAudio = global.Audio
    originalSpeechSynthesis = window.speechSynthesis
    originalUtterance = window.SpeechSynthesisUtterance

    window.speechSynthesis = {
      speak: vi.fn(),
      cancel: vi.fn(),
    }
    window.SpeechSynthesisUtterance = vi.fn().mockImplementation((text) => ({
      text,
      lang: 'en-US',
      rate: 1,
      onend: null,
      onerror: null,
    }))
  })

  afterEach(() => {
    global.Audio = originalAudio
    window.speechSynthesis = originalSpeechSynthesis
    window.SpeechSynthesisUtterance = originalUtterance
    vi.restoreAllMocks()
  })

  it('plays primary MP3 audio and exposes accessible label and Playing state', async () => {
    const user = userEvent.setup()
    const playMock = vi.fn().mockResolvedValue(undefined)
    const pauseMock = vi.fn()
    global.Audio = vi.fn().mockImplementation(() => ({
      play: playMock,
      pause: pauseMock,
      currentTime: 0,
      onended: null,
      onerror: null,
    }))

    render(<AudioSpeaker word="hello" audioUrl="https://example.com/hello.mp3" />)
    const button = screen.getByRole('button', { name: 'Pronounce the word hello' })
    expect(button).toHaveTextContent('Listen')

    await user.click(button)
    expect(playMock).toHaveBeenCalledTimes(1)
    expect(button).toHaveTextContent('Playing')
  })

  it('falls back to speechSynthesis when audioUrl is missing and cancels on unmount', async () => {
    const user = userEvent.setup()
    const { unmount, rerender } = render(<AudioSpeaker word="ephemeral" audioUrl={null} />)

    const button = screen.getByRole('button', { name: 'Pronounce the word ephemeral' })
    await user.click(button)

    expect(window.SpeechSynthesisUtterance).toHaveBeenCalledWith('ephemeral')
    expect(window.speechSynthesis.speak).toHaveBeenCalledTimes(1)
    expect(screen.getByText(/speech synthesis fallback/i)).toBeInTheDocument()

    rerender(<AudioSpeaker word="lucid" audioUrl={null} />)
    expect(window.speechSynthesis.cancel).toHaveBeenCalled()

    unmount()
    expect(window.speechSynthesis.cancel).toHaveBeenCalled()
  })

  it('falls back to speechSynthesis when primary Audio playback fails', async () => {
    const user = userEvent.setup()
    global.Audio = vi.fn().mockImplementation(() => ({
      play: vi.fn().mockRejectedValue(new Error('Audio blocked')),
      pause: vi.fn(),
      currentTime: 0,
      onended: null,
      onerror: null,
    }))

    render(<AudioSpeaker word="serendipity" audioUrl="https://example.com/bad.mp3" />)
    await user.click(screen.getByRole('button', { name: 'Pronounce the word serendipity' }))

    await waitFor(() => {
      expect(window.speechSynthesis.speak).toHaveBeenCalledTimes(1)
    })
  })
})
