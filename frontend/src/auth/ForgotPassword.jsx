// Reset a forgotten password: email, emailed code, then a new password.
import { useState } from 'react'
import { api } from '../api'
import { validateEmail, validateNewPassword } from '../lib/validation'
import EmailField from './EmailField'
import { Notice, PasswordChecklist, Spinner } from '../components/ui'
import AuthShell from './AuthShell'
import CodeStep from './CodeStep'
import PasswordInput from './PasswordInput'

export default function ForgotPassword({ onDone }) {
  const [step, setStep] = useState('email')
  const [email, setEmail] = useState('')
  const [sent, setSent] = useState(null)
  const [token, setToken] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const run = async (fn) => {
    setError('')
    setBusy(true)
    try {
      return await fn()
    } catch (err) {
      setError(err.message)
      return false
    } finally {
      setBusy(false)
    }
  }

  const sendCode = (e) => {
    e.preventDefault()
    const mail = validateEmail(email)
    if (mail.error) return setError(mail.error)
    run(async () => {
      const data = await api('/api/auth/forgot-password', { method: 'POST', auth: false, body: { email: mail.value } })
      setEmail(mail.value)
      setSent(data)
      setStep('code')
    })
  }

  const verify = (code) =>
    run(async () => {
      const data = await api('/api/auth/verify-reset-code', { method: 'POST', auth: false, body: { email, code } })
      setToken(data.resetToken)
      setStep('password')
      return true
    })

  const resend = async () => {
    setError('')
    try {
      const data = await api('/api/auth/forgot-password', { method: 'POST', auth: false, body: { email } })
      return { ok: true, retryAfter: data.resendAfterSeconds }
    } catch (err) {
      setError(err.message)
      return { ok: false, retryAfter: err.data?.retryAfterSeconds }
    }
  }

  const savePassword = (e) => {
    e.preventDefault()
    const pw = validateNewPassword(password, confirm, { email })
    if (pw.error) return setError(pw.error)
    run(async () => {
      await api('/api/auth/reset-password', { method: 'POST', auth: false, body: { token, password, confirmPassword: confirm } })
      onDone('Password updated. Sign in with your new password.', email)
    })
  }

  if (step === 'code') {
    return (
      <AuthShell title="Check your email" subtitle="Enter the code to choose a new password.">
        <CodeStep email={email} resendAfter={sent?.resendAfterSeconds} onSubmit={verify} onResend={resend}
          onBack={() => { setError(''); setStep('email') }} busy={busy} error={error} />
      </AuthShell>
    )
  }

  if (step === 'password') {
    return (
      <AuthShell title="Choose a new password" subtitle={`For ${email}. You will be signed out everywhere else.`}>
        <form className="form-stack" onSubmit={savePassword} noValidate>
          {error && <Notice type="error">{error}</Notice>}
          <div className="field">
            <label htmlFor="password">New password</label>
            <PasswordInput id="password" value={password} onChange={setPassword} autoComplete="new-password" autoFocus />
          </div>
          <div className="field">
            <label htmlFor="confirm">Confirm new password</label>
            <PasswordInput id="confirm" value={confirm} onChange={setConfirm} autoComplete="new-password" />
          </div>
          <PasswordChecklist password={password} confirm={confirm} email={email} />
          <button type="submit" className="btn btn-primary btn-lg btn-block" disabled={busy}>
            {busy && <Spinner />} Save password
          </button>
        </form>
      </AuthShell>
    )
  }

  return (
    <AuthShell
      title="Reset your password"
      subtitle="Enter the email you signed up with and we'll send a 6-digit code."
      footer={<>Remembered it? <a href="#/sign-in">Back to sign in</a></>}
    >
      <form className="form-stack" onSubmit={sendCode} noValidate>
        {error && <Notice type="error">{error}</Notice>}
        <EmailField value={email} onChange={setEmail} autoFocus />
        <button type="submit" className="btn btn-primary btn-lg btn-block" disabled={busy}>
          {busy && <Spinner />} Send code
        </button>
      </form>
    </AuthShell>
  )
}
