import React from 'react'
import DefinitionList from './DefinitionList.jsx'

export default function MeaningCard({ meaning, onSynonymClick, disabled = false }) {
  return (
    <article className="meaning-card" aria-label={`Part of speech: ${meaning.part_of_speech}`}>
      <div className="meaning-header">
        <h2 className="pos-heading">{meaning.part_of_speech}</h2>
        <span className="pos-count">
          {meaning.definitions?.length || 0}{' '}
          {meaning.definitions?.length === 1 ? 'definition' : 'definitions'}
        </span>
      </div>
      <DefinitionList
        definitions={meaning.definitions}
        onSynonymClick={onSynonymClick}
        disabled={disabled}
      />
    </article>
  )
}
