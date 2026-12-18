import React, { useEffect, useState } from 'react'
import { useAuth } from '../hooks/useAuth.js'
import { dictionaryService } from '../services/dictionaryService.js'
import { extractApiError } from '../services/api.js'
import ErrorMessage from '../components/ErrorMessage.jsx'

export default function ProfilePage() {
  const { user } = useAuth()
  const [historyItems, setHistoryItems] = useState([])
  const [totalHistory, setTotalHistory] = useState(0)
  const [error, setError] = useState(null)

  useEffect(() => {
    let active = true
    dictionaryService
      .getHistory(1, 20)
      .then((data) => {
        if (active) {
          setHistoryItems(data.items || [])
          setTotalHistory(data.total || 0)
        }
      })
      .catch((err) => {
        if (active) setError(extractApiError(err))
      })
    return () => {
      active = false
    }
  }, [])

  return (
    <div className="container page-stack">
      <section className="panel-card">
        <h1>Account Profile</h1>
        <dl className="profile-details">
          <div>
            <dt>Name</dt>
            <dd>{user?.name}</dd>
          </div>
          <div>
            <dt>Email</dt>
            <dd>{user?.email}</dd>
          </div>
          <div>
            <dt>Role</dt>
            <dd className="badge badge-subtle">{user?.role}</dd>
          </div>
          <div>
            <dt>Saved Searches</dt>
            <dd>{totalHistory}</dd>
          </div>
        </dl>
      </section>

      <section className="panel-card">
        <h2>Recent Account History</h2>
        <ErrorMessage error={error} onDismiss={() => setError(null)} />
        {historyItems.length === 0 ? (
          <p className="muted-copy">No searches recorded in your account yet.</p>
        ) : (
          <ul className="simple-history-list">
            {historyItems.map((item) => (
              <li key={item.id}>
                <strong>{item.word}</strong>
                <span>{item.phonetic || 'No phonetic'}</span>
                <span>{new Date(item.searched_at).toLocaleString()}</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
