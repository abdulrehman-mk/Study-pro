// Email input that checks the address when the student leaves the field,
// and offers the corrected address when a big provider's name is misspelled.
import { useState } from 'react'
import { validateEmail, validateSignupEmail } from '../lib/validation'

export default function EmailField({ id = 'email', label = 'Email', value, onChange, strict = false, autoFocus = false }) {
  const [touched, setTouched] = useState(false)
  const check = (strict ? validateSignupEmail : validateEmail)(value)
  const show = touched && value.trim() !== '' && check.error
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input id={id} className="input" type="email" inputMode="email" autoComplete="email" spellCheck={false}
        autoCapitalize="none" value={value} maxLength={254} autoFocus={autoFocus}
        aria-invalid={show ? 'true' : undefined} aria-describedby={show ? `${id}-error` : undefined}
        onChange={(e) => onChange(e.target.value)} onBlur={() => setTouched(true)} />
      {show && (
        <span className="field-error" id={`${id}-error`}>
          {check.suggestion ? (
            <>
              Did you mean{' '}
              <button type="button" className="link-btn" onClick={() => onChange(check.suggestion)}>{check.suggestion}</button>?
            </>
          ) : check.error}
        </span>
      )}
    </div>
  )
}
