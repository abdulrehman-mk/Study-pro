// One planned study session with Mark done and Skip.
import { useState } from 'react'
import { Check, RotateCcw, SkipForward } from 'lucide-react'
import { CourseDot, PriorityBadge, Spinner } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'
import { hoursText } from '../lib/format'

export default function SessionRow({ session, showActions = true }) {
  const { updateSession, openTopic } = useWorkspace()
  const toast = useToast()
  const [busy, setBusy] = useState(false)

  const set = async (status) => {
    setBusy(true)
    try {
      await updateSession(session.id, status)
      if (status === 'done') toast(`Marked ${session.topicName} done`)
    } catch (err) {
      toast(err.message, 'error')
    } finally {
      setBusy(false)
    }
  }

  return (
    <li className={`session status-${session.status}`}>
      <span className="session-check" aria-hidden="true">
        {session.status === 'done' ? <Check size={12} /> : session.status === 'skipped' ? <SkipForward size={11} /> : null}
      </span>
      <button type="button" className="session-main" onClick={() => openTopic(session.topicId)}>
        <span className="cell-title">{session.topicName}</span>
        <span className="cell-sub"><CourseDot courseId={session.courseId} />{session.courseName}</span>
      </button>
      <span className="session-meta">
        {session.status === 'planned' && <PriorityBadge level={session.priority} />}
        {session.status === 'done' && <span className="badge badge-good">Done</span>}
        {session.status === 'skipped' && <span className="badge badge-neutral">Skipped</span>}
        <span className="num session-hours">{hoursText(session.hours)}</span>
      </span>
      {showActions && (
        <span className="session-actions">
          {busy ? (
            <Spinner />
          ) : session.status === 'planned' ? (
            <>
              <button type="button" className="btn btn-secondary btn-sm" onClick={() => set('done')}>
                <Check size={14} /> Done
              </button>
              <button type="button" className="icon-btn" onClick={() => set('skipped')} aria-label={`Skip ${session.topicName}`} title="Skip">
                <SkipForward size={14} />
              </button>
            </>
          ) : (
            <button type="button" className="icon-btn" onClick={() => set('planned')} aria-label={`Undo for ${session.topicName}`} title="Undo">
              <RotateCcw size={14} />
            </button>
          )}
        </span>
      )}
    </li>
  )
}
