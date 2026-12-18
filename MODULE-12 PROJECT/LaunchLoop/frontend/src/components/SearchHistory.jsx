import React from 'react'
import { Clock, Trash2, Volume2 } from 'lucide-react'

export default function SearchHistory({
  history = [],
  isAuthenticated = false,
  loading = false,
  onSelectWord,
  onDeleteItem,
  onClearAll,
}) {
  return (
    <aside className="history-panel" aria-label="Recent searches">
      <div className="history-header">
        <div>
          <h2 className="history-title">
            <Clock size={17} aria-hidden="true" />
            Recent Searches
          </h2>
          <p className="history-subtitle">
            {isAuthenticated ? 'Saved to your account' : 'Guest mode (up to 10 words)'}
          </p>
        </div>

        {history.length > 0 && (
          <button
            type="button"
            className="btn-link danger-link"
            onClick={onClearAll}
            aria-label="Clear all search history"
          >
            Clear all
          </button>
        )}
      </div>

      {loading ? (
        <p className="muted-copy" aria-live="polite">
          Loading history...
        </p>
      ) : history.length === 0 ? (
        <div className="empty-history">
          <p>No recent searches yet. Look up a word to start building your trail.</p>
        </div>
      ) : (
        <ul className="history-list">
          {history.map((item) => (
            <li key={item.id || item.word} className="history-item">
              <button
                type="button"
                className="history-word-btn"
                onClick={() => onSelectWord?.(item.word)}
                aria-label={`Search ${item.word} again`}
              >
                <span className="history-word-text">{item.word}</span>
                <span className="history-meta">
                  {item.phonetic && <span>{item.phonetic}</span>}
                  {item.audio_url && <Volume2 size={13} aria-hidden="true" />}
                </span>
              </button>
              <button
                type="button"
                className="history-delete-btn"
                onClick={() => onDeleteItem?.(item)}
                aria-label={`Remove ${item.word} from search history`}
              >
                <Trash2 size={15} aria-hidden="true" />
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  )
}
