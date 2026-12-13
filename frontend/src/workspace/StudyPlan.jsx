// The stored study plan, a week at a time. Generating builds sessions from
// priorities, exam dates, deadlines and study hours; each session can be
// marked done or skipped. Regenerating keeps marked sessions.
import { useState } from 'react'
import { CalendarDays, Check, ChevronLeft, ChevronRight, Clock, RefreshCw } from 'lucide-react'
import { daysUntil, describeCountdown, formatIsoDate, formatTimestamp, parseIsoDate } from '../lib/dates'
import { EmptyState, Notice, SkeletonRows, Spinner } from '../components/ui'
import { courseColor, hoursText } from '../lib/format'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'
import PageHeader from './PageHeader'
import SessionRow from './SessionRow'
import StudyHoursDialog from './StudyHoursDialog'

export default function StudyPlan() {
  const { plan, planStale, generatePlan, courses, openTopic } = useWorkspace()
  const toast = useToast()
  const [busy, setBusy] = useState(false)
  const [weekIndex, setWeekIndex] = useState(0)
  const [hoursOpen, setHoursOpen] = useState(false)
  const [error, setError] = useState('')

  const generate = async () => {
    setBusy(true)
    setError('')
    try {
      const data = await generatePlan()
      const count = data.days.reduce((a, d) => a + d.sessions.filter((s) => s.status === 'planned').length, 0)
      toast(count ? `Plan ready: ${count} sessions` : 'Plan rebuilt')
      setWeekIndex(0)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  if (!plan) {
    return (
      <div className="page">
        <PageHeader title="Study plan" />
        <div className="panel"><SkeletonRows rows={6} /></div>
      </div>
    )
  }

  const hasPlan = Boolean(plan.generatedAt)
  const weeks = []
  for (let i = 0; i < plan.days.length; i += 7) weeks.push(plan.days.slice(i, i + 7))
  const week = weeks[Math.min(weekIndex, weeks.length - 1)] || []
  const weekHours = week.reduce((a, d) => a + d.sessions.reduce((b, s) => b + s.hours, 0), 0)
  const weekDone = week.reduce((a, d) => a + d.sessions.filter((s) => s.status === 'done').reduce((b, s) => b + s.hours, 0), 0)
  const weekSessions = week.flatMap((d) => d.sessions)
  const todaySessions = (plan?.days || []).find((d) => d.date === plan?.today)?.sessions || []
  const nextExam = (courses || [])
    .filter((c) => c.examDate && daysUntil(c.examDate) >= 0)
    .sort((a, b) => a.examDate.localeCompare(b.examDate))[0]
  const noHours = plan.days.slice(0, 7).every((d) => !d.availableHours)
  const examDates = new Map()
  for (const c of courses || []) {
    if (c.examDate) examDates.set(c.examDate, [...(examDates.get(c.examDate) || []), c])
  }
  const deadlineDates = new Map()
  for (const c of courses || []) {
    for (const d of c.deadlines || []) deadlineDates.set(d.dueDate, [...(deadlineDates.get(d.dueDate) || []), d])
  }

  return (
    <div className="page">
      <PageHeader
        title="Study plan"
        description={
          hasPlan
            ? `Built ${formatTimestamp(plan.generatedAt)}`
            : 'Turn your priorities and study hours into daily sessions before each exam.'
        }
        actions={
          <>
            <button type="button" className="btn btn-secondary" onClick={() => setHoursOpen(true)}><Clock size={16} /> Study hours</button>
            <button type="button" className="btn btn-primary" onClick={generate} disabled={busy || noHours}>
              {busy ? <Spinner /> : <RefreshCw size={16} />} {hasPlan ? 'Rebuild plan' : 'Build plan'}
            </button>
          </>
        }
      />

      {error && <Notice type="error">{error}</Notice>}
      {noHours && (
        <Notice type="info">
          Set how many hours you can study each day first. <button type="button" className="link-btn" onClick={() => setHoursOpen(true)}>Set study hours</button>
        </Notice>
      )}
      {hasPlan && planStale && (
        <Notice type="info">
          Your courses, topics or hours changed since this plan was built. Rebuild it to include the changes; sessions you marked stay as they are.
        </Notice>
      )}
      {plan.warnings.length > 0 && (
        <Notice type="warning">
          <ul>{plan.warnings.map((w) => <li key={w}>{w}</li>)}</ul>
        </Notice>
      )}

      {!hasPlan ? (
        <section className="panel">
          <EmptyState icon={CalendarDays} title="No plan yet"
            action={!noHours && <button type="button" className="btn btn-primary" onClick={generate} disabled={busy}>{busy && <Spinner />} Build plan</button>}>
            StudyWise fills each day's study hours with your highest-priority topics, at most one hour per topic a day,
            and never on or after an exam day.
          </EmptyState>
        </section>
      ) : (
        <>
        <section className="plan-summary" aria-label="This week at a glance">
          <div className="plan-stat plan-stat-wide">
            <span className="plan-stat-label">{weekIndex === 0 ? 'This week' : 'Selected week'}</span>
            <span className="plan-stat-value">{hoursText(weekDone)} <small>of {hoursText(weekHours)}</small></span>
            <span className="plan-progress"><span style={{ width: `${weekHours ? Math.round((100 * weekDone) / weekHours) : 0}%` }} /></span>
          </div>
          <div className="plan-stat">
            <span className="plan-stat-label">Sessions done</span>
            <span className="plan-stat-value">{weekSessions.filter((x) => x.status === 'done').length} <small>of {weekSessions.length}</small></span>
          </div>
          <div className="plan-stat">
            <span className="plan-stat-label">Today</span>
            <span className="plan-stat-value">{todaySessions.length} <small>{todaySessions.length === 1 ? 'session' : 'sessions'}</small></span>
          </div>
          <div className="plan-stat">
            <span className="plan-stat-label">Next exam</span>
            {nextExam ? (
              <>
                <span className="plan-stat-value plan-stat-text">{nextExam.courseName}</span>
                <span className="plan-stat-note">{describeCountdown(daysUntil(nextExam.examDate))}</span>
              </>
            ) : <span className="plan-stat-value plan-stat-text">None set</span>}
          </div>
        </section>
        <section className="panel">
          <div className="panel-head">
            <div className="week-nav">
              <button type="button" className="icon-btn" onClick={() => setWeekIndex((i) => Math.max(0, i - 1))} disabled={weekIndex === 0} aria-label="Previous week">
                <ChevronLeft size={16} />
              </button>
              <h2>
                {weekIndex === 0 ? 'This week' : weekIndex === 1 ? 'Next week' : `Week of ${formatIsoDate(week[0]?.date, { withYear: false })}`}
              </h2>
              <button type="button" className="icon-btn" onClick={() => setWeekIndex((i) => Math.min(weeks.length - 1, i + 1))} disabled={weekIndex >= weeks.length - 1} aria-label="Next week">
                <ChevronRight size={16} />
              </button>
            </div>
          </div>

          <div className="week-grid" role="list">
            {week.map((d) => {
              const date = parseIsoDate(d.date)
              const isToday = d.date === plan.today
              const isPast = d.date < plan.today
              const planned = d.sessions.reduce((a, s) => a + s.hours, 0)
              return (
                <div key={d.date} role="listitem" className={`day-col ${isToday ? 'today' : ''} ${isPast ? 'past' : ''}`}>
                  <div className="day-head">
                    <span className="day-name">{date.toLocaleDateString(undefined, { weekday: 'short' })}</span>
                    <span className="day-num num">{date.getDate()}</span>
                    <span className="day-hours num">{planned ? `${hoursText(planned)} of ${hoursText(d.availableHours)}` : d.availableHours ? `${hoursText(d.availableHours)} free` : 'Day off'}</span>
                    <span className="day-fill"><span style={{ width: `${d.availableHours ? Math.min(100, Math.round((100 * planned) / d.availableHours)) : 0}%` }} /></span>
                  </div>
                  {(examDates.get(d.date) || []).map((c) => (
                    <div key={`e${c.id}`} className="day-marker exam">{c.courseName} exam</div>
                  ))}
                  {(deadlineDates.get(d.date) || []).map((dl) => (
                    <div key={`d${dl.id}`} className="day-marker deadline">{dl.title} due</div>
                  ))}
                  <div className="day-sessions">
                    {d.sessions.map((s) => (
                      <button key={s.id} type="button" className={`block status-${s.status}`} onClick={() => openTopic(s.topicId)}
                        style={{ '--c': courseColor(s.courseId) }}
                        title={`${s.topicName}, ${s.courseName}, ${hoursText(s.hours)}${s.status !== 'planned' ? `, ${s.status}` : ''}`}>
                        <span className="block-title">{s.topicName}</span>
                        <span className="block-sub num">
                          {s.status === 'done' && <Check size={11} strokeWidth={2.5} aria-hidden="true" />}
                          {hoursText(s.hours)}{s.status === 'skipped' ? ' · skipped' : ''}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
              )
            })}
          </div>

          <div className="day-list">
            {week.filter((d) => d.date >= plan.today && (d.sessions.length || d.date === plan.today)).map((d) => (
              <DayGroup key={d.date} day={d} today={plan.today} />
            ))}
            {week.some((d) => d.date < plan.today && d.sessions.length) && (
              <details className="day-list-earlier">
                <summary>Earlier this week</summary>
                {week.filter((d) => d.date < plan.today && d.sessions.length).map((d) => (
                  <DayGroup key={d.date} day={d} today={plan.today} />
                ))}
              </details>
            )}
          </div>
        </section>
        </>
      )}

      {hasPlan && (
        <section className="panel hide-mobile">
          <div className="panel-head"><h2>Today's sessions</h2></div>
          {(() => {
            const today = plan.days.find((d) => d.date === plan.today)
            return today?.sessions.length ? (
              <ul className="session-list">{today.sessions.map((s) => <SessionRow key={s.id} session={s} />)}</ul>
            ) : <EmptyState title="Nothing planned today" compact />
          })()}
        </section>
      )}

      {hoursOpen && <StudyHoursDialog onClose={() => setHoursOpen(false)} />}
    </div>
  )
}

// One day of the phone-sized session list
function DayGroup({ day, today }) {
  return (
    <div className="day-list-group">
      <h3 className="day-list-head">
        {day.date === today ? 'Today' : parseIsoDate(day.date).toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'short' })}
        <span className="faint num">{hoursText(day.sessions.reduce((a, s) => a + s.hours, 0))}</span>
      </h3>
      {day.sessions.length ? (
        <ul className="session-list">
          {day.sessions.map((s) => <SessionRow key={s.id} session={s} showActions={day.date <= today} />)}
        </ul>
      ) : <p className="faint small" style={{ padding: '0 20px 12px' }}>Nothing planned.</p>}
    </div>
  )
}
