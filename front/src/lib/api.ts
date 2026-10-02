import axios from 'axios'
import { parseApiError } from './errors'

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
    'X-Requested-With': 'XMLHttpRequest',
  },
})

let isRefreshing = false
let failedQueue: Array<{
  resolve: (value: unknown) => void
  reject: (error: unknown) => void
}> = []

function processQueue(error: unknown, success: boolean = false) {
  failedQueue.forEach((promise) => {
    if (error) {
      promise.reject(error)
    } else if (success) {
      promise.resolve(undefined)
    }
  })
  failedQueue = []
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    // Enrich error with userMessage BEFORE 401 handling
    error.userMessage = parseApiError(error).detail

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        })
          .then(() => api(originalRequest))
          .catch((err) => Promise.reject(err))
      }

      originalRequest._retry = true
      isRefreshing = true

      try {
        await axios.post(
          `${API_BASE_URL}/auth/refresh`,
          undefined,
          { withCredentials: true }
        )
        processQueue(null, true)
        return api(originalRequest)
      } catch (refreshError) {
        processQueue(refreshError, false)
        window.dispatchEvent(new CustomEvent('auth:logout'))
        return Promise.reject(refreshError)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(error)
  }
)

export default api
