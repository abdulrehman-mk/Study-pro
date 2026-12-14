// Everything about one topic in a side panel: priority explanation, readiness,
// diagnostic check, learning resources and readiness history.
import { useEffect, useState } from 'react'
import { ClipboardCheck, Pencil } from 'lucide-react'
import { api } from '../api'
import { formatTimestamp } from '../lib/dates'
import { CourseDot, Drawer, PriorityBadge, ReadinessBadge, SkeletonRows } from '../components/ui'
import { useWorkspace } from './Workspace'
import { FactorBreakdown } from './Priorities'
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
        actions={<button type="button" className="icon-btn" onClick={() => setDialog('edit')} aria-label="Edit topic" title="Edit topic"><Pencil size={16} /></button>}
      >
        <dl className="topic-facts">
          <div><dt>Priority</dt><dd>{priority ? <><PriorityBadge level={priority.priority} /> <span className="num faint">{priority.priorityScore}</span></> : '–'}</dd></div>
          <div><dt>Readiness</dt><dd><ReadinessBadge status={topic.readinessStatus} /></dd></div>
          <div><dt>Confidence</dt><dd>{topic.confidence || <span className="faint">Not set</span>}</dd></div>
          <div><dt>Importance</dt><dd>{topic.importance || <span className="faint">Not set</span>}</dd></div>
        </dl>

        {priority && (
          <section className="drawer-section">
            <h3>Why this rank</h3>
            <FactorBreakdown topic={priority} />
          </section>
        )}

        <section className="drawer-section">
          <h3>Diagnostic check</h3>
          <div className="diag-row">
            {topic.latestQuizScore !== null && topic.latestQuizScore !== undefined ? (
              <span><span className="num strong">{topic.latestQuizScore}%</span> <span className="muted small">on the latest check</span></span>
            ) : (
              <span className="muted small">Not taken yet. A short check suggests a readiness state from your score.</span>
            )}
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => setDialog('diagnostic')}>
              <ClipboardCheck size={14} /> {topic.latestQuizScore !== null && topic.latestQuizScore !== undefined ? 'Open check' : 'Start check'}
            </button>
          </div>
        </section>

        <TopicVideos key={topicId} topicId={topicId} plan={plan} />

        <section className="drawer-section">
          <h3>Readiness history</h3>
          {!history ? (
            <SkeletonRows rows={2} />
          ) : history.length === 0 ? (
            <p className="faint small">No changes recorded yet.</p>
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
