// Initial diagnostic check for one topic (proposal 11.1 "initial quiz
// results"). The student writes up to ten multiple-choice questions, answers
// them, and the server marks the attempt and suggests a readiness state that
// the student may accept. Only the latest result is kept on screen; a full
// quiz system with history is FYP-II.
import { useEffect, useState } from 'react'
import { Check, Pencil, Plus, Trash2, X } from 'lucide-react'
import { api } from '../api'
import { formatTimestamp } from '../lib/dates'
import { Dialog, Notice, ReadinessBadge, SkeletonRows, Spinner } from '../components/ui'
import { useWorkspace } from './Workspace'

const EMPTY = { question: '', options: ['', ''], correctIndex: 0, explanation: '' }

export default function DiagnosticDialog({ topic, onClose }) {
  const { refresh } = useWorkspace()
  const [quiz, setQuiz] = useState(null)
  const [mode, setMode] = useState('overview')
  const [form, setForm] = useState(EMPTY)
  const [editingId, setEditingId] = useState(null)
  const [answers, setAnswers] = useState({})
  const [result, setResult] = useState(null)
  const [readiness, setReadiness] = useState(topic.readinessStatus)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const base = `/api/topics/${topic.id}/quiz`

  useEffect(() => {
    const controller = new AbortController()
    api(base, { signal: controller.signal }).then(setQuiz).catch((err) => err.name !== 'AbortError' && setError(err.message))
    return () => controller.abort()
  }, [base])

  const send = async (path, method, body) => {
    setBusy(true)
    setError('')
    try {
      return await api(path, { method, body })
    } catch (err) {
      setError(err.message)
      return null
    } finally {
      setBusy(false)
    }
  }

  const limits = quiz?.limits || { maxQuestions: 10, minOptions: 2, maxOptions: 4 }
  const questions = quiz?.questions || []

  const startEdit = (q) => {
    setError('')
    setEditingId(q ? q.id : null)
    setForm(q ? { question: q.question, options: [...q.options], correctIndex: q.correctIndex, explanation: q.explanation || '' } : EMPTY)
    setMode('edit')
  }

  const saveQuestion = async () => {
    const options = form.options.map((o) => o.trim())
    if (form.question.trim().length < 5) return setError('Write a question of at least 5 characters.')
    if (options.some((o) => !o)) return setError('Fill in every option, or remove the empty ones.')
    if (new Set(options.map((o) => o.toLowerCase())).size !== options.length) return setError('Each option must be different.')
    const body = { question: form.question.trim(), options, correctIndex: form.correctIndex, explanation: form.explanation.trim() || null }
    const data = editingId ? await send(`${base}/questions/${editingId}`, 'PUT', body) : await send(`${base}/questions`, 'POST', body)
    if (data) {
      setQuiz(data)
      setMode('overview')
    }
  }

  const submitAnswers = async () => {
    const data = await send(`${base}/attempts`, 'POST', { answers })
    if (data) {
      setQuiz(data)
      setResult(data.result)
      setMode('result')
      refresh({ planChanged: true })
    }
  }

  const accept = async () => {
    const data = await send(`/api/topics/${topic.id}/readiness`, 'PUT', { readinessStatus: result.suggestedReadiness })
    if (data) {
      setReadiness(data.topic.readinessStatus)
      refresh({ planChanged: true })
    }
  }

  const onSubmit = (e) => {
    e.preventDefault()
    if (mode === 'edit') saveQuestion()
    else if (mode === 'take') submitAnswers()
  }

  const setOption = (i, value) => setForm((f) => ({ ...f, options: f.options.map((o, j) => (j === i ? value : o)) }))
  const removeOption = (i) => setForm((f) => ({
    ...f,
    options: f.options.filter((_, j) => j !== i),
    correctIndex: f.correctIndex === i ? 0 : f.correctIndex > i ? f.correctIndex - 1 : f.correctIndex,
  }))

  const answered = Object.keys(answers).length
  const titles = { overview: 'Diagnostic check', edit: editingId ? 'Edit question' : 'Add question', take: 'Answer the questions', result: 'Your result' }
  const latest = quiz?.latestAttempt

  let body
  if (!quiz) body = !error && <SkeletonRows rows={3} />
  else if (mode === 'edit') {
    body = (
      <>
        <div className="field">
          <label htmlFor="q-text">Question</label>
          <textarea id="q-text" className="input" rows={2} maxLength={300} value={form.question} onChange={(e) => setForm({ ...form, question: e.target.value })} autoFocus />
        </div>
        <fieldset className="field quiz-options">
          <legend className="field-label">Options, select the correct one</legend>
          {form.options.map((opt, i) => (
            <div key={i} className="quiz-option-row">
              <input type="radio" name="correct" aria-label={`Option ${i + 1} is correct`} checked={form.correctIndex === i} onChange={() => setForm({ ...form, correctIndex: i })} />
              <input className="input" maxLength={150} placeholder={`Option ${i + 1}`} value={opt} onChange={(e) => setOption(i, e.target.value)} />
              {form.options.length > limits.minOptions && (
                <button type="button" className="icon-btn" onClick={() => removeOption(i)} aria-label={`Remove option ${i + 1}`}><X size={14} /></button>
              )}
            </div>
          ))}
          {form.options.length < limits.maxOptions && (
            <button type="button" className="btn btn-ghost btn-sm" style={{ justifySelf: 'start' }} onClick={() => setForm({ ...form, options: [...form.options, ''] })}>
              <Plus size={14} /> Add option
            </button>
          )}
        </fieldset>
        <div className="field">
          <label htmlFor="q-expl">Explanation (optional, shown after answering)</label>
          <textarea id="q-expl" className="input" rows={2} maxLength={300} value={form.explanation} onChange={(e) => setForm({ ...form, explanation: e.target.value })} />
        </div>
      </>
    )
  } else if (mode === 'take') {
    body = (
      <ol className="quiz-take">
        {questions.map((q, n) => (
          <li key={q.id}>
            <fieldset>
              <legend className="quiz-q">{n + 1}. {q.question}</legend>
              {q.options.map((opt, i) => (
                <label key={i} className="quiz-choice">
                  <input type="radio" name={`q${q.id}`} checked={answers[q.id] === i} onChange={() => setAnswers({ ...answers, [q.id]: i })} />
                  <span>{opt}</span>
                </label>
              ))}
            </fieldset>
          </li>
        ))}
      </ol>
    )
  } else if (mode === 'result' && result) {
    const byId = Object.fromEntries(questions.map((q) => [q.id, q]))
    body = (
      <>
        <div className="quiz-score">
          <span className="num">{result.scorePercent}%</span>
          <span className="muted">{result.correct} of {result.total} correct</span>
        </div>
        <div className="quiz-suggest">
          <p>{result.reason}</p>
          <p className="quiz-suggest-row">
            <span className="faint small">Current</span> <ReadinessBadge status={readiness} />
            <span className="faint small">Suggested</span> <ReadinessBadge status={result.suggestedReadiness} />
          </p>
          {readiness === result.suggestedReadiness ? (
            <p className="small" style={{ color: 'var(--good)' }}><Check size={14} style={{ display: 'inline', verticalAlign: '-2px' }} /> Readiness matches your result.</p>
          ) : (
            <button type="button" className="btn btn-primary btn-sm" style={{ justifySelf: 'start' }} onClick={accept} disabled={busy}>
              Set readiness to {result.suggestedReadiness}
            </button>
          )}
        </div>
        <ol className="quiz-review">
          {result.results.map((r, n) => {
            const q = byId[r.questionId]
            if (!q) return null
            return (
              <li key={r.questionId} className={r.isCorrect ? 'right' : 'wrong'}>
                <p className="quiz-q">{n + 1}. {q.question}</p>
                <p className="small">
                  {r.isCorrect ? 'Correct: ' : r.chosen === null || r.chosen === undefined ? 'Skipped. Answer: ' : `You chose "${q.options[r.chosen] ?? '?'}". Answer: `}
                  <strong>{q.options[r.correctIndex]}</strong>
                </p>
                {r.explanation && <p className="muted small">{r.explanation}</p>}
              </li>
            )
          })}
        </ol>
      </>
    )
  } else {
    body = (
      <>
        <p className="muted">
          Write a few multiple-choice questions on this topic, then answer them to check how ready you are. The score
          suggests a readiness state and counts towards the topic's priority.
        </p>
        {latest && (
          <div className="latest-result">
            <span className="num latest-score">{latest.scorePercent}%</span>
            <span className="muted small">Last check {formatTimestamp(latest.takenAt)}, {latest.correct} of {latest.total} correct, suggested {latest.suggestedReadiness}</span>
          </div>
        )}
        <div className="quiz-head">
          <h3 className="field-label">Questions <span className="faint num">{questions.length}/{limits.maxQuestions}</span></h3>
          <button type="button" className="btn btn-secondary btn-sm" onClick={() => startEdit(null)} disabled={questions.length >= limits.maxQuestions}>
            <Plus size={14} /> Add question
          </button>
        </div>
        {questions.length === 0 ? (
          <p className="faint small">No questions yet.</p>
        ) : (
          <ol className="quiz-list">
            {questions.map((q) => (
              <li key={q.id}>
                <span>
                  <span className="quiz-q">{q.question}</span>
                  <span className="cell-sub">Answer: {q.options[q.correctIndex]}</span>
                </span>
                <span className="row-actions">
                  <button type="button" className="icon-btn" onClick={() => startEdit(q)} aria-label="Edit question" disabled={busy}><Pencil size={14} /></button>
                  <button type="button" className="icon-btn danger" disabled={busy} aria-label="Delete question"
                    onClick={async () => { const d = await send(`${base}/questions/${q.id}`, 'DELETE'); if (d) setQuiz(d) }}>
                    <Trash2 size={14} />
                  </button>
                </span>
              </li>
            ))}
          </ol>
        )}
      </>
    )
  }

  const footers = {
    overview: (
      <>
        <button type="button" className="btn btn-secondary" onClick={onClose}>Close</button>
        <button type="button" className="btn btn-primary" onClick={() => { setAnswers({}); setError(''); setMode('take') }} disabled={!questions.length}>Start check</button>
      </>
    ),
    edit: (
      <>
        <button type="button" className="btn btn-secondary" onClick={() => { setError(''); setMode('overview') }} disabled={busy}>Cancel</button>
        <button type="submit" className="btn btn-primary" disabled={busy}>{busy && <Spinner />} Save question</button>
      </>
    ),
    take: (
      <>
        <span className="faint small foot-left">{answered} of {questions.length} answered</span>
        <button type="button" className="btn btn-secondary" onClick={() => setMode('overview')} disabled={busy}>Cancel</button>
        <button type="submit" className="btn btn-primary" disabled={busy || !answered}>{busy && <Spinner />} Submit answers</button>
      </>
    ),
    result: (
      <>
        <button type="button" className="btn btn-secondary" onClick={() => setMode('overview')}>Back to questions</button>
        <button type="button" className="btn btn-primary" onClick={onClose}>Done</button>
      </>
    ),
  }

  return (
    <Dialog as="form" onSubmit={onSubmit} wide title={titles[mode]} description={`${topic.topicName} · ${topic.courseName}`} onClose={onClose} footer={footers[mode]}>
      {error && <Notice type="error">{error}</Notice>}
      {body}
    </Dialog>
  )
}
