// Add or edit a course: name, exam date, credit hours and description.
// A course code is no longer asked for; an existing one is kept as it is.
import { useEffect, useState } from 'react'
import { api } from '../api'
import { todayIso } from '../lib/dates'
import {
  validateCourseCode,
  validateCourseDescription,
  validateCourseName,
  validateCreditHours,
  validateExamDate,
} from '../lib/validation'
import { Dialog, Notice, Spinner } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'

export default function CourseDialog({ course, onClose }) {
  const { user, courses, refresh, go } = useWorkspace()
  const toast = useToast()
  const editing = Boolean(course)
  const [name, setName] = useState(course?.courseName || '')
  const code = course?.courseCode || ''
  const [examDate, setExamDate] = useState(course?.examDate || '')
  const [creditHours, setCreditHours] = useState(course?.creditHours ? String(course.creditHours) : '')
  const [description, setDescription] = useState(course?.description || '')
  const [suggestions, setSuggestions] = useState([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (editing) return
    const controller = new AbortController()
    api(`/api/suggestions/courses?program=${encodeURIComponent(user.academicProgram)}`, { signal: controller.signal, auth: false })
      .then((d) => setSuggestions(d.suggestions || []))
      .catch(() => {})
    return () => controller.abort()
  }, [editing, user.academicProgram])

  const taken = new Set((courses || []).map((c) => c.courseName.toLowerCase()))
  const open = suggestions.filter((s) => !taken.has((s.name || s).toLowerCase()))

  const save = async (e) => {
    e.preventDefault()
    setError('')
    const checks = [
      validateCourseName(name),
      validateCourseCode(code),
      validateExamDate(examDate, course?.examDate),
      validateCreditHours(creditHours),
      validateCourseDescription(description),
    ]
    const failed = checks.find((c) => c.error)
    if (failed) return setError(failed.error)
    const [n, c, d, ch, desc] = checks.map((x) => x.value)
    setBusy(true)
    try {
      const body = { courseName: n, courseCode: c, examDate: d, creditHours: ch, description: desc }
      const data = editing
        ? await api(`/api/courses/${course.id}`, { method: 'PUT', body })
        : await api('/api/courses', { method: 'POST', body })
      await refresh()
      toast(editing ? `Saved ${data.course.courseName}` : `Added ${data.course.courseName}`)
      onClose()
      if (!editing) go(`/courses/${data.course.id}`)
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  const minDate = course?.examDate && course.examDate < todayIso() ? course.examDate : todayIso()

  return (
    <Dialog
      as="form"
      onSubmit={save}
      title={editing ? 'Edit course' : 'Add course'}
      description={editing ? null : 'Exam date and the rest are optional; you can add them later.'}
      onClose={onClose}
      footer={
        <>
          <button type="button" className="btn btn-secondary" onClick={onClose}>Cancel</button>
          <button type="submit" className="btn btn-primary" disabled={busy}>{busy && <Spinner />} {editing ? 'Save course' : 'Add course'}</button>
        </>
      }
    >
      {error && <Notice type="error">{error}</Notice>}
      {open.length > 0 && (
        <div className="field">
          <span className="field-label">Suggested for {user.academicProgram}</span>
          <div className="chips">
            {open.map((s) => {
              const label = s.name || s
              return (
                <button key={label} type="button" className="chip" aria-pressed={name === label}
                  onClick={() => setName(label)}>
                  {label}
                </button>
              )
            })}
          </div>
        </div>
      )}
      <div className="field">
        <label htmlFor="c-name">Course name</label>
        <input id="c-name" className="input" value={name} onChange={(e) => setName(e.target.value)} maxLength={150} autoFocus={editing || !open.length} />
      </div>
      <div className="form-row">
        <div className="field">
          <label htmlFor="c-exam">Exam date</label>
          <input id="c-exam" className="input" type="date" value={examDate} min={minDate} onChange={(e) => setExamDate(e.target.value)} />
        </div>
        <div className="field">
          <label htmlFor="c-credits">Credit hours</label>
          <input id="c-credits" className="input num" inputMode="numeric" value={creditHours} onChange={(e) => setCreditHours(e.target.value)} placeholder="1 to 6" />
        </div>
      </div>
      <span className="field-hint">No exam date yet? Topics are still ranked; urgency is just left out.</span>
      <div className="field">
        <label htmlFor="c-desc">Description</label>
        <textarea id="c-desc" className="input" rows={3} value={description} onChange={(e) => setDescription(e.target.value)} maxLength={500}
          placeholder="Instructor, room, what the course covers" />
      </div>
    </Dialog>
  )
}
