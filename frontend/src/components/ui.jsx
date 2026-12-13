// Small building blocks shared by every page. Styles live in styles/components.css.
import { useEffect, useId, useRef, useState } from 'react'
import { AlertTriangle, Check, CircleCheck, Info, X } from 'lucide-react'
import { passwordChecks, passwordStrength } from '../lib/validation'
import { READINESS_META, readinessMeta } from '../lib/readiness'
import { courseColor } from '../lib/format'

// The mark: an S drawn as one study route, with a dot for where you go next
function LogoMark({ size = 20 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" aria-hidden="true" className="logo-mark">
      <rect x="1" y="1" width="22" height="22" rx="6" fill="var(--action)" />
      <path d="M17.5 7.5H9.2a2.35 2.35 0 0 0 0 4.7h5.6a2.35 2.35 0 0 1 0 4.7H6.5" stroke="var(--action-on)" strokeWidth="2.4" strokeLinecap="round" />
      <circle cx="17.5" cy="7.5" r="1.9" fill="var(--logo-dot)" />
    </svg>
  )
}

export function Wordmark({ size = 22 }) {
  return (
    <span className="wordmark">
      <LogoMark size={size} />
      <span>Study<span className="wordmark-wise">Wise</span></span>
    </span>
  )
}

export function CourseDot({ courseId }) {
  return <span className="course-dot" style={{ background: courseColor(courseId) }} aria-hidden="true" />
}

const PRIORITY_TONE = { High: 'urgent', Medium: 'attention', Low: 'neutral' }

export function PriorityBadge({ level }) {
  if (!level) return null
  return <span className={`badge badge-${PRIORITY_TONE[level]}`}>{level}</span>
}

const READINESS_BADGE = { well: 'good', improving: 'progress', practice: 'attention', revision: 'urgent', none: 'dashed' }

export function ReadinessBadge({ status }) {
  const meta = readinessMeta(status)
  return <span className={`badge badge-${READINESS_BADGE[meta.tone]}`}>{meta.short}</span>
}

export function ScoreBar({ score, level }) {
  const tone = level === 'High' ? 'urgent' : level === 'Medium' ? 'attention' : ''
  return (
    <span className="score" aria-label={`Score ${score} of 100`}>
      <span className="score-track">
        <span className={`score-fill ${tone}`} style={{ width: `${Math.max(2, score)}%`, display: 'block' }} />
      </span>
      <span className="score-value">{score}</span>
    </span>
  )
}

// Share of topics in each readiness state, as one bar
export function ReadinessBar({ topics, large = false, summary = false }) {
  const total = topics.length
  if (summary) {
    // The bar plus a plain count, so it reads without a legend
    const onTrack = topics.filter((t) => ['well', 'improving'].includes(readinessMeta(t.readinessStatus).tone)).length
    return (
      <span className="readiness-inline">
        <ReadinessBar topics={topics} large={large} />
        <span className="faint small num">{total ? `${onTrack} of ${total} on track` : 'No topics'}</span>
      </span>
    )
  }
  if (!total) return <span className={`readiness-bar ${large ? 'lg' : ''}`} aria-label="No topics yet" />
  const label = READINESS_META.map((m) => {
    const n = topics.filter((t) => readinessMeta(t.readinessStatus).value === m.value).length
    return n ? `${n} ${m.short.toLowerCase()}` : null
  }).filter(Boolean).join(', ')
  return (
    <span className={`readiness-bar ${large ? 'lg' : ''}`} role="img" aria-label={label}>
      {READINESS_META.map((m) => {
        const n = topics.filter((t) => readinessMeta(t.readinessStatus).value === m.value).length
        return n ? <span key={m.value} className={`tone-${m.tone}`} style={{ width: `${(100 * n) / total}%` }} title={`${n} ${m.short.toLowerCase()}`} /> : null
      })}
    </span>
  )
}

const NOTICE_ICON = { error: AlertTriangle, warning: AlertTriangle, success: CircleCheck, info: Info }

