import { useState } from 'react'
import { api } from '../api'
import { validateLoginInput } from '../lib/validation'
import { Notice, Spinner } from '../components/ui'
import AuthShell from './AuthShell'
import PasswordInput from './PasswordInput'
import EmailField from './EmailField'

export default function SignIn({ onSignedIn, flash }) {
  const [email, setEmail] = useState(flash.email || '')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    const check = validateLoginInput(email, password)
    if (check.error) return setError(check.error)
    setBusy(true)
    try {
      const data = await api('/api/auth/login', { method: 'POST', body: { email: check.value, password }, auth: false })
      onSignedIn(data.token, data.student)
    } catch (err) {
      setError(err.message)
      setPassword('')
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthShell
      title="Sign in"
      subtitle="Welcome back. Pick up your study plan where you left it."
      footer={<>New to StudyWise? <a href="#/sign-up">Create an account</a></>}
    >
      <form className="form-stack" onSubmit={submit} noValidate>
        {flash.text && !error && <Notice type="success">{flash.text}</Notice>}
        {error && <Notice type="error">{error}</Notice>}
        <EmailField value={email} onChange={setEmail} autoFocus={!flash.email} />
        <div className="field">
          <div className="field-label-row">
            <label htmlFor="password" className="field-label">Password</label>
            <a href="#/forgot-password" className="small">Forgot password?</a>
          </div>
          <PasswordInput id="password" value={password} onChange={setPassword} autoComplete="current-password" autoFocus={Boolean(flash.email)} />
        </div>
        <button type="submit" className="btn btn-primary btn-lg btn-block" disabled={busy}>
          {busy && <Spinner />} Sign in
        </button>
      </form>
    </AuthShell>
  )
}
