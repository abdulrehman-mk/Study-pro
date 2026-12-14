// One place for talking to the Flask API: base URL, session token and errors.

// The API address comes from VITE_API_URL at build time (see frontend/.env.example)
const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:5000').replace(/\/+$/, '')

const TOKEN_KEY = 'studywise_token'

export const getToken = () => {
  try {
    return localStorage.getItem(TOKEN_KEY)
  } catch {
    return null
  }
}

export const setToken = (token) => {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token)
    else localStorage.removeItem(TOKEN_KEY)
  } catch {
    // Storage unavailable (private mode): the session lasts for this tab only
  }
}

// Called when the server says the session is no longer valid
let onUnauthorized = () => {}
export const setUnauthorizedHandler = (fn) => {
  onUnauthorized = fn
}

class ApiError extends Error {
  constructor(message, status, data) {
    super(message)
    this.status = status
    this.data = data
  }
}

/**
 * Send a request and return the parsed JSON body.
 * Throws ApiError with the server's own message on a non-2xx response,
 * or a plain connection message when the server cannot be reached.
 */
export async function api(path, { method = 'GET', body, signal, auth = true } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  const token = getToken()
  if (auth && token) headers.Authorization = `Bearer ${token}`

  let response
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      signal,
    })
  } catch (err) {
    if (err.name === 'AbortError') throw err
    throw new ApiError('Cannot reach the StudyWise server. Check your connection and try again.', 0)
  }

  let data = {}
  try {
    data = await response.json()
  } catch {
    // Empty or non-JSON body
  }
  if (response.status === 401 && auth && token) onUnauthorized()
  if (!response.ok) {
    throw new ApiError(data.error || `Request failed (${response.status}).`, response.status, data)
  }
  return data
}

export const youtubeUrl = (videoId) => `https://www.youtube.com/watch?v=${encodeURIComponent(videoId)}`