export function Notice({ type = 'error', children }) {
  const Icon = NOTICE_ICON[type]
  return (
    <div className={`notice notice-${type}`} role={type === 'error' ? 'alert' : 'status'}>
      <Icon size={16} aria-hidden="true" />
      <div>{children}</div>
    </div>
  )
}

export function Spinner() {
  return <span className="spinner" aria-hidden="true" />
}

export function EmptyState({ icon: Icon, title, children, action, compact = false }) {
  return (
    <div className={`empty ${compact ? 'compact' : ''}`}>
      {Icon && (
        <span className="empty-icon">
          <Icon size={20} aria-hidden="true" />
        </span>
      )}
      <h3>{title}</h3>
      {children && <p>{children}</p>}
      {action}
    </div>
  )
}

export function SkeletonRows({ rows = 4 }) {
  return (
    <div className="skeleton-rows" aria-busy="true" aria-label="Loading">
      {Array.from({ length: rows }, (_, i) => (
        <span key={i} className="skeleton" style={{ width: `${90 - i * 12}%` }} />
      ))}
    </div>
  )
}

// Low / Medium / High picker (confidence, importance). `allowClear` adds "Not set".
export function Segmented({ value, onChange, options, label, size, disabled }) {
  return (
    <div className={`segmented ${size || ''}`} role="group" aria-label={label}>
      {options.map((opt) => {
        const o = typeof opt === 'string' ? { value: opt, label: opt } : opt
        return (
          <button
            key={o.value}
            type="button"
            aria-pressed={value === o.value}
            onClick={() => onChange(o.value)}
            disabled={disabled}
          >
            {o.label}
          </button>
        )
      })}
    </div>
  )
}

// Live password requirements with a strength meter
export function PasswordChecklist({ password, confirm, email, fullName, id }) {
  const checks = passwordChecks(password, { email, fullName })
  const strength = passwordStrength(password, { email, fullName })
  const showMatch = confirm !== undefined && confirm.length > 0
  return (
    <div className="pw-checklist" id={id} aria-live="polite">
      {password && (
        <div className="pw-strength">
          <div className="pw-strength-bar">
            {[1, 2, 3, 4].map((n) => (
              <span key={n} className={`pw-seg ${n <= strength.score ? `pw-score-${strength.score}` : ''}`} />
            ))}
          </div>
          <span className="pw-strength-label">{strength.label}</span>
        </div>
      )}
      <ul className="pw-rules">
        {checks.map((c) => (
          <li key={c.label} className={c.met ? 'pw-rule met' : 'pw-rule'}>
            <Check size={12} aria-hidden="true" />
            {c.label}
          </li>
        ))}
        {showMatch && (
          <li className={password === confirm ? 'pw-rule met' : 'pw-rule unmet'}>
            {password === confirm ? <Check size={12} aria-hidden="true" /> : <X size={12} aria-hidden="true" />}
            Passwords match
          </li>
        )}
      </ul>
    </div>
  )
}

// Open dialogs and drawers, newest last, so Escape closes only the top one
const openLayers = []

// Keep keyboard focus inside a dialog and close it with Escape
function useDialogBehaviour(ref, onClose) {
  useEffect(() => {
    const node = ref.current
    openLayers.push(node)
    const previous = document.activeElement
    const focusables = () =>
      [...node.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])')].filter(
        (el) => !el.disabled && el.offsetParent !== null,
      )
    const auto = node.querySelector('[autofocus], [data-autofocus]')
    ;(auto || focusables()[0] || node).focus()
    const onKey = (e) => {
      if (e.key === 'Escape') {
        e.stopPropagation()
        onClose()
      } else if (e.key === 'Tab') {
        const items = focusables()
        if (!items.length) return
        const first = items[0]
        const last = items[items.length - 1]
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault()
          last.focus()
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault()
          first.focus()
        }
      }
    }
    node.addEventListener('keydown', onKey)
    // Escape still works when focus has left the dialog, e.g. after the focused button was replaced
    const onDocKey = (e) => {
      if (e.key === 'Escape' && !node.contains(document.activeElement) && openLayers[openLayers.length - 1] === node) onClose()
    }
    document.addEventListener('keydown', onDocKey)
    const { overflow } = document.body.style
    document.body.style.overflow = 'hidden'
    return () => {
      node.removeEventListener('keydown', onKey)
      document.removeEventListener('keydown', onDocKey)
      openLayers.splice(openLayers.indexOf(node), 1)
      document.body.style.overflow = overflow
      if (previous && previous.focus) previous.focus()
    }
    // onClose changes on every render of the parent; the handler reads the latest through the closure on each mount
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])
}

