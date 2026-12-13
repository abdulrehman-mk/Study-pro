// One course: its details, topics (ordered, with inline confidence) and deadlines.
import { useState } from 'react'
import {
  ArrowDown,
  ArrowLeft,
  ArrowUp,
  CalendarDays,
  ClipboardCheck,
  ListOrdered,
  MoreHorizontal,
  Pencil,
  CirclePlay,
  Plus,
  Trash2,
} from 'lucide-react'
import { api } from '../api'
import { daysUntil, formatIsoDate } from '../lib/dates'
import { CourseDot, EmptyState, Menu, PriorityBadge, ReadinessBadge, ReadinessBar, ScoreBar, Segmented, SkeletonRows } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'
import PageHeader from './PageHeader'
import CourseDialog from './CourseDialog'
import TopicDialog from './TopicDialog'
import DeadlineDialog from './DeadlineDialog'
import ConfirmDialog from './ConfirmDialog'
import DiagnosticDialog from './DiagnosticDialog'
import { Countdown } from './Overview'

const CONFIDENCE = ['Low', 'Medium', 'High']

export default function CourseDetail({ courseId }) {
  const { courses, priorities, refresh, go, openTopic } = useWorkspace()
  const toast = useToast()
  const [tab, setTab] = useState('topics')
  const [dialog, setDialog] = useState(null)
  const [savingId, setSavingId] = useState(null)

  if (!courses) {
    return <div className="page"><div className="panel"><SkeletonRows rows={6} /></div></div>
  }
  const course = courses.find((c) => c.id === courseId)
  if (!course) {
    return (
      <div className="page">
        <EmptyState title="Course not found" action={<button type="button" className="btn btn-secondary" onClick={() => go('/courses')}>Back to courses</button>}>
          It may have been deleted.
        </EmptyState>
      </div>
    )
  }

  const priorityOf = new Map((priorities || []).map((p) => [p.id, p]))
  const close = () => setDialog(null)

  const setConfidence = async (topic, confidence) => {
    setSavingId(topic.id)
    try {
      await api(`/api/topics/${topic.id}`, {
        method: 'PUT',
        body: { topicName: topic.topicName, importance: topic.importance, confidence: topic.confidence === confidence ? null : confidence, readinessStatus: topic.readinessStatus },
      })
      await refresh()
    } catch (err) {
      toast(err.message, 'error')
    } finally {
      setSavingId(null)
    }
  }

  const move = async (index, delta) => {
    const ids = course.topics.map((t) => t.id)
    const [moved] = ids.splice(index, 1)
    ids.splice(index + delta, 0, moved)
    try {
      await api(`/api/courses/${course.id}/topics/order`, { method: 'PUT', body: { topicIds: ids } })
      await refresh({ planChanged: false })
    } catch (err) {
      toast(err.message, 'error')
    }
  }

  const upcomingDeadlines = course.deadlines.filter((d) => daysUntil(d.dueDate) >= 0)
  const pastDeadlines = course.deadlines.filter((d) => daysUntil(d.dueDate) < 0)

  return (
    <div className="page">
      <PageHeader
        back={<a href="#/courses" className="back-link"><ArrowLeft size={14} /> Courses</a>}
        eyebrow={<span className="eyebrow-course"><CourseDot courseId={course.id} /><span>{course.creditHours ? `${course.creditHours} credit hours` : 'Course'}</span></span>}
        title={course.courseName}
        actions={
          <>
            <Menu label="Course actions" className="btn btn-secondary btn-icon-only" icon={<MoreHorizontal size={16} />} items={[
              { label: 'Edit course', icon: <Pencil size={14} />, onSelect: () => setDialog({ type: 'course' }) },
              { label: 'Delete course', icon: <Trash2 size={14} />, danger: true, onSelect: () => setDialog({ type: 'delete-course' }) },
            ]} />
            <button type="button" className="btn btn-secondary" onClick={() => setDialog({ type: 'deadline' })}><CalendarDays size={16} /> Add deadline</button>
            <button type="button" className="btn btn-primary" onClick={() => setDialog({ type: 'topic' })}><Plus size={16} /> Add topic</button>
          </>
        }
      />

      <section className="panel course-info">
        <dl className="dl">
          <dt>Exam date</dt>
          <dd>{course.examDate ? <>{formatIsoDate(course.examDate)} <span className="sep">·</span> <Countdown date={course.examDate} /></> : <span className="faint">Not set. Topics are ranked without exam urgency.</span>}</dd>
          <dt>Next deadline</dt>
          <dd>{upcomingDeadlines[0] ? <>{upcomingDeadlines[0].title}, {formatIsoDate(upcomingDeadlines[0].dueDate)} <span className="sep">·</span> <Countdown date={upcomingDeadlines[0].dueDate} /></> : <span className="faint">None</span>}</dd>
          <dt>Credit hours</dt>
          <dd className="num">{course.creditHours || <span className="faint" style={{ fontFamily: 'var(--font-sans)' }}>Not set</span>}</dd>
          <dt>Readiness</dt>
          <dd className="readiness-cell"><ReadinessBar topics={course.topics} summary /></dd>
          {course.description && <><dt>Description</dt><dd className="pre">{course.description}</dd></>}
        </dl>
      </section>

      <div className="tabs" role="tablist">
        <button type="button" role="tab" aria-selected={tab === 'topics'} onClick={() => setTab('topics')}>
          Topics<span className="count">{course.topics.length}</span>
        </button>
        <button type="button" role="tab" aria-selected={tab === 'deadlines'} onClick={() => setTab('deadlines')}>
          Deadlines<span className="count">{upcomingDeadlines.length}</span>
        </button>
      </div>

      {tab === 'topics' ? (
        <section className="panel" role="tabpanel">
          {course.topics.length === 0 ? (
            <EmptyState icon={ListOrdered} title="No topics yet"
              action={<button type="button" className="btn btn-primary" onClick={() => setDialog({ type: 'topic' })}><Plus size={16} /> Add topic</button>}>
              Add the topics this course covers. Suggestions appear for common courses.
            </EmptyState>
          ) : (
            <div className="table-wrap">
              <table className="table stack topics-table">
                <thead>
                  <tr>
                    <th className="shrink hide-sm"><span className="sr-only">Order</span></th>
                    <th>Topic</th>
                    <th className="hide-md">Confidence</th>
                    <th className="hide-sm">Readiness</th>
                    <th className="shrink">Priority</th>
                    <th className="shrink"><span className="sr-only">Actions</span></th>
                  </tr>
                </thead>
                <tbody>
                  {course.topics.map((t, i) => {
                    const p = priorityOf.get(t.id)
                    return (
                      <tr key={t.id}>
                        <td className="hide-sm">
                          <span className="order-btns">
                            <button type="button" className="icon-btn xs" onClick={() => move(i, -1)} disabled={i === 0} aria-label={`Move ${t.topicName} up`}><ArrowUp size={12} /></button>
                            <button type="button" className="icon-btn xs" onClick={() => move(i, 1)} disabled={i === course.topics.length - 1} aria-label={`Move ${t.topicName} down`}><ArrowDown size={12} /></button>
                          </span>
                        </td>
                        <td>
                          <button type="button" className="row-title-btn" onClick={() => openTopic(t.id)}>{t.topicName}</button>
                          <span className="cell-sub">
                            {t.importance ? `${t.importance} importance` : 'Importance not set'}
                            {t.latestQuizScore !== null && t.latestQuizScore !== undefined && <span>· check <span className="num">{t.latestQuizScore}%</span></span>}
                          </span>
                        </td>
                        <td className="hide-md">
                          <Segmented size="sm" label={`Confidence for ${t.topicName}`} value={t.confidence} options={CONFIDENCE}
                            onChange={(v) => setConfidence(t, v)} disabled={savingId === t.id} />
                        </td>
                        <td className="hide-sm"><ReadinessBadge status={t.readinessStatus} /></td>
                        <td>{p && <span className="cell-inline"><PriorityBadge level={p.priority} /><span className="hide-sm"><ScoreBar score={p.priorityScore} level={p.priority} /></span></span>}</td>
                        <td>
                          <Menu label={`Actions for ${t.topicName}`} icon={<MoreHorizontal size={16} />} items={[
                            { label: 'Edit topic', icon: <Pencil size={14} />, onSelect: () => setDialog({ type: 'topic', topic: t }) },
                            { label: 'Diagnostic check', icon: <ClipboardCheck size={14} />, onSelect: () => setDialog({ type: 'diagnostic', topic: t }) },
                            { label: 'Videos and details', icon: <CirclePlay size={14} />, onSelect: () => openTopic(t.id) },
                            'divider',
                            { label: 'Delete topic', icon: <Trash2 size={14} />, danger: true, onSelect: () => setDialog({ type: 'delete-topic', topic: t }) },
                          ]} />
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>
      ) : (
        <section className="panel" role="tabpanel">
          {course.deadlines.length === 0 ? (
            <EmptyState icon={CalendarDays} title="No deadlines"
              action={<button type="button" className="btn btn-primary" onClick={() => setDialog({ type: 'deadline' })}><Plus size={16} /> Add deadline</button>}>
              Add assignments, quizzes or project dates. A near deadline raises this course's topics in your priorities.
            </EmptyState>
          ) : (
            <table className="table stack">
              <thead>
                <tr><th>Deadline</th><th>Due</th><th className="shrink"><span className="sr-only">Actions</span></th></tr>
              </thead>
              <tbody>
                {[...upcomingDeadlines, ...pastDeadlines].map((d) => (
                  <tr key={d.id} className={daysUntil(d.dueDate) < 0 ? 'past-row' : ''}>
                    <td className="cell-title">{d.title}</td>
                    <td><span className="cell-stack"><span>{formatIsoDate(d.dueDate)}</span><Countdown date={d.dueDate} /></span></td>
                    <td>
                      <Menu label={`Actions for ${d.title}`} icon={<MoreHorizontal size={16} />} items={[
                        { label: 'Edit deadline', icon: <Pencil size={14} />, onSelect: () => setDialog({ type: 'deadline', deadline: d }) },
                        { label: 'Delete deadline', icon: <Trash2 size={14} />, danger: true, onSelect: () => setDialog({ type: 'delete-deadline', deadline: d }) },
                      ]} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      )}

      {dialog?.type === 'course' && <CourseDialog course={course} onClose={close} />}
      {dialog?.type === 'topic' && <TopicDialog course={course} topic={dialog.topic} onClose={close} />}
      {dialog?.type === 'deadline' && <DeadlineDialog course={course} deadline={dialog.deadline} onClose={close} />}
      {dialog?.type === 'diagnostic' && <DiagnosticDialog topic={{ ...dialog.topic, courseName: course.courseName }} onClose={close} />}
      {dialog?.type === 'delete-course' && (
        <ConfirmDialog title={`Delete ${course.courseName}?`} confirmLabel="Delete course" onClose={close}
          onConfirm={async () => {
            await api(`/api/courses/${course.id}`, { method: 'DELETE' })
            go('/courses')
            await refresh()
            toast(`Deleted ${course.courseName}`)
          }}>
          Its {course.topics.length} topics, deadlines, saved videos and planned sessions are deleted too. This cannot be undone.
        </ConfirmDialog>
      )}
      {dialog?.type === 'delete-topic' && (
        <ConfirmDialog title={`Delete ${dialog.topic.topicName}?`} confirmLabel="Delete topic" onClose={close}
          onConfirm={async () => {
            await api(`/api/topics/${dialog.topic.id}`, { method: 'DELETE' })
            await refresh()
            toast(`Deleted ${dialog.topic.topicName}`)
          }}>
          Its readiness history, diagnostic check, saved videos and planned sessions are deleted too.
        </ConfirmDialog>
      )}
      {dialog?.type === 'delete-deadline' && (
        <ConfirmDialog title={`Delete ${dialog.deadline.title}?`} confirmLabel="Delete deadline" onClose={close}
          onConfirm={async () => {
            await api(`/api/deadlines/${dialog.deadline.id}`, { method: 'DELETE' })
            await refresh()
            toast('Deadline deleted')
          }}>
          Topics in {course.courseName} will no longer be raised for this deadline.
        </ConfirmDialog>
      )}
    </div>
  )
}
