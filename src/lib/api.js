import axios from 'axios'
import { clearTokens, getRefreshToken, setTokens } from './authStorage'

/**
 * Client HTTP vers l’API Django OrientIA.
 * - Dev : laisser VITE_API_URL vide → requêtes /api via le proxy Vite (voir vite.config.js).
 * - Build / API distante : définir VITE_API_URL (sans slash final), ex. https://api.example.com
 */
const envUrl = String(import.meta.env.VITE_API_URL ?? '')
  .trim()
  .replace(/\/$/, '')
const baseURL =
  envUrl || (import.meta.env.DEV ? '' : 'http://127.0.0.1:8000')

export const api = axios.create({
  baseURL,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('orientia_access')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error?.config
    const status = error?.response?.status

    if (!original || status !== 401) throw error
    if (original._retry) throw error
    if (String(original.url || '').includes('/api/auth/token/refresh/')) throw error

    const refresh = getRefreshToken()
    if (!refresh) {
      clearTokens()
      throw error
    }

    original._retry = true
    try {
      const { data } = await axios.post(
        `${baseURL}/api/auth/token/refresh/`,
        { refresh },
        { headers: { 'Content-Type': 'application/json' } },
      )
      if (data?.access) setTokens(data.access, refresh)
      original.headers = original.headers || {}
      original.headers.Authorization = `Bearer ${data.access}`
      return api(original)
    } catch (e) {
      clearTokens()
      throw e
    }
  },
)

export default api
