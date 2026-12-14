// Hours available on each weekday (FR-44), used by the planner.
import { useEffect, useState } from 'react'
import { api } from '../api'
import { WEEKDAYS, validateStudyHours } from '../lib/validation'
import { Dialog, Notice, SkeletonRows, Spinner } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'

export function StudyHoursForm({ onSaved, footer }) {
  const { setPlanStale, loadPlan } = useWorkspace()
  const [hours, setHours] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    api('/api/profile')
      .then((d) => setHours(d.studyHours.map((h) => (h === null ? '' : String(h)))))
      .catch((err) => setError(err.message))
  }, [])

  const total = (hours || []).reduce((a, h) => a + (Number(h) || 0), 0)

  const save = async (e) => {
    e.preventDefault()
    const check = validateStudyHours(hours)
    if (check.error) return setError(check.error)
    setBusy(true)
    setError('')
    try {
      await api('/api/profile/study-hours', { method: 'PUT', body: { hours: check.value } })
      setPlanStale(true)
      await loadPlan()
      onSaved?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  if (!hours) return error ? <Notice type="error">{error}</Notice> : <SkeletonRows rows={3} />

  return (
    <form onSubmit={save} noValidate className="form-stack">
      {error && <Notice type="error">{error}</Notice>}
      <div className="hours-grid">
        {WEEKDAYS.map((day, i) => (
          <div key={day} className="field">
            <label htmlFor={`h${i}`}>{day.slice(0, 3)}</label>
            <input id={`h${i}`} className="input num" inputMode="decimal" value={hours[i]} placeholder="0"
              onChange={(e) => setHours(hours.map((h, j) => (j === i ? e.target.value : h)))} aria-describedby="hours-hint" />
          </div>
        ))}
      </div>
      <p id="hours-hint" className="field-hint">
        Whole or half hours, 0 to 16 a day. <span className="num">{total}</span> hours a week in total.
      </p>
      {footer(busy)}
    </form>
  )
}

export default function StudyHoursDialog({ onClose }) {
  const toast = useToast()
  return (
    <Dialog title="Study hours" description="How long you can study on each day of the week." onClose={onClose} wide>
      <StudyHoursForm
        onSaved={() => { toast('Study hours saved'); onClose() }}
        footer={(busy) => (
          <div className="dialog-actions">
            <button type="button" className="btn btn-secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn btn-primary" disabled={busy}>{busy && <Spinner />} Save hours</button>
          </div>
        )}
      />
    </Dialog>
  )
}
