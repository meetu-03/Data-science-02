import React from 'react'
import { AlertCircle } from 'lucide-react'

export default function ErrorMessage({ error, onDismiss }) {
  if (!error) return null
  const message = typeof error === 'string' ? error : error.message

  return (
    <div className="error-banner" role="alert" aria-live="polite">
      <div className="error-banner-body">
        <AlertCircle size={19} aria-hidden="true" />
        <div>
          {error.code && <strong className="error-code">{error.code}: </strong>}
          <span>{message}</span>
        </div>
      </div>
      {onDismiss && (
        <button type="button" className="btn-link" onClick={onDismiss}>
          Dismiss
        </button>
      )}
    </div>
  )
}
