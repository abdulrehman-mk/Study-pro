// Initial diagnostic check for one topic (proposal 11.1 "initial quiz
// results"). The student writes up to ten multiple-choice questions, answers
// them, and the server marks the attempt and suggests a readiness state that
// the student may accept. Only the latest result is kept on screen; a full
// quiz system with history is FYP-II.
import { useEffect, useState } from 'react'
import { Check, ChevronDown, Pencil, Plus, Trash2, X } from 'lucide-react'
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
  const [step, setStep] = useState(0)
  const [showQuestions, setShowQuestions] = useState(false)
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

  const saveQuestion = async (another = false) => {
    const options = form.options.map((o) => o.trim())
    if (form.question.trim().length < 5) return setError('Write a question of at least 5 characters.')
    if (options.some((o) => !o)) return setError('Fill in every answer, or remove the empty ones.')
    if (new Set(options.map((o) => o.toLowerCase())).size !== options.length) return setError('Each answer must be different.')
    const body = { question: form.question.trim(), options, correctIndex: form.correctIndex, explanation: form.explanation.trim() || null }
    const data = editingId ? await send(`${base}/questions/${editingId}`, 'PUT', body) : await send(`${base}/questions`, 'POST', body)
    if (data) {
      setQuiz(data)
      if (another && data.questions.length < limits.maxQuestions) {
        setEditingId(null)
        setForm(EMPTY)
      } else setMode('overview')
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
    else if (mode === 'take') {
      if (step < questions.length - 1) setStep(step + 1)
      else submitAnswers()
    }
  }

  const start = () => {
    setAnswers({})
    setStep(0)
    setError('')
    setMode('take')
  }

  const setOption = (i, value) => setForm((f) => ({ ...f, options: f.options.map((o, j) => (j === i ? value : o)) }))
  const removeOption = (i) => setForm((f) => ({
    ...f,
    options: f.options.filter((_, j) => j !== i),
    correctIndex: f.correctIndex === i ? 0 : f.correctIndex > i ? f.correctIndex - 1 : f.correctIndex,
  }))

  const answered = Object.keys(answers).length
  const titles = { overview: 'Diagnostic check', edit: editingId ? 'Edit question' : 'Add question', take: `Question ${step + 1} of ${questions.length}`, result: 'Your result' }
  const latest = quiz?.latestAttempt

  let body
  if (!quiz) body = !error && <SkeletonRows rows={3} />
  else if (mode === 'edit') {
    body = (
      <>
        <p className="faint small">Question {editingId ? questions.findIndex((q) => q.id === editingId) + 1 : questions.length + 1} of up to {limits.maxQuestions}</p>
        <div className="field">
          <label htmlFor="q-text">Question</label>
          <textarea id="q-text" key={editingId ?? `new-${questions.length}`} className="input" rows={2} maxLength={300} value={form.question}
            placeholder="For example: Which traversal of a BST gives the keys in sorted order?"
            onChange={(e) => setForm({ ...form, question: e.target.value })} autoFocus />
        </div>
        <fieldset className="field quiz-options">
          <legend className="field-label">Answers <span className="faint">· tick the right one</span></legend>
          {form.options.map((opt, i) => (
            <div key={i} className={`quiz-option-row ${form.correctIndex === i ? 'is-right' : ''}`}>
              <input type="radio" name="correct" aria-label={`Answer ${i + 1} is the right one`} checked={form.correctIndex === i} onChange={() => setForm({ ...form, correctIndex: i })} />
              <input className="input" maxLength={150} placeholder={`Answer ${i + 1}`} value={opt} onChange={(e) => setOption(i, e.target.value)} />
              {form.correctIndex === i && <span className="right-tag small">Right</span>}
              {form.options.length > limits.minOptions && (
                <button type="button" className="icon-btn" onClick={() => removeOption(i)} aria-label={`Remove option ${i + 1}`}><X size={14} /></button>
              )}
            </div>
          ))}
          {form.options.length < limits.maxOptions && (
            <button type="button" className="btn btn-ghost btn-sm" style={{ justifySelf: 'start' }} onClick={() => setForm({ ...form, options: [...form.options, ''] })}>
              <Plus size={14} /> Add answer
            </button>
          )}
        </fieldset>
        <div className="field">
          <label htmlFor="q-expl">Why it's right <span className="faint">(optional, shown after the check)</span></label>
          <textarea id="q-expl" className="input" rows={2} maxLength={300} value={form.explanation} onChange={(e) => setForm({ ...form, explanation: e.target.value })} />
        </div>
      </>
    )
  } else if (mode === 'take') {
    const q = questions[step]
    body = (
      <div className="quiz-step">
        <div className="quiz-progress" aria-hidden="true">
          {questions.map((x, i) => <span key={x.id} className={i < step ? 'done' : i === step ? 'now' : ''} />)}
        </div>
        <fieldset key={q.id}>
          <legend className="quiz-q quiz-q-lg">{q.question}</legend>
          {q.options.map((opt, i) => (
            <label key={i} className={`quiz-choice ${answers[q.id] === i ? 'chosen' : ''}`}>
              <input type="radio" name={`q${q.id}`} checked={answers[q.id] === i} onChange={() => setAnswers({ ...answers, [q.id]: i })} />
              <span>{opt}</span>
            </label>
          ))}
        </fieldset>
      </div>
    )
  } else if (mode === 'result' && result) {
    const byId = Object.fromEntries(questions.map((q) => [q.id, q]))
    const matches = readiness === result.suggestedReadiness
    body = (
      <>
        <div className="quiz-score">
          <span className="quiz-score-main">{result.correct} of {result.total} right</span>
        </div>
        <div className="quiz-suggest">
          <p className="quiz-suggest-row">
            <span className="muted">Suggested readiness</span> <ReadinessBadge status={result.suggestedReadiness} />
          </p>
          {matches ? (
            <p className="small" style={{ color: 'var(--good)' }}><Check size={14} style={{ display: 'inline', verticalAlign: '-2px' }} /> Your readiness is set to this</p>
          ) : (
            <div className="quiz-suggest-actions">
              <button type="button" className="btn btn-primary btn-sm" onClick={accept} disabled={busy}>Use this</button>
              <span className="faint small">or keep <ReadinessBadge status={readiness} /></span>
            </div>
          )}
        </div>
        <details className="quiz-details">
          <summary>Review answers <ChevronDown size={14} aria-hidden="true" /></summary>
          <ol className="quiz-review">
            {result.results.map((r, n) => {
              const q = byId[r.questionId]
              if (!q) return null
              return (
                <li key={r.questionId} className={r.isCorrect ? 'right' : 'wrong'}>
                  <p className="quiz-q">{n + 1}. {q.question}</p>
                  <p className="small">
                    {r.isCorrect ? 'Right: ' : r.chosen === null || r.chosen === undefined ? 'Skipped. Answer: ' : `You chose "${q.options[r.chosen] ?? '?'}". Answer: `}
                    <strong>{q.options[r.correctIndex]}</strong>
                  </p>
                  {r.explanation && <p className="muted small">{r.explanation}</p>}
                </li>
              )
            })}
          </ol>
        </details>
      </>
    )
  } else {
    const questionList = (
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
    )
    body = questions.length === 0 ? (
      <>
        <ol className="quiz-steps">
          <li><span className="num">1</span>Write a few short questions on this topic, up to {limits.maxQuestions}</li>
          <li><span className="num">2</span>Answer them one at a time</li>
          <li><span className="num">3</span>See how ready you are, and update your readiness if you agree</li>
        </ol>
        <p className="faint small">Questions from your notes or past papers work best. Every check asks all of them.</p>
        <button type="button" className="btn btn-secondary" style={{ justifySelf: 'start' }} onClick={() => startEdit(null)}>
          <Plus size={14} /> Write the first question
        </button>
      </>
    ) : (
      <>
        {latest ? (
          <div className="latest-result">
            <span className="strong">{latest.correct} of {latest.total} right</span>
            <span className="muted small">Last check {formatTimestamp(latest.takenAt)}</span>
            <span className="latest-suggest"><span className="faint small">Suggested</span> <ReadinessBadge status={latest.suggestedReadiness} /></span>
          </div>
        ) : (
          <p className="muted">{questions.length} {questions.length === 1 ? 'question' : 'questions'} ready. Start when you are.</p>
        )}
        <div className="quiz-head">
          <button type="button" className="link-btn" onClick={() => setShowQuestions((v) => !v)} aria-expanded={showQuestions}>
            {showQuestions ? 'Hide' : 'Show'} your questions ({questions.length} of {limits.maxQuestions})
          </button>
          <button type="button" className="btn btn-ghost btn-sm" onClick={() => startEdit(null)} disabled={questions.length >= limits.maxQuestions}>
            <Plus size={14} /> Add question
          </button>
        </div>
        {showQuestions && questionList}
      </>
    )
  }

  const footers = {
    overview: (
      <>
        <button type="button" className="btn btn-secondary" onClick={onClose}>Close</button>
        <button type="button" className="btn btn-primary" onClick={start} disabled={!questions.length}>{latest ? 'Take it again' : 'Start check'}</button>
      </>
    ),
    edit: (
      <>
        <button type="button" className="btn btn-ghost foot-left" onClick={() => { setError(''); setMode('overview') }} disabled={busy}>Cancel</button>
        {!editingId && questions.length + 1 < limits.maxQuestions && (
          <button type="button" className="btn btn-secondary" onClick={() => saveQuestion(true)} disabled={busy}>Save and add another</button>
        )}
        <button type="submit" className="btn btn-primary" disabled={busy}>{busy && <Spinner />} Save question</button>
      </>
    ),
    take: (
      <>
        <button type="button" className="btn btn-ghost foot-left" onClick={() => setMode('overview')} disabled={busy}>Stop</button>
        <button type="button" className="btn btn-secondary" onClick={() => setStep(step - 1)} disabled={busy || step === 0}>Back</button>
        <button type="submit" className="btn btn-primary" disabled={busy || (step === questions.length - 1 && !answered)}>
          {busy && <Spinner />} {step < questions.length - 1 ? 'Next' : 'See result'}
        </button>
      </>
    ),
    result: (
      <>
        <button type="button" className="btn btn-secondary" onClick={() => setMode('overview')}>Back</button>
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
