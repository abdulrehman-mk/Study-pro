// Top level: restores the session, then shows the public pages (landing,
// sign in, sign up) or the signed-in workspace.
import { useCallback, useEffect, useState } from 'react'
import { api, getToken, setToken, setUnauthorizedHandler } from './api'
import { navigate, parseRoute, useRoute } from './lib/router'
import { ToastProvider } from './components/toast'
import { Spinner } from './components/ui'
import Landing from './auth/Landing'
import SignIn from './auth/SignIn'
import SignUp from './auth/SignUp'
import ForgotPassword from './auth/ForgotPassword'
import Workspace from './workspace/Workspace'

const PUBLIC_PAGES = ['', 'sign-in', 'sign-up', 'forgot-password']

export default function App() {
  const path = useRoute()
  const { page } = parseRoute(path)
  const [user, setUser] = useState(null)
  const [checking, setChecking] = useState(() => Boolean(getToken()))
  const [flash, setFlash] = useState({ text: '', email: '' })

  const [theme, setTheme] = useState(() => (document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'))
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try {
      localStorage.setItem('studywise_theme', theme)
    } catch {
      // Storage unavailable: the theme still applies for this visit
    }
  }, [theme])
  const toggleTheme = () => setTheme((t) => (t === 'dark' ? 'light' : 'dark'))

  const endSession = useCallback((message = '') => {
    setToken(null)
    setUser(null)
    setFlash({ text: message, email: '' })
    navigate('/sign-in')
  }, [setUser, setFlash])

  useEffect(() => {
    setUnauthorizedHandler(() => endSession('Your session ended. Please sign in again.'))
  }, [endSession])

  // Restore an existing session once
  useEffect(() => {
    if (!getToken()) return
    api('/api/auth/me')
      .then((data) => setUser(data.student))
      .catch(() => setToken(null))
      .finally(() => setChecking(false))
  }, [])

  // Keep the address in step with whether someone is signed in
  const isPublic = PUBLIC_PAGES.includes(page)
  useEffect(() => {
    if (checking) return
    if (user && isPublic) navigate('/overview', { replace: true })
    else if (!user && !isPublic) navigate('/sign-in', { replace: true })
  }, [user, isPublic, checking])

  const signedIn = (token, student) => {
    setToken(token)
    setFlash({ text: '', email: '' })
    setUser(student)
    navigate('/overview')
  }

  const signOut = async () => {
    try {
      await api('/api/auth/logout', { method: 'POST' })
    } catch {
      // The local session is cleared either way
    }
    endSession('You have signed out.')
  }

  if (checking || (user && isPublic) || (!user && !isPublic)) {
    return (
      <div className="boot" aria-busy="true">
        <Spinner />
      </div>
    )
  }

  return (
    <ToastProvider>
      {user ? (
        <Workspace user={user} onUserChange={setUser} onSignOut={signOut} theme={theme} onToggleTheme={toggleTheme} path={path} />
      ) : page === 'sign-in' ? (
        <SignIn onSignedIn={signedIn} flash={flash} />
      ) : page === 'sign-up' ? (
        <SignUp onVerified={(text, email) => { setFlash({ text, email }); navigate('/sign-in') }} />
      ) : page === 'forgot-password' ? (
        <ForgotPassword onDone={(text, email) => { setFlash({ text, email }); navigate('/sign-in') }} />
      ) : (
        <Landing theme={theme} onToggleTheme={toggleTheme} />
      )}
    </ToastProvider>
  )
}
