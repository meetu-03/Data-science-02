import React, { useCallback, useEffect, useRef, useState } from 'react'
import { Volume2, VolumeX } from 'lucide-react'

export default function AudioSpeaker({ word, audioUrl }) {
  const [isPlaying, setIsPlaying] = useState(false)
  const [audioNote, setAudioNote] = useState('')
  const audioRef = useRef(null)
  const mountedRef = useRef(true)

  const stopAllAudio = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.onended = null
      audioRef.current.onerror = null
      audioRef.current.pause()
      try {
        audioRef.current.currentTime = 0
      } catch {
        // Ignore if audio metadata was not loaded.
      }
      audioRef.current = null
    }
    if (typeof window !== 'undefined' && window.speechSynthesis) {
      window.speechSynthesis.cancel()
    }
    if (mountedRef.current) {
      setIsPlaying(false)
    }
  }, [])

  useEffect(() => {
    mountedRef.current = true
    return () => {
      mountedRef.current = false
      stopAllAudio()
    }
  }, [stopAllAudio])

  useEffect(() => {
    stopAllAudio()
    setAudioNote('')
  }, [word, audioUrl, stopAllAudio])

  const speakWithSynthesis = useCallback(() => {
    if (
      typeof window === 'undefined' ||
      !window.speechSynthesis ||
      typeof window.SpeechSynthesisUtterance === 'undefined'
    ) {
      setAudioNote('Speech pronunciation is not supported in this browser.')
      setIsPlaying(false)
      return false
    }

    try {
      window.speechSynthesis.cancel()
      const utterance = new window.SpeechSynthesisUtterance(word)
      utterance.lang = 'en-US'
      utterance.rate = 0.95
      utterance.onend = () => {
        if (mountedRef.current) setIsPlaying(false)
      }
      utterance.onerror = () => {
        if (mountedRef.current) {
          setIsPlaying(false)
          setAudioNote('Unable to play synthesized pronunciation.')
        }
      }
      setIsPlaying(true)
      setAudioNote('Using speech synthesis fallback')
      window.speechSynthesis.speak(utterance)
      return true
    } catch {
      setIsPlaying(false)
      setAudioNote('Unable to play pronunciation audio.')
      return false
    }
  }, [word])

  const handlePronounce = useCallback(async () => {
    if (!word) return
    if (isPlaying) {
      stopAllAudio()
      return
    }

    stopAllAudio()
    setAudioNote('')

    if (audioUrl && typeof Audio !== 'undefined') {
      try {
        const audio = new Audio(audioUrl)
        audioRef.current = audio
        audio.onended = () => {
          if (mountedRef.current) setIsPlaying(false)
        }
        audio.onerror = () => {
          if (mountedRef.current) {
            speakWithSynthesis()
          }
        }
        setIsPlaying(true)
        await audio.play()
        return
      } catch {
        speakWithSynthesis()
        return
      }
    }

    speakWithSynthesis()
  }, [word, audioUrl, isPlaying, stopAllAudio, speakWithSynthesis])

  return (
    <div className="audio-speaker-wrap">
      <button
        type="button"
        className={`speaker-btn ${isPlaying ? 'playing' : ''}`}
        onClick={handlePronounce}
        aria-label={`Pronounce the word ${word}`}
        aria-pressed={isPlaying}
      >
        {isPlaying ? <VolumeX size={18} aria-hidden="true" /> : <Volume2 size={18} aria-hidden="true" />}
        <span>{isPlaying ? 'Playing' : 'Listen'}</span>
      </button>
      {audioNote && (
        <span className="audio-note" aria-live="polite">
          {audioNote}
        </span>
      )}
    </div>
  )
}
