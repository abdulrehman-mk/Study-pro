// Everything about one topic in a side panel: priority explanation, readiness,
// diagnostic check, YouTube resources and readiness history.
import { useEffect, useState } from 'react'
import { Bookmark, BookmarkCheck, ClipboardCheck, ExternalLink, Pencil } from 'lucide-react'
import { api, youtubeUrl } from '../api'
import { formatTimestamp } from '../lib/dates'
import { CourseDot, Drawer, Notice, PriorityBadge, ReadinessBadge, SkeletonRows, Spinner } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'
import { FactorBreakdown } from './Priorities'
import TopicDialog from './TopicDialog'
import DiagnosticDialog from './DiagnosticDialog'

const formatDuration = (s) => {
  if (!s && s !== 0) return null
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  const sec = s % 60
  return h ? `${h}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}` : `${m}:${String(sec).padStart(2, '0')}`
}

const formatViews = (n) => {
  if (n === null || n === undefined) return null
  return `${new Intl.NumberFormat(undefined, { notation: 'compact', maximumFractionDigits: 1 }).format(n)} views`
}

export function VideoItem({ video, saved, busy, onToggle, meta }) {
  const details = [video.channelTitle, formatDuration(video.durationSeconds), formatViews(video.viewCount)].filter(Boolean).join(' · ')
  return (
    <li className="video">
      <a href={youtubeUrl(video.videoId)} target="_blank" rel="noopener noreferrer" className="video-thumb">
        <img src={video.thumbnailUrl || `https://i.ytimg.com/vi/${video.videoId}/mqdefault.jpg`} alt="" loading="lazy" />
        {formatDuration(video.durationSeconds) && <span className="video-duration num">{formatDuration(video.durationSeconds)}</span>}
      </a>
      <div className="video-text">
        <a href={youtubeUrl(video.videoId)} target="_blank" rel="noopener noreferrer" className="video-title">
          {video.title} <ExternalLink size={12} aria-label="(opens YouTube)" style={{ display: 'inline', verticalAlign: '-1px' }} />
        </a>
        <span className="faint small">{details}</span>
        {meta}
      </div>
      {onToggle && (
        <button type="button" className={`icon-btn ${saved ? 'saved' : ''}`} onClick={onToggle} disabled={busy}
          aria-label={saved ? `Remove ${video.title} from saved` : `Save ${video.title}`} title={saved ? 'Saved. Click to remove' : 'Save to this topic'}>
          {busy ? <Spinner /> : saved ? <BookmarkCheck size={16} /> : <Bookmark size={16} />}
        </button>
      )}
    </li>
  )
}

export default function TopicDrawer({ topicId, onClose }) {
  const { courses, priorities } = useWorkspace()
  const toast = useToast()
  const [videos, setVideos] = useState(null)
  const [videoError, setVideoError] = useState('')
  const [history, setHistory] = useState(null)
  const [busyId, setBusyId] = useState(null)
  const [dialog, setDialog] = useState(null)

  const course = (courses || []).find((c) => c.topics.some((t) => t.id === topicId))
  const topic = course?.topics.find((t) => t.id === topicId)
  const priority = (priorities || []).find((p) => p.id === topicId)
  const readinessKey = `${topic?.readinessStatus}|${topic?.confidence}`

  useEffect(() => {
    const controller = new AbortController()
    api(`/api/topics/${topicId}/videos`, { signal: controller.signal })
      .then(setVideos)
      .catch((err) => err.name !== 'AbortError' && setVideoError(err.message))
    return () => controller.abort()
  }, [topicId])

  useEffect(() => {
    const controller = new AbortController()
    api(`/api/topics/${topicId}/history`, { signal: controller.signal })
      .then((d) => setHistory(d.history))
      .catch(() => {})
    return () => controller.abort()
  }, [topicId, readinessKey])

  if (!topic) return null

  const savedIds = new Set((videos?.saved || []).map((v) => v.videoId))
  const toggleVideo = async (video) => {
    setBusyId(video.videoId)
    setVideoError('')
    try {
      const saved = savedIds.has(video.videoId)
      const data = saved
        ? await api(`/api/topics/${topicId}/resources/${encodeURIComponent(video.videoId)}`, { method: 'DELETE' })
        : await api(`/api/topics/${topicId}/resources`, { method: 'POST', body: { videoId: video.videoId } })
      setVideos((v) => ({ ...v, saved: data.saved }))
      toast(saved ? 'Video removed' : 'Video saved to topic')
    } catch (err) {
      setVideoError(err.message)
    } finally {
      setBusyId(null)
    }
  }

  const suggested = (videos?.videos || []).filter((v) => !savedIds.has(v.videoId))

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

        <section className="drawer-section">
          <h3>Learning resources</h3>
          {videoError && <Notice type="error">{videoError}</Notice>}
          {!videos ? (
            !videoError && <SkeletonRows rows={3} />
          ) : (
            <>
              {videos.saved.length > 0 && (
                <>
                  <p className="subhead">Saved <span className="num faint">{videos.saved.length}</span></p>
                  <ul className="video-list">
                    {videos.saved.map((v) => (
                      <VideoItem key={v.videoId} video={v} saved busy={busyId === v.videoId} onToggle={() => toggleVideo(v)} />
                    ))}
                  </ul>
                </>
              )}
              {!videos.configured ? (
                <Notice type="info">
                  Video suggestions are off on this server because no YouTube API key is set. Saved videos still show here.
                </Notice>
              ) : videos.searchError ? (
                <Notice type="warning">{videos.searchError}</Notice>
              ) : (
                <>
                  <p className="subhead">Suggested on YouTube</p>
                  {suggested.length ? (
                    <ul className="video-list">
                      {suggested.map((v) => (
                        <VideoItem key={v.videoId} video={v} busy={busyId === v.videoId} onToggle={() => toggleVideo(v)} />
                      ))}
                    </ul>
                  ) : <p className="faint small">No more suggestions for this topic.</p>}
                </>
              )}
            </>
          )}
        </section>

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
