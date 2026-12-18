import React from 'react'

export default function SynonymButton({ word, onSelect, disabled = false }) {
  return (
    <button
      type="button"
      className="synonym-btn"
      onClick={() => onSelect?.(word)}
      disabled={disabled}
      aria-label={`Search synonym ${word}`}
    >
      {word}
    </button>
  )
}
