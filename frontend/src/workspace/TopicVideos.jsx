// A topic's learning resources: a few YouTube videos checked against the
// topic, the ones the student saved, and search links that work without an
// API key. Videos that fit the topic's next planned session say so.
import { useEffect, useState } from 'react'
import { Bookmark, BookmarkCheck, ExternalLink } from 'lucide-react'
import { api, youtubeUrl } from '../api'
import { Notice, SkeletonRows, Spinner } from '../components/ui'
import { useToast } from '../components/toast'
import { hoursText } from '../lib/format'
import { todayIso } from '../lib/dates'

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
  const details = [video.channelTitle, formatViews(video.viewCount)].filter(Boolean).join(' · ')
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

// The topic's next planned session from today on, if any
function nextSession(plan, topicId) {
  const today = plan?.today || todayIso()
  for (const day of plan?.days || []) {
    if (day.date < today) continue
    const s = day.sessions.find((x) => x.topicId === topicId && x.status === 'planned')
    if (s) return { ...s, date: day.date, isToday: day.date === today }
  }
  return null
}

export function SearchLinks({ links, lead }) {
  if (!links?.length) return null
  return (
    <p className="search-links small">
      <span className="muted">{lead}</span>{' '}
      {links.map((l, i) => (
        <span key={l.label}>
          {i > 0 && <span className="faint"> · </span>}
          <a href={l.url} target="_blank" rel="noopener noreferrer">{l.label}</a>
        </span>
      ))}
    </p>
  )
}

export default function TopicVideos({ topicId, plan }) {
  const toast = useToast()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [busyId, setBusyId] = useState(null)

  useEffect(() => {
    const controller = new AbortController()
    api(`/api/topics/${topicId}/videos`, { signal: controller.signal })
      .then(setData)
      .catch((err) => err.name !== 'AbortError' && setError(err.message))
    return () => controller.abort()
  }, [topicId])

  const savedIds = new Set((data?.saved || []).map((v) => v.videoId))
  const toggle = async (video) => {
    setBusyId(video.videoId)
    setError('')
    try {
      const saved = savedIds.has(video.videoId)
      const res = saved
        ? await api(`/api/topics/${topicId}/resources/${encodeURIComponent(video.videoId)}`, { method: 'DELETE' })
        : await api(`/api/topics/${topicId}/resources`, { method: 'POST', body: { videoId: video.videoId } })
      setData((d) => ({ ...d, saved: res.saved }))
      toast(saved ? 'Video removed' : 'Video saved to topic')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusyId(null)
    }
  }

  // Which videos fit the topic's next planned session (FR-53)
  const session = nextSession(plan, topicId)
  const suggested = (data?.videos || []).filter((v) => !savedIds.has(v.videoId))
  const fitsSession = (v) => session && v.durationSeconds != null && v.durationSeconds <= session.hours * 3600
  // Only worth saying when some videos are longer than the session
  const fits = (v) => fitsSession(v) && !suggested.every(fitsSession)

  return (
    <section className="drawer-section">
      <h3>Learning resources</h3>
      {error && <Notice type="error">{error}</Notice>}
      {!data ? (
        !error && <SkeletonRows rows={3} />
      ) : (
        <>
          {data.saved.length > 0 && (
            <>
              <p className="subhead">Saved <span className="num faint">{data.saved.length}</span></p>
              <ul className="video-list">
                {data.saved.map((v) => (
                  <VideoItem key={v.videoId} video={v} saved busy={busyId === v.videoId} onToggle={() => toggle(v)} />
                ))}
              </ul>
            </>
          )}

          {!data.configured ? (
            <>
              <p className="subhead">Find videos for this topic</p>
              <ul className="link-cards">
                {data.links.map((l) => (
                  <li key={l.label}>
                    <a href={l.url} target="_blank" rel="noopener noreferrer">
                      <span className="cell-title">{l.label}</span>
                      <span className="cell-sub">{data.query}</span>
                      <ExternalLink size={14} aria-hidden="true" />
                    </a>
                  </li>
                ))}
              </ul>
            </>
          ) : data.searchError ? (
            <>
              <Notice type="warning">{data.searchError}</Notice>
              <SearchLinks links={data.links} lead="Search it yourself on" />
            </>
          ) : (
            <>
              <p className="subhead">Suggested on YouTube</p>
              {suggested.length ? (
                <ul className="video-list">
                  {suggested.map((v) => (
                    <VideoItem key={v.videoId} video={v} busy={busyId === v.videoId} onToggle={() => toggle(v)}
                      meta={fits(v) ? <span className="fit-tag small">Fits your {hoursText(session.hours)} session</span> : null} />
                  ))}
                </ul>
              ) : (
                <p className="faint small">No videos clearly match this topic. Try the links below.</p>
              )}
              <SearchLinks links={data.links} lead="More on" />
            </>
          )}
        </>
      )}
    </section>
  )
}
