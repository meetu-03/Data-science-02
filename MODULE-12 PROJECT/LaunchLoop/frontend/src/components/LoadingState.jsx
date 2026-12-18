import React from 'react'

export default function LoadingState({ message = 'Looking up word...' }) {
  return (
    <section className="loading-skeleton" aria-live="polite" aria-busy="true">
      <span className="sr-only">{message}</span>
      <div className="skeleton-line skeleton-title" />
      <div className="skeleton-line skeleton-sub" />
      <div className="skeleton-card">
        <div className="skeleton-line skeleton-badge" />
        <div className="skeleton-line" />
        <div className="skeleton-line skeleton-short" />
      </div>
      <div className="skeleton-card">
        <div className="skeleton-line skeleton-badge" />
        <div className="skeleton-line" />
        <div className="skeleton-line skeleton-short" />
      </div>
    </section>
  )
}
