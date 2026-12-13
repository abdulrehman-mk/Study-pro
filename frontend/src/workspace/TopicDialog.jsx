// Add or edit a topic: name, importance, confidence and readiness.
import { useEffect, useState } from 'react'
import { api } from '../api'
import { validateTopicName } from '../lib/validation'
import { READINESS_META } from '../lib/readiness'
import { Dialog, Notice, Segmented, Spinner } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'

const LEVELS = [
  { value: '', label: 'Not set' },
  { value: 'Low', label: 'Low' },
  { value: 'Medium', label: 'Medium' },
  { value: 'High', label: 'High' },
]

export default function TopicDialog({ course, topic, onClose }) {
  const { refresh } = useWorkspace()
  const toast = useToast()
  const editing = Boolean(topic)
  const [name, setName] = useState(topic?.topicName || '')
  const [importance, setImportance] = useState(topic?.importance || '')
  const [confidence, setConfidence] = useState(topic?.confidence || '')
  const [readiness, setReadiness] = useState(topic?.readinessStatus || 'Not Yet Assessed')
  const [suggestions, setSuggestions] = useState([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (editing) return
    const controller = new AbortController()
    api(`/api/suggestions/topics?course=${encodeURIComponent(course.courseName)}`, { signal: controller.signal, auth: false })
      .then((d) => setSuggestions(d.suggestions || []))
      .catch(() => {})
    return () => controller.abort()
  }, [editing, course.courseName])

  const taken = new Set(course.topics.map((t) => t.topicName.toLowerCase()))
  const open = suggestions.filter((s) => !taken.has(s.toLowerCase()))

  const save = async (e) => {
    e.preventDefault()
    const check = validateTopicName(name)
    if (check.error) return setError(check.error)
    setBusy(true)
    setError('')
    try {
      const body = { topicName: check.value, importance: importance || null, confidence: confidence || null, readinessStatus: readiness }
      const data = editing
        ? await api(`/api/topics/${topic.id}`, { method: 'PUT', body })
        : await api(`/api/courses/${course.id}/topics`, { method: 'POST', body })
      await refresh()
      toast(editing ? `Saved ${data.topic.topicName}` : `Added ${data.topic.topicName}`)
      onClose()
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  // Add every remaining suggestion at once, unrated, so the student can rate them afterwards
  const addAll = async () => {
    setBusy(true)
    setError('')
    let added = 0
    try {
      for (const topicName of open) {
        await api(`/api/courses/${course.id}/topics`, { method: 'POST', body: { topicName, importance: null, confidence: null, readinessStatus: 'Not Yet Assessed' } })
        added += 1
      }
      await refresh()
      toast(`Added ${added} topics to ${course.courseName}`)
      onClose()
    } catch (err) {
      if (added) await refresh()
      setError(added ? `Added ${added} topics, then: ${err.message}` : err.message)
      setBusy(false)
    }
  }

  return (
    <Dialog
      as="form"
      onSubmit={save}
      title={editing ? 'Edit topic' : `Add topic to ${course.courseName}`}
      onClose={onClose}
      footer={
        <>
          <button type="button" className="btn btn-secondary" onClick={onClose}>Cancel</button>
          <button type="submit" className="btn btn-primary" disabled={busy}>{busy && <Spinner />} {editing ? 'Save topic' : 'Add topic'}</button>
        </>
      }
    >
      {error && <Notice type="error">{error}</Notice>}
      {open.length > 0 && (
        <div className="field">
          <div className="field-label-row">
            <span className="field-label">Suggested topics</span>
            {open.length > 1 && (
              <button type="button" className="btn btn-ghost btn-sm" onClick={addAll} disabled={busy}>Add all {open.length}</button>
            )}
          </div>
          <div className="chips">
            {open.map((s) => (
              <button key={s} type="button" className="chip" aria-pressed={name === s} onClick={() => setName(s)}>{s}</button>
            ))}
          </div>
        </div>
      )}
      <div className="field">
        <label htmlFor="t-name">Topic name</label>
        <input id="t-name" className="input" value={name} onChange={(e) => setName(e.target.value)} maxLength={200} autoFocus={editing || !open.length} />
      </div>
      <div className="field">
        <span className="field-label" id="t-imp">Importance</span>
        <Segmented label="Importance" value={importance} onChange={setImportance} options={LEVELS} />
        <span className="field-hint">How much of the exam or course this topic carries.</span>
      </div>
      <div className="field">
        <span className="field-label">Confidence</span>
        <Segmented label="Confidence" value={confidence} onChange={setConfidence} options={LEVELS} />
        <span className="field-hint">How well you understand it right now.</span>
      </div>
      <div className="field">
        <label htmlFor="t-ready">Readiness</label>
        <select id="t-ready" className="input" value={readiness} onChange={(e) => setReadiness(e.target.value)}>
          {READINESS_META.map((m) => <option key={m.value} value={m.value}>{m.value}</option>)}
        </select>
      </div>
    </Dialog>
  )
}
