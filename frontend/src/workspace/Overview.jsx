// Academic overview: today's sessions, what is coming up, top priorities and
// this week's progress, all from the student's own data.
import { ArrowRight, BookOpen, CalendarDays, Plus } from 'lucide-react'
import { addDaysIso, daysUntil, describeCountdown, parseIsoDate, todayIso } from '../lib/dates'
import { CourseDot, EmptyState, PriorityBadge, ReadinessBar, ScoreBar, SkeletonRows } from '../components/ui'
import { WeekHoursChart } from '../components/charts'
import { READINESS_META, readinessMeta } from '../lib/readiness'
import { useWorkspace } from './Workspace'
import PageHeader from './PageHeader'
import SessionRow from './SessionRow'
import { hoursText } from '../lib/format'

const needsAttention = (t) =>
  t.confidence === 'Low' || t.readinessStatus === 'Needs Practice' || t.readinessStatus === 'Needs Revision'

function upcomingItems(courses) {
  const items = []
  for (const c of courses) {
    if (c.examDate && daysUntil(c.examDate) >= 0) {
      items.push({ key: `e${c.id}`, kind: 'Exam', title: c.courseName, date: c.examDate, course: c })
    }
    for (const d of c.deadlines || []) {
      if (daysUntil(d.dueDate) >= 0) items.push({ key: `d${d.id}`, kind: 'Deadline', title: d.title, date: d.dueDate, course: c })
    }
  }
  return items.sort((a, b) => a.date.localeCompare(b.date) || a.kind.localeCompare(b.kind))
}

export function Countdown({ date }) {
  const days = daysUntil(date)
  return <span className={`countdown ${days <= 7 ? 'soon' : ''}`}>{describeCountdown(days)}</span>
}

