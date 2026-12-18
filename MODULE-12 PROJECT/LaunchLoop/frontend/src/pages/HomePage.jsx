import React, { useState } from 'react'
import { Sparkles } from 'lucide-react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import LoadingState from '../components/LoadingState.jsx'
import MeaningCard from '../components/MeaningCard.jsx'
import SearchBar from '../components/SearchBar.jsx'
import SearchHistory from '../components/SearchHistory.jsx'
import SynonymButton from '../components/SynonymButton.jsx'
import WordHeader from '../components/WordHeader.jsx'
import { useAuth } from '../hooks/useAuth.js'
import { useDictionary } from '../hooks/useDictionary.js'

const FEATURED_WORDS = ['serendipity', 'eloquent', 'ephemeral', 'resilient', 'lucid']

export default function HomePage() {
  const { isAuthenticated } = useAuth()
  const {
    wordData,
    history,
    loading,
    historyLoading,
    error,
    setError,
    searchWord,
    deleteHistoryItem,
    clearAllHistory,
  } = useDictionary()

  const [queryText, setQueryText] = useState('')

  const handleSearch = async (term) => {
    setQueryText(term)
    await searchWord(term)
  }

  return (
    <div className="container home-layout">
      <section className="hero-search-section">
        <div className="eyebrow">
          <Sparkles size={15} aria-hidden="true" />
          <span>Real-time definitions, IPA phonetics &amp; dual-layer audio</span>
        </div>
        <h1 className="hero-title">Explore English words with clarity and voice.</h1>
        <p className="hero-subtitle">
          Search any word to inspect definitions, examples, synonyms, and instant pronunciation backed by MySQL caching.
        </p>

        <SearchBar initialValue={queryText} loading={loading} onSearch={handleSearch} />

        <div className="starter-words" aria-label="Try sample words">
          <span className="starter-label">Try:</span>
          {FEATURED_WORDS.map((word) => (
            <SynonymButton key={word} word={word} onSelect={handleSearch} disabled={loading} />
          ))}
        </div>
      </section>

      <div className="workspace-grid">
        <div className="results-column" aria-live="polite">
          <ErrorMessage error={error} onDismiss={() => setError(null)} />

          {loading ? (
            <LoadingState message={`Searching for ${queryText || 'word'}...`} />
          ) : wordData ? (
            <article className="word-result-article" aria-label={`Dictionary entry for ${wordData.word}`}>
              <WordHeader wordData={wordData} />

              {wordData.meanings?.length > 0 ? (
                <div className="meanings-stack">
                  {wordData.meanings.map((meaning, idx) => (
                    <MeaningCard
                      key={meaning.id || `${meaning.part_of_speech}-${idx}`}
                      meaning={meaning}
                      onSynonymClick={handleSearch}
                      disabled={loading}
                    />
                  ))}
                </div>
              ) : (
                <div className="empty-card">
                  <p>No structured definitions were returned for “{wordData.word}”.</p>
                </div>
              )}

              <section className="related-summary-card" aria-label="Word relationships">
                <div className="related-block">
                  <h3>All Synonyms</h3>
                  {wordData.synonyms?.length > 0 ? (
                    <div className="chip-group">
                      {wordData.synonyms.map((syn) => (
                        <SynonymButton
                          key={`all-syn-${syn}`}
                          word={syn}
                          onSelect={handleSearch}
                          disabled={loading}
                        />
                      ))}
                    </div>
                  ) : (
                    <p className="muted-copy">No synonyms listed for this entry.</p>
                  )}
                </div>

                {wordData.antonyms?.length > 0 && (
                  <div className="related-block">
                    <h3>Antonyms</h3>
                    <div className="chip-group">
                      {wordData.antonyms.map((ant) => (
                        <span key={`all-ant-${ant}`} className="antonym-pill">
                          {ant}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </section>
            </article>
          ) : (
            <section className="empty-state-card">
              <h2>Ready when you are</h2>
              <p>
                Type an English word above or pick one of the starter terms to inspect phonetics, listen to audio pronunciation, and explore connected synonyms.
              </p>
            </section>
          )}
        </div>

        <SearchHistory
          history={history}
          isAuthenticated={isAuthenticated}
          loading={historyLoading}
          onSelectWord={handleSearch}
          onDeleteItem={deleteHistoryItem}
          onClearAll={clearAllHistory}
        />
      </div>
    </div>
  )
}