export function Dialog({ title, description, onClose, children, footer, wide = false, as = 'div', onSubmit }) {
  const ref = useRef(null)
  const titleId = useId()
  useDialogBehaviour(ref, onClose)
  const Body = as
  return (
    <div className="overlay" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <Body
        ref={ref}
        className={`dialog ${wide ? 'wide' : ''}`}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        tabIndex={-1}
        onSubmit={onSubmit}
        noValidate={as === 'form' ? true : undefined}
      >
        <div className="dialog-head">
          <div>
            <h2 id={titleId}>{title}</h2>
            {description && <p>{description}</p>}
          </div>
          <button type="button" className="icon-btn" onClick={onClose} aria-label="Close">
            <X size={16} />
          </button>
        </div>
        <div className="dialog-body">{children}</div>
        {footer && <div className="dialog-foot">{footer}</div>}
      </Body>
    </div>
  )
}

export function Drawer({ title, subtitle, onClose, children, actions }) {
  const ref = useRef(null)
  const titleId = useId()
  useDialogBehaviour(ref, onClose)
  return (
    <div className="overlay drawer-overlay" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <aside ref={ref} className="drawer" role="dialog" aria-modal="true" aria-labelledby={titleId} tabIndex={-1}>
        <div className="drawer-head">
          <div style={{ minWidth: 0 }}>
            {subtitle && <div className="cell-sub">{subtitle}</div>}
            <h2 id={titleId} style={{ fontSize: 20, lineHeight: '28px', letterSpacing: '-0.01em' }}>{title}</h2>
          </div>
          <div style={{ display: 'flex', gap: 4 }}>
            {actions}
            <button type="button" className="icon-btn" onClick={onClose} aria-label="Close">
              <X size={16} />
            </button>
          </div>
        </div>
        <div className="drawer-body">{children}</div>
      </aside>
    </div>
  )
}

// A button that opens a small list of actions
export function Menu({ label, icon, items, up = false, className = 'icon-btn' }) {
  const [open, setOpen] = useState(false)
  const wrap = useRef(null)
  useEffect(() => {
    if (!open) return
    const close = (e) => {
      if (!wrap.current?.contains(e.target)) setOpen(false)
    }
    const onKey = (e) => e.key === 'Escape' && setOpen(false)
    document.addEventListener('mousedown', close)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('mousedown', close)
      document.removeEventListener('keydown', onKey)
    }
  }, [open])
  return (
    <span className="menu-wrap" ref={wrap} onClick={(e) => e.stopPropagation()}>
      <button type="button" className={className} aria-label={label} aria-haspopup="menu" aria-expanded={open} onClick={() => setOpen((o) => !o)}>
        {icon}
      </button>
      {open && (
        <div className={`menu ${up ? 'up' : ''}`} role="menu">
          {items.map((item, i) =>
            item === 'divider' ? (
              <hr key={i} />
            ) : (
              <button
                key={item.label}
                type="button"
                role="menuitem"
                className={item.danger ? 'danger' : ''}
                onClick={() => {
                  setOpen(false)
                  item.onSelect()
                }}
              >
                {item.icon}
                {item.label}
              </button>
            ),
          )}
        </div>
      )}
    </span>
  )
}
