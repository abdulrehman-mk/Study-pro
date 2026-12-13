// Create an account in two steps: details, then the emailed code. The
// account exists only once the code is confirmed.
import { useState } from 'react'
import { api } from '../api'
import { validateAcademicProgram, validateFullName, validateNewPassword, validateSignupEmail } from '../lib/validation'
import EmailField from './EmailField'
import { Notice, PasswordChecklist, Spinner } from '../components/ui'
import AuthShell from './AuthShell'
import CodeStep from './CodeStep'
import PasswordInput from './PasswordInput'
import ProgramField from './ProgramField'

export default function SignUp({ onVerified }) {
  const [step, setStep] = useState('details')
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [programSelect, setProgramSelect] = useState('BS Computer Science')
  const [programCustom, setProgramCustom] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [sent, setSent] = useState(null)

  const submitDetails = async (e) => {
    e.preventDefault()
    setError('')
    const name = validateFullName(fullName)
    if (name.error) return setError(name.error)
    const mail = validateSignupEmail(email)
    if (mail.error) return setError(mail.error)
    const rawProgram = programSelect === 'Other' ? programCustom : programSelect
    if (!rawProgram.trim()) return setError('Please type your degree program.')
    const program = validateAcademicProgram(rawProgram)
    if (program.error) return setError(program.error)
    const pw = validateNewPassword(password, confirm, { email: mail.value, fullName: name.value })
    if (pw.error) return setError(pw.error)

    setBusy(true)
    try {
      const data = await api('/api/auth/register', {
        method: 'POST',
        auth: false,
        body: { fullName: name.value, email: mail.value, password, confirmPassword: confirm, academicProgram: program.value },
      })
      setEmail(mail.value)
      setSent(data)
      setStep('code')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const verify = async (code) => {
    setError('')
    setBusy(true)
    try {
      const data = await api('/api/auth/register/verify', { method: 'POST', auth: false, body: { email, code } })
      onVerified(data.message || 'Your account is ready. Sign in to continue.', email)
      return true
    } catch (err) {
      setError(err.message)
      return false
    } finally {
      setBusy(false)
    }
  }

  const resend = async () => {
    setError('')
    try {
      const data = await api('/api/auth/register/resend', { method: 'POST', auth: false, body: { email } })
      return { ok: true, retryAfter: data.resendAfterSeconds }
    } catch (err) {
      setError(err.message)
      return { ok: false, retryAfter: err.data?.retryAfterSeconds }
    }
  }

  if (step === 'code') {
    return (
      <AuthShell title="Check your email" subtitle="Step 2 of 2. Confirm your address to create the account.">
        <CodeStep email={email} resendAfter={sent?.resendAfterSeconds} onSubmit={verify} onResend={resend}
          onBack={() => { setError(''); setStep('details') }} busy={busy} error={error} />
      </AuthShell>
    )
  }

  return (
    <AuthShell
      title="Create your account"
      subtitle="Step 1 of 2. Your courses, priorities and plan stay private to you."
      footer={<>Already have an account? <a href="#/sign-in">Sign in</a></>}
    >
      <form className="form-stack" onSubmit={submitDetails} noValidate>
        {error && <Notice type="error">{error}</Notice>}
        <div className="field">
          <label htmlFor="fullName">Full name</label>
          <input id="fullName" className="input" autoComplete="name" value={fullName} maxLength={100}
            onChange={(e) => setFullName(e.target.value)} autoFocus />
        </div>
        <EmailField label="University or personal email" value={email} onChange={setEmail} strict />
        <ProgramField select={programSelect} custom={programCustom} onSelect={setProgramSelect} onCustom={setProgramCustom} />
        <div className="field">
          <label htmlFor="password">Password</label>
          <PasswordInput id="password" value={password} onChange={setPassword} autoComplete="new-password" describedBy="pw-rules" />
        </div>
        <div className="field">
          <label htmlFor="confirm">Confirm password</label>
          <PasswordInput id="confirm" value={confirm} onChange={setConfirm} autoComplete="new-password" />
        </div>
        <PasswordChecklist id="pw-rules" password={password} confirm={confirm} email={email} fullName={fullName} />
        <button type="submit" className="btn btn-primary btn-lg btn-block" disabled={busy}>
          {busy && <Spinner />} Continue
        </button>
      </form>
    </AuthShell>
  )
}
