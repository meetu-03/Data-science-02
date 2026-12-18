import React from 'react'
import { Database, ExternalLink } from 'lucide-react'
import AudioSpeaker from './AudioSpeaker.jsx'

export default function WordHeader({ wordData }) {
  const formattedDate = wordData.updated_at
    ? new Date(wordData.updated_at).toLocaleDateString(undefined, {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      })
    : 'N/A'

  return (
    <header className="word-header">
      <div className="word-title-row">
        <div>
          <div className="word-badge-row">
            <span className="badge badge-subtle">
              <Database size={13} aria-hidden="true" />
              {wordData.cached ? 'Cached in LexiPulse' : 'Live dictionary lookup'}
            </span>
            <span className="meta-date">Last updated: {formattedDate}</span>
          </div>
          <h1 className="word-heading">{wordData.word}</h1>
          <p className="word-phonetic">
            {wordData.phonetic ? wordData.phonetic : 'Phonetic spelling unavailable'}
          </p>
        </div>

        <AudioSpeaker word={wordData.word} audioUrl={wordData.audio_url} />
      </div>

      <div className="word-source-row">
        <span>Source:</span>
        {wordData.source && wordData.source.startsWith('http') ? (
          <a href={wordData.source} target="_blank" rel="noreferrer" className="source-link">
            {wordData.source}
            <ExternalLink size={13} aria-hidden="true" />
          </a>
        ) : (
          <span>{wordData.source || 'Dictionary API'}</span>
        )}
      </div>
    </header>
  )
}
