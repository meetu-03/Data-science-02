import axios from 'axios'
import { getStoredToken } from '../utils/storage.js'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1').replace(/\/$/, '')

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 12000,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = getStoredToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function extractApiError(err) {
  if (axios.isCancel(err) || err?.name === 'CanceledError' || err?.code === 'ERR_CANCELED') {
    return { canceled: true, code: 'REQUEST_CANCELED', message: '' }
  }
  const serverError = err?.response?.data?.error
  if (serverError) {
    return {
      canceled: false,
      code: serverError.code || 'API_ERROR',
      message: serverError.message || 'Unable to complete the request.',
    }
  }
  if (err?.code === 'ECONNABORTED') {
    return {
      canceled: false,
      code: 'REQUEST_TIMEOUT',
      message: 'The request timed out. Please check your connection and try again.',
    }
  }
  return {
    canceled: false,
    code: 'NETWORK_ERROR',
    message: 'Unable to reach LexiPulse API. Please ensure the backend service is running.',
  }
}

export default api
