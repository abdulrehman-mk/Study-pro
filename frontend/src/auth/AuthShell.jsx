// Two-column frame for sign in, sign up and password reset: the form on the
// left, a short animated example of the product on the right.
import { Wordmark } from '../components/ui'
import AuthStory from './AuthStory'

export default function AuthShell({ title, subtitle, children, footer }) {
  return (
    <div className="auth">
      <main className="auth-main" id="main">
        <a href="#/" className="auth-brand" aria-label="StudyWise home">
          <Wordmark />
        </a>
        <div className="auth-form-wrap">
          <h1 className="auth-title">{title}</h1>
          {subtitle && <p className="auth-subtitle">{subtitle}</p>}
          {children}
          {footer && <div className="auth-footer">{footer}</div>}
        </div>
      </main>
      <AuthStory />
    </div>
  )
}
