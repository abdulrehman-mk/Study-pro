// Everything about one topic in a side panel, in the order a student uses
// it: what to do and why, how ready they are (with the diagnostic check),
// videos, then how readiness changed.
import { useEffect, useState } from 'react'
import { ClipboardCheck, Pencil } from 'lucide-react'
import { api } from '../api'
import { formatTimestamp } from '../lib/dates'
import { CourseDot, Drawer, PriorityBadge, ReadinessBadge, SkeletonRows } from '../components/ui'
import { useWorkspace } from './Workspace'
import TopicDialog from './TopicDialog'
import DiagnosticDialog from './DiagnosticDialog'
import TopicVideos from './TopicVideos'

export default function TopicDrawer({ topicId, onClose }) {
  const { courses, priorities, plan } = useWorkspace()
  const [history, setHistory] = useState(null)
  const [dialog, setDialog] = useState(null)

  const course = (courses || []).find((c) => c.topics.some((t) => t.id === topicId))
  const topic = course?.topics.find((t) => t.id === topicId)
  const priority = (priorities || []).find((p) => p.id === topicId)
  const readinessKey = `${topic?.readinessStatus}|${topic?.confidence}`

  useEffect(() => {
    const controller = new AbortController()
    api(`/api/topics/${topicId}/history`, { signal: controller.signal })
      .then((d) => setHistory(d.history))
      .catch(() => {})
    return () => controller.abort()
  }, [topicId, readinessKey])

  if (!topic) return null

  return (
    <>
      <Drawer
        title={topic.topicName}
        subtitle={<><CourseDot courseId={course.id} />{course.courseName}</>}
        onClose={onClose}
        wide
        actions={<button type="button" className="icon-btn" onClick={() => setDialog('edit')} aria-label="Edit topic" title="Edit topic"><Pencil size={16} /></button>}
      >
        {/* 1. What to do with this topic, and why */}
        <section className="topic-card">
          <h3>Priority</h3>
          {priority ? (
            <>
              <p className="topic-card-lead"><PriorityBadge level={priority.priority} /></p>
              <ul className="why-list">
                {priority.priorityReasons.map((r) => <li key={r}>{r}</li>)}
              </ul>
            </>
          ) : <p className="faint small">Worked out once the topic is saved.</p>}
        </section>

        {/* 2. How ready the student is, and the check that tests it */}
        <section className="topic-card">
          <div className="topic-card-head">
            <h3>Readiness</h3>
            <button type="button" className="link-btn" onClick={() => setDialog('edit')}>Update</button>
          </div>
          <dl className="topic-facts">
            <div><dt>State</dt><dd><ReadinessBadge status={topic.readinessStatus} /></dd></div>
            <div><dt>Confidence</dt><dd>{topic.confidence || <span className="faint">Not set</span>}</dd></div>
            <div><dt>Importance</dt><dd>{topic.importance || <span className="faint">Not set</span>}</dd></div>
          </dl>
          <div className="diag-row">
            <span>
              <span className="strong small">Diagnostic check</span>
              <span className="muted small diag-note">
                {(topic.latestQuizScore !== null && topic.latestQuizScore !== undefined) ? `Last check ${topic.latestQuizScore}% right` : 'A few quick questions to see where you stand'}
              </span>
            </span>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => setDialog('diagnostic')}>
              <ClipboardCheck size={14} /> {(topic.latestQuizScore !== null && topic.latestQuizScore !== undefined) ? 'Open check' : 'Start check'}
            </button>
          </div>
        </section>

        {/* 3. Videos for this topic */}
        <TopicVideos key={topicId} topicId={topicId} plan={plan} />

        {/* 4. How readiness changed over time */}
        <section className="topic-card">
          <h3>History</h3>
          {!history ? (
            <SkeletonRows rows={2} />
          ) : history.length === 0 ? (
            <p className="faint small">No changes yet</p>
          ) : (
            <ol className="timeline">
              {[...history].reverse().map((h, i) => (
                <li key={i}>
                  <span className="timeline-dot" aria-hidden="true" />
                  <span className="timeline-when faint small">{formatTimestamp(h.recordedAt)}</span>
                  <span className="timeline-what"><ReadinessBadge status={h.readinessStatus} /> <span className="muted small">{h.confidence ? `${h.confidence} confidence` : 'Confidence not set'}</span></span>
                </li>
              ))}
            </ol>
          )}
        </section>
      </Drawer>
      {dialog === 'edit' && <TopicDialog course={course} topic={topic} onClose={() => setDialog(null)} />}
      {dialog === 'diagnostic' && <DiagnosticDialog topic={{ ...topic, courseName: course.courseName }} onClose={() => setDialog(null)} />}
    </>
  )
}
