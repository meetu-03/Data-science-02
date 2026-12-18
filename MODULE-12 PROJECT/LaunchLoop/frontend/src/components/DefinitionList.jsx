import React from 'react'
import SynonymButton from './SynonymButton.jsx'

export default function DefinitionList({ definitions = [], onSynonymClick, disabled = false }) {
  if (!definitions.length) {
    return <p className="muted-copy">No definitions listed for this part of speech.</p>
  }

  return (
    <ol className="definition-list">
      {definitions.map((item, idx) => (
        <li key={item.id || `${idx}-${item.definition.slice(0, 20)}`} className="definition-item">
          <p className="definition-text">{item.definition}</p>

          {item.example ? (
            <blockquote className="definition-example">“{item.example}”</blockquote>
          ) : (
            <p className="definition-missing">No example sentence available.</p>
          )}

          {item.synonyms?.length > 0 && (
            <div className="related-chip-row">
              <span className="chip-label">Synonyms:</span>
              <div className="chip-group">
                {item.synonyms.map((syn) => (
                  <SynonymButton
                    key={`syn-${syn}`}
                    word={syn}
                    onSelect={onSynonymClick}
                    disabled={disabled}
                  />
                ))}
              </div>
            </div>
          )}

          {item.antonyms?.length > 0 && (
            <div className="related-chip-row">
              <span className="chip-label">Antonyms:</span>
              <div className="chip-group">
                {item.antonyms.map((ant) => (
                  <span key={`ant-${ant}`} className="antonym-pill">
                    {ant}
                  </span>
                ))}
              </div>
            </div>
          )}
        </li>
      ))}
    </ol>
  )
}
