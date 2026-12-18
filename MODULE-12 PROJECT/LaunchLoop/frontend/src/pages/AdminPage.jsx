import React, { useCallback, useEffect, useState } from 'react'
import { Trash2 } from 'lucide-react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import { extractApiError } from '../services/api.js'
import { dictionaryService } from '../services/dictionaryService.js'

export default function AdminPage() {
  const [users, setUsers] = useState([])
  const [words, setWords] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [usersData, wordsData] = await Promise.all([
        dictionaryService.getAdminUsers(1, 50),
        dictionaryService.getAdminWords(1, 50),
      ])
      setUsers(usersData.items || [])
      setWords(wordsData.items || [])
    } catch (err) {
      setError(extractApiError(err))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadData()
  }, [loadData])

  const handleDeleteWord = async (wordId) => {
    try {
      await dictionaryService.deleteAdminWord(wordId)
      setWords((prev) => prev.filter((item) => item.id !== wordId))
    } catch (err) {
      setError(extractApiError(err))
    }
  }

  return (
    <div className="container page-stack">
      <div className="admin-header">
        <h1>Admin Dashboard</h1>
        <button type="button" className="btn btn-secondary" onClick={loadData} disabled={loading}>
          Refresh
        </button>
      </div>

      <ErrorMessage error={error} onDismiss={() => setError(null)} />

      <section className="panel-card">
        <h2>Registered Users ({users.length})</h2>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Joined</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td>{u.id}</td>
                  <td>{u.name}</td>
                  <td>{u.email}</td>
                  <td>{u.role}</td>
                  <td>{new Date(u.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel-card">
        <h2>Cached Dictionary Words ({words.length})</h2>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Word</th>
                <th>Phonetic</th>
                <th>Source</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {words.map((w) => (
                <tr key={w.id}>
                  <td>{w.id}</td>
                  <td>{w.word}</td>
                  <td>{w.phonetic || '—'}</td>
                  <td>{w.source}</td>
                  <td>
                    <button
                      type="button"
                      className="btn-icon-danger"
                      onClick={() => handleDeleteWord(w.id)}
                      aria-label={`Delete cached word ${w.word}`}
                    >
                      <Trash2 size={15} aria-hidden="true" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}
