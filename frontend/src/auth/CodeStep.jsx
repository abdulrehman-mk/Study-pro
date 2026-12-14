// Enter the 6-digit code sent by email (sign-up and password reset).
import { useEffect, useState } from 'react'
import { ArrowLeft } from 'lucide-react'
import { validateEmailCode } from '../lib/validation'
import { Notice, Spinner } from '../components/ui'

export default function CodeStep({ email, resendAfter, onSubmit, onResend, onBack, busy, error }) {
  const [code, setCode] = useState('')
  const [localError, setLocalError] = useState('')
  const [notice, setNotice] = useState('')
  const [resendAt, setResendAt] = useState(() => Date.now() + (resendAfter || 60) * 1000)
  const [now, setNow] = useState(() => Date.now())
  const [resending, setResending] = useState(false)

  useEffect(() => {
    if (resendAt <= now) return
    const t = setTimeout(() => setNow(Date.now()), 1000)
    return () => clearTimeout(t)
  }, [resendAt, now])

  const wait = Math.max(0, Math.ceil((resendAt - now) / 1000))

  const submit = (e) => {
    e.preventDefault()
    const check = validateEmailCode(code)
    if (check.error) return setLocalError(check.error)
    setLocalError('')
    setNotice('')
    onSubmit(check.value).then((ok) => {
      if (!ok) setCode('')
    })
  }

  const resend = async () => {
    setLocalError('')
    setNotice('')
    setResending(true)
    const result = await onResend()
    setResending(false)
    if (result?.ok) {
      setCode('')
      setNotice('A new code is on its way. Earlier codes no longer work.')
    }
    if (result?.retryAfter) {
      setNow(Date.now())
      setResendAt(Date.now() + result.retryAfter * 1000)
    }
  }

  const shown = localError || error
  return (
    <form className="form-stack" onSubmit={submit} noValidate>
      <p className="muted">
        We sent a 6-digit code to <strong className="text-strong">{email}</strong>. It expires in 10 minutes.
      </p>
      {shown && <Notice type="error">{shown}</Notice>}
      {notice && !shown && <Notice type="success">{notice}</Notice>}
      <div className="field">
        <label htmlFor="code">Verification code</label>
        <input id="code" className="input code-input num" inputMode="numeric" autoComplete="one-time-code"
          maxLength={7} value={code} onChange={(e) => setCode(e.target.value)} autoFocus />
      </div>
      <button type="submit" className="btn btn-primary btn-lg btn-block" disabled={busy}>
        {busy && <Spinner />} Verify code
      </button>
      <div className="code-actions">
        <button type="button" className="link-btn muted-link" onClick={onBack}>
          <ArrowLeft size={14} /> Change email
        </button>
        <button type="button" className="link-btn" onClick={resend} disabled={wait > 0 || resending}>
          {wait > 0 ? <>Resend in <span className="num">{wait}s</span></> : 'Resend code'}
        </button>
      </div>
    </form>
  )
}
