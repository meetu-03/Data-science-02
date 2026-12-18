import React, { useEffect, useRef, useState } from 'react'
import { Search, X } from 'lucide-react'

export default function SearchBar({ initialValue = '', loading = false, onSearch }) {
  const [value, setValue] = useState(initialValue)
  const inputRef = useRef(null)

  useEffect(() => {
    setValue(initialValue)
  }, [initialValue])

  const handleSubmit = (event) => {
    event.preventDefault()
    onSearch?.(value)
  }

  const handleClear = () => {
    setValue('')
    inputRef.current?.focus()
  }

  return (
    <form className="search-form" onSubmit={handleSubmit} role="search" aria-label="Dictionary word search">
      <div className="search-input-wrap">
        <Search className="search-icon" size={20} aria-hidden="true" />
        <label htmlFor="lexipulse-search-input" className="sr-only">
          Search for an English word
        </label>
        <input
          ref={inputRef}
          id="lexipulse-search-input"
          type="search"
          className="search-input"
          placeholder="Search any English word (e.g., serendipity, eloquent, ephemeral)..."
          value={value}
          onChange={(e) => setValue(e.target.value)}
          autoComplete="off"
          spellCheck="true"
        />
        {value && (
          <button
            type="button"
            className="clear-input-btn"
            onClick={handleClear}
            aria-label="Clear search input"
          >
            <X size={16} aria-hidden="true" />
          </button>
        )}
      </div>
      <button type="submit" className="btn btn-primary search-submit" disabled={loading}>
        {loading ? 'Searching...' : 'Define'}
      </button>
    </form>
  )
}
