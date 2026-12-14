// Every topic in three groups (study first, study soon, can wait), in the
// order the rules rank them, each with its reasons in plain words. The
// scoring itself stays in the backend (priority.py) and docs/how-it-works.md.
import { useState } from 'react'
import { ChevronRight, ListOrdered } from 'lucide-react'
import { CourseDot, EmptyState, ReadinessBadge, SkeletonRows } from '../components/ui'
import { PRIORITY_LABEL } from '../lib/format'
import { useWorkspace } from './Workspace'
import PageHeader from './PageHeader'

const GROUPS = [
  { level: 'High', note: 'Closest exams and weakest topics' },
  { level: 'Medium', note: 'Worth a session this week' },
  { level: 'Low', note: 'Going well or far away' },
]

export function TopicRow({ topic, onOpen }) {
  return (
    <li>
      <button type="button" className="topic-row" onClick={() => onOpen(topic.id)}>
        <span className="topic-row-main">
          <span className="cell-title">{topic.topicName}</span>
          <span className="cell-sub"><CourseDot courseId={topic.courseId} />{topic.courseName}</span>
        </span>
        <span className="topic-row-why muted small">{topic.priorityReasons.join(' · ')}</span>
        <span className="topic-row-end">
          <ReadinessBadge status={topic.readinessStatus} />
          <ChevronRight size={16} className="row-chevron" aria-hidden="true" />
        </span>
      </button>
    </li>
  )
}

export default function Priorities() {
  const { priorities, courses, openTopic } = useWorkspace()
  const [course, setCourse] = useState('all')

  const list = (priorities || []).filter((t) => course === 'all' || t.courseId === Number(course))
  const first = (priorities || []).filter((t) => t.priority === 'High').length

  return (
    <div className="page">
      <PageHeader
        title="What to study"
        description={priorities?.length ? (first ? `${first} ${first === 1 ? 'topic' : 'topics'} to study first` : 'Nothing urgent right now') : null}
        actions={courses?.length > 1 && (
          <select className="input toolbar-select" value={course} onChange={(e) => setCourse(e.target.value)} aria-label="Filter by course">
            <option value="all">All courses</option>
            {courses.map((c) => <option key={c.id} value={c.id}>{c.courseName}</option>)}
          </select>
        )}
      />

      {!priorities ? (
        <section className="panel"><SkeletonRows rows={6} /></section>
      ) : priorities.length === 0 ? (
        <section className="panel">
          <EmptyState icon={ListOrdered} title="No topics yet">
            Add topics to your courses and StudyWise will tell you what to study first and why.
          </EmptyState>
        </section>
      ) : (
        GROUPS.map((g) => {
          const items = list.filter((t) => t.priority === g.level)
          if (!items.length) return null
          return (
            <section key={g.level} className="panel">
              <div className="panel-head">
                <h2 className="with-dot"><span className={`level-dot level-${g.level.toLowerCase()}`} aria-hidden="true" />{PRIORITY_LABEL[g.level]}</h2>
                <span className="meta">{g.note}</span>
              </div>
              <ul className="topic-rows">
                {items.map((t) => <TopicRow key={t.id} topic={t} onOpen={openTopic} />)}
              </ul>
            </section>
          )
        })
      )}
    </div>
  )
}
