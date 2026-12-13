// Add or edit an assignment or other deadline of a course.
import { useState } from 'react'
import { api } from '../api'
import { todayIso } from '../lib/dates'
import { validateDeadlineTitle, validateDueDate } from '../lib/validation'
import { Dialog, Notice, Spinner } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'

export default function DeadlineDialog({ course, deadline, onClose }) {
  const { refresh } = useWorkspace()
  const toast = useToast()
  const editing = Boolean(deadline)
  const [title, setTitle] = useState(deadline?.title || '')
  const [dueDate, setDueDate] = useState(deadline?.dueDate || '')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const save = async (e) => {
    e.preventDefault()
    const t = validateDeadlineTitle(title)
    if (t.error) return setError(t.error)
    const d = validateDueDate(dueDate, deadline?.dueDate)
    if (d.error) return setError(d.error)
    setBusy(true)
    setError('')
    try {
      const body = { title: t.value, dueDate: d.value }
      if (editing) await api(`/api/deadlines/${deadline.id}`, { method: 'PUT', body })
      else await api(`/api/courses/${course.id}/deadlines`, { method: 'POST', body })
      await refresh()
      toast(editing ? 'Deadline saved' : `Added ${t.value}`)
      onClose()
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  const minDate = deadline?.dueDate && deadline.dueDate < todayIso() ? deadline.dueDate : todayIso()

  return (
    <Dialog
      as="form"
      onSubmit={save}
      title={editing ? 'Edit deadline' : 'Add deadline'}
      description={`${course.courseName}. A near deadline raises the priority of this course's topics.`}
      onClose={onClose}
      footer={
        <>
          <button type="button" className="btn btn-secondary" onClick={onClose}>Cancel</button>
          <button type="submit" className="btn btn-primary" disabled={busy}>{busy && <Spinner />} {editing ? 'Save deadline' : 'Add deadline'}</button>
        </>
      }
    >
      {error && <Notice type="error">{error}</Notice>}
      <div className="field">
        <label htmlFor="d-title">Title</label>
        <input id="d-title" className="input" value={title} onChange={(e) => setTitle(e.target.value)} maxLength={150} placeholder="e.g. Assignment 2" autoFocus />
      </div>
      <div className="field">
        <label htmlFor="d-date">Due date</label>
        <input id="d-date" className="input" type="date" value={dueDate} min={minDate} onChange={(e) => setDueDate(e.target.value)} />
      </div>
    </Dialog>
  )
}
