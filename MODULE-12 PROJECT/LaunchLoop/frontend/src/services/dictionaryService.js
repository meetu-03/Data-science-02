import api from './api.js'

export const dictionaryService = {
  async searchWord(word, signal) {
    const response = await api.post('/words/search', { word }, { signal })
    return response.data.data
  },

  async getWord(word, signal) {
    const response = await api.get(`/words/${encodeURIComponent(word)}`, { signal })
    return response.data.data
  },

  async getRelatedWords(word, signal) {
    const response = await api.get(`/words/${encodeURIComponent(word)}/related`, { signal })
    return response.data.data
  },

  async getHistory(page = 1, limit = 20, signal) {
    const response = await api.get('/history', { params: { page, limit }, signal })
    return response.data.data
  },

  async deleteHistoryItem(id) {
    const response = await api.delete(`/history/${id}`)
    return response.data.data
  },

  async clearHistory() {
    const response = await api.delete('/history')
    return response.data.data
  },

  async getAdminUsers(page = 1, limit = 20) {
    const response = await api.get('/admin/users', { params: { page, limit } })
    return response.data.data
  },

  async getAdminWords(page = 1, limit = 20) {
    const response = await api.get('/admin/words', { params: { page, limit } })
    return response.data.data
  },

  async deleteAdminWord(id) {
    const response = await api.delete(`/admin/words/${id}`)
    return response.data.data
  },
}
