// Every saved video across topics, grouped by course, with search.
import { useEffect, useState } from 'react'
import { CirclePlay, Search } from 'lucide-react'
import { api } from '../api'
import { CourseDot, EmptyState, Notice, SkeletonRows } from '../components/ui'
import { useWorkspace } from './Workspace'
import PageHeader from './PageHeader'
import { VideoItem } from './TopicVideos'

export default function Resources() {
  const { courses, openTopic, go } = useWorkspace()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const [course, setCourse] = useState('all')
  const topicCount = (courses || []).reduce((a, c) => a + c.topics.length, 0)

  useEffect(() => {
    api('/api/resources').then(setData).catch((err) => setError(err.message))
  }, [topicCount])

  const q = query.trim().toLowerCase()
  const list = (data?.resources || []).filter(
    (r) =>
      (course === 'all' || r.courseId === Number(course)) &&
      (!q || [r.title, r.channelTitle, r.topicName, r.courseName].some((s) => (s || '').toLowerCase().includes(q))),
  )
  const groups = []
  for (const r of list) {
    let g = groups.find((x) => x.courseId === r.courseId)
    if (!g) groups.push((g = { courseId: r.courseId, courseName: r.courseName, items: [] }))
    g.items.push(r)
  }

  return (
    <div className="page">
      <PageHeader
        title="Resources"
        description={data ? `${data.resources.length} saved ${data.resources.length === 1 ? 'video' : 'videos'} across your topics. Find new ones from any topic.` : null}
      />
      {error && <Notice type="error">{error}</Notice>}
      {data && !data.configured && (
        <Notice type="info">Video suggestions need a YouTube API key on the server. Each topic still links to a YouTube search for it.</Notice>
      )}

      {data && data.resources.length > 0 && (
        <div className="toolbar">
          <div className="input-with-icon toolbar-search">
            <Search size={16} aria-hidden="true" />
            <input className="input" type="search" placeholder="Search videos, channels or topics" value={query} onChange={(e) => setQuery(e.target.value)} aria-label="Search saved videos" />
          </div>
          <select className="input toolbar-select" value={course} onChange={(e) => setCourse(e.target.value)} aria-label="Filter by course">
            <option value="all">All courses</option>
            {(courses || []).map((c) => <option key={c.id} value={c.id}>{c.courseName}</option>)}
          </select>
        </div>
      )}

      {!data ? (
        !error && <div className="panel"><SkeletonRows rows={5} /></div>
      ) : data.resources.length === 0 ? (
        <section className="panel">
          <EmptyState icon={CirclePlay} title="No saved videos yet"
            action={<button type="button" className="btn btn-primary" onClick={() => go('/priorities')}>Pick a topic to start</button>}>
            Open any topic to see YouTube suggestions for it, and save the ones worth keeping. They collect here.
          </EmptyState>
        </section>
      ) : groups.length === 0 ? (
        <section className="panel"><EmptyState title="No videos match" compact /></section>
      ) : (
        groups.map((g) => (
          <section key={g.courseId} className="panel">
            <div className="panel-head">
              <h2 className="with-dot"><CourseDot courseId={g.courseId} />{g.courseName}</h2>
              <span className="meta num">{g.items.length}</span>
            </div>
            <ul className="video-list padded">
              {g.items.map((r) => (
                <VideoItem key={`${r.topicId}-${r.videoId}`} video={r}
                  meta={<button type="button" className="link-btn" onClick={() => openTopic(r.topicId)}>{r.topicName}</button>} />
              ))}
            </ul>
          </section>
        ))
      )}
    </div>
  )
}