// Per course: exam countdown, readiness and hours studied against hours needed
function CourseProgress({ courses, progress, openCourse }) {
  const rows = courses
    .filter((c) => c.topics.length)
    .map((c) => ({ course: c, p: (progress || []).find((x) => x.courseId === c.id) }))
    .sort((a, b) => (a.course.examDate && daysUntil(a.course.examDate) >= 0 ? a.course.examDate : '9999')
      .localeCompare(b.course.examDate && daysUntil(b.course.examDate) >= 0 ? b.course.examDate : '9999'))
  if (!rows.length) return <EmptyState title="No topics yet" compact>Add topics to a course to follow its progress.</EmptyState>
  return (
    <div className="table-wrap">
      <table className="table stack course-progress">
        <thead>
          <tr>
            <th>Course</th>
            <th className="shrink">Exam</th>
            <th>Readiness</th>
            <th>Studied</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(({ course: c, p }) => {
            const needed = p?.neededHours || 0
            const done = Math.min(p?.doneHours || 0, needed)
            return (
              <tr key={c.id} className="clickable" onClick={() => openCourse(c.id)}>
                <td><span className="cell-title with-dot"><CourseDot courseId={c.id} />{c.courseName}</span></td>
                <td className="nowrap">{c.examDate && daysUntil(c.examDate) >= 0 ? <Countdown date={c.examDate} /> : <span className="faint">Not set</span>}</td>
                <td><ReadinessBar topics={c.topics} summary /></td>
                <td>
                  <span className="hours-progress">
                    <span className="score-track"><span className="score-fill good" style={{ width: `${needed ? (100 * done) / needed : 0}%`, display: 'block' }} /></span>
                    <span className="faint small num">{hoursText(p?.doneHours || 0)} of {hoursText(needed)}</span>
                  </span>
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

export default function Overview() {
  const { user, courses, priorities, plan, go, addCourse, openTopic } = useWorkspace()

  if (!courses) {
    return (
      <div className="page">
        <PageHeader eyebrow={user.academicProgram} title="Overview" />
        <div className="panel"><SkeletonRows rows={5} /></div>
      </div>
    )
  }

  if (courses.length === 0) {
    return (
      <div className="page">
        <PageHeader eyebrow={user.academicProgram} title={`Welcome, ${user.fullName.split(' ')[0]}`}
          description="Set up your semester in three steps. Everything on this page fills in from what you add." />
        <ol className="onboarding">
          <li>
            <span className="num">1</span>
            <div>
              <h2>Add your courses</h2>
              <p>With exam dates and deadlines if you know them. Suggestions follow your program.</p>
            </div>
            <button type="button" className="btn btn-primary" onClick={addCourse}><Plus size={16} /> Add course</button>
          </li>
          <li>
            <span className="num">2</span>
            <div>
              <h2>Add topics and rate your readiness</h2>
              <p>Low, Medium or High confidence, and how important each topic is.</p>
            </div>
          </li>
          <li>
            <span className="num">3</span>
            <div>
              <h2>Set your study hours and build a plan</h2>
              <p>StudyWise turns priorities into daily sessions before each exam.</p>
            </div>
            <button type="button" className="btn btn-secondary" onClick={() => go('/profile')}>Set study hours</button>
          </li>
        </ol>
      </div>
    )
  }

  const topics = courses.flatMap((c) => c.topics)
  const attention = topics.filter(needsAttention).length
  const today = plan?.today || todayIso()
  const todays = plan?.days.find((d) => d.date === today)?.sessions || []
  const week = plan?.week
  const upcoming = upcomingItems(courses).slice(0, 6)
  const top = (priorities || []).slice(0, 5)
  const nextExam = upcoming.find((u) => u.kind === 'Exam')
  const plannedToday = todays.filter((s) => s.status === 'planned')

  const summary = [
    todays.length
      ? `${todays.length} ${todays.length === 1 ? 'session' : 'sessions'} today, ${hoursText(todays.reduce((a, s) => a + s.hours, 0))} in all`
      : plan?.generatedAt ? 'No sessions planned today' : 'No study plan yet',
    nextExam ? `next exam ${nextExam.title} ${describeCountdown(daysUntil(nextExam.date)).toLowerCase()}` : null,
  ].filter(Boolean).join(', ')

  // This week, Monday to Sunday
  const weekDays = plan
    ? Array.from({ length: 7 }, (_, i) => {
      const iso = addDaysIso(plan.start, i)
      const day = plan.days.find((d) => d.date === iso)
      const sessions = day?.sessions || []
      return {
        label: parseIsoDate(iso).toLocaleDateString(undefined, { weekday: 'short' }),
        // Free time only counts from today on; past days show what was planned and done
        available: iso < today ? 0 : day?.availableHours || 0,
        planned: sessions.reduce((a, s) => a + s.hours, 0),
        done: sessions.filter((s) => s.status === 'done').reduce((a, s) => a + s.hours, 0),
        isToday: iso === today,
      }
    })
    : null

  return (
    <div className="page">
      <PageHeader
        eyebrow={user.academicProgram}
        title="Overview"
        description={summary.charAt(0).toUpperCase() + summary.slice(1) + '.'}
        actions={
          <>
            <button type="button" className="btn btn-secondary" onClick={() => go('/plan')}><CalendarDays size={16} /> Study plan</button>
            <button type="button" className="btn btn-primary" onClick={addCourse}><Plus size={16} /> Add course</button>
          </>
        }
      />

      <section className="stat-strip" aria-label="Summary">
        <div className="stat">
          <div className="stat-label">Courses</div>
          <div className="stat-value">{courses.length}</div>
          <div className="stat-note">{upcoming.filter((u) => u.kind === 'Exam').length} with an upcoming exam</div>
        </div>
        <div className="stat">
          <div className="stat-label">Topics</div>
          <div className="stat-value">{topics.length}</div>
          <div className="stat-note">{topics.filter((t) => t.readinessStatus === 'Not Yet Assessed').length} not yet assessed</div>
        </div>
        <div className="stat">
          <div className="stat-label">Need attention</div>
          <div className="stat-value" style={attention ? { color: 'var(--urgent)' } : undefined}>{attention}</div>
          <div className="stat-note">Practice or revision</div>
        </div>
        <div className="stat">
          <div className="stat-label">Sessions done this week</div>
          <div className="stat-value">
            {week ? week.sessionsDone : 0}<small>/{week ? week.sessions : 0}</small>
          </div>
          <div className="stat-note">{week ? `${hoursText(week.doneHours)} of ${hoursText(week.plannedHours)} studied` : 'No plan yet'}</div>
        </div>
      </section>

      <div className="grid-2-1">
        <section className="panel">
          <div className="panel-head">
            <h2>Today</h2>
            <span className="meta">{parseIsoDate(today).toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long' })}</span>
          </div>
          {!plan ? (
            <SkeletonRows rows={3} />
          ) : !plan.generatedAt ? (
            <EmptyState icon={CalendarDays} title="No study plan yet" compact
              action={<button type="button" className="btn btn-primary btn-sm" onClick={() => go('/plan')}>Build your plan</button>}>
              Build a plan from your priorities and study hours, then track each session here.
            </EmptyState>
          ) : todays.length === 0 ? (
            <EmptyState icon={CalendarDays} title="Nothing planned today" compact>
              Today has no study hours set, or everything fits on other days.
            </EmptyState>
          ) : (
            <>
              <ul className="session-list">
                {todays.map((s) => <SessionRow key={s.id} session={s} />)}
              </ul>
              {plannedToday.length === 0 && <p className="panel-foot-note">All of today's sessions are marked. Well done.</p>}
            </>
          )}
        </section>

        <section className="panel">
          <div className="panel-head">
            <h2>Coming up</h2>
            <span className="meta">Exams and deadlines</span>
          </div>
          {upcoming.length === 0 ? (
            <EmptyState title="No dates yet" compact>Add exam dates and deadlines to your courses to rank topics by urgency.</EmptyState>
          ) : (
            <ul className="date-list">
              {upcoming.map((u) => (
                <li key={u.key}>
                  <a href={`#/courses/${u.course.id}`} className="date-item">
                    <span className="date-block">
                      <span className="date-month">{parseIsoDate(u.date).toLocaleDateString(undefined, { month: 'short' })}</span>
                      <span className="date-day num">{parseIsoDate(u.date).getDate()}</span>
                    </span>
                    <span className="date-text">
                      <span className="cell-title">{u.kind === 'Exam' ? `${u.title} exam` : u.title}</span>
                      <span className="cell-sub"><CourseDot courseId={u.course.id} />{u.kind === 'Exam' ? 'Exam' : u.course.courseName}</span>
                    </span>
                    <Countdown date={u.date} />
                  </a>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>

      <section className="panel">
        <div className="panel-head">
          <h2>Top priorities</h2>
          <button type="button" className="link-btn" onClick={() => go('/priorities')}>All priorities <ArrowRight size={14} style={{ display: 'inline', verticalAlign: '-2px' }} /></button>
        </div>
        {!priorities ? (
          <SkeletonRows rows={4} />
        ) : top.length === 0 ? (
          <EmptyState icon={BookOpen} title="No topics to rank yet" compact>Add topics to a course to see them ranked here.</EmptyState>
        ) : (
          <div className="table-wrap">
            <table className="table stack">
              <thead>
                <tr>
                  <th className="shrink">#</th>
                  <th>Topic</th>
                  <th className="hide-sm">Why</th>
                  <th className="shrink">Priority</th>
                  <th className="shrink right">Score</th>
                </tr>
              </thead>
              <tbody>
                {top.map((t, i) => (
                  <tr key={t.id} className="clickable" onClick={() => openTopic(t.id)}>
                    <td className="num faint hide-sm">{i + 1}</td>
                    <td>
                      <span className="cell-title">{t.topicName}</span>
                      <span className="cell-sub"><CourseDot courseId={t.courseId} />{t.courseName}</span>
                    </td>
                    <td className="muted hide-sm">{t.priorityReasons.join(' · ')}</td>
                    <td><PriorityBadge level={t.priority} /></td>
                    <td className="right"><ScoreBar score={t.priorityScore} level={t.priority} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-head">
          <h2>Course progress</h2>
          <span className="meta">Hours studied of what each course needs</span>
        </div>
        <CourseProgress courses={courses} progress={plan?.courses} openCourse={(id) => go(`/courses/${id}`)} />
      </section>

      <div className="grid-2-1">
        <section className="panel">
          <div className="panel-head">
            <h2>This week</h2>
            <span className="meta">{week ? `${hoursText(week.doneHours)} of ${hoursText(week.plannedHours)} done` : ''}</span>
          </div>
          <div className="panel-body">
            {weekDays ? <WeekHoursChart days={weekDays} /> : <SkeletonRows rows={3} />}
          </div>
        </section>
        <section className="panel">
          <div className="panel-head">
            <h2>Readiness</h2>
            <span className="meta">{topics.length} topics</span>
          </div>
          <div className="panel-body readiness-summary">
            <ReadinessBar topics={topics} large />
            <ul className="legend-list">
              {READINESS_META.map((m) => {
                const n = topics.filter((t) => readinessMeta(t.readinessStatus).value === m.value).length
                return (
                  <li key={m.value}>
                    <span className={`dot tone-${m.tone}`} />
                    <span>{m.short}</span>
                    <span className="num">{n}</span>
                    <span className="num faint">{topics.length ? Math.round((100 * n) / topics.length) : 0}%</span>
                  </li>
                )
              })}
            </ul>
          </div>
        </section>
      </div>
    </div>
  )
}
