// Every topic ranked by the rule-based score, with the reasons and a per-factor
// breakdown ("Why this rank") so each recommendation can be checked by hand.
import { Fragment, useState } from 'react'
import { ChevronDown, ChevronRight, ListOrdered } from 'lucide-react'
import { CourseDot, EmptyState, PriorityBadge, ReadinessBadge, ScoreBar, SkeletonRows } from '../components/ui'
import { useWorkspace } from './Workspace'
import PageHeader from './PageHeader'

const FACTOR_LABEL = {
  urgency: 'Exam or deadline urgency',
  importance: 'Topic importance',
  quiz: 'Diagnostic check score',
  readiness: 'Readiness state',
  confidence: 'Your confidence',
}

const MISSING = {
  urgency: 'No upcoming exam date or deadline, so urgency is left out.',
  importance: 'Importance not set, so it is left out.',
  quiz: 'No diagnostic check taken yet.',
  readiness: 'Not yet assessed, so readiness is left out (never counted as weak).',
  confidence: 'Confidence not set, so it is left out.',
}

const FILTERS = [
  { value: 'all', label: 'All' },
  { value: 'High', label: 'High' },
  { value: 'Medium', label: 'Medium' },
  { value: 'Low', label: 'Low' },
  { value: 'attention', label: 'Needs attention' },
]

const needsAttention = (t) =>
  t.confidence === 'Low' || t.readinessStatus === 'Needs Practice' || t.readinessStatus === 'Needs Revision'

export function FactorBreakdown({ topic }) {
  const factors = topic.priorityFactors || []
  return (
    <div className="factors">
      <table className="factor-table">
        <thead>
          <tr>
            <th>Factor</th>
            <th className="hide-sm">Reason</th>
            <th className="right">Weight</th>
            <th className="right">Points</th>
          </tr>
        </thead>
        <tbody>
          {factors.map((f) => (
            <tr key={f.factor} className={f.known ? '' : 'unknown'}>
              <td>{FACTOR_LABEL[f.factor]}</td>
              <td className="hide-sm">{f.known ? f.reason : <span className="faint">{MISSING[f.factor]}</span>}</td>
              <td className="right num">{f.known ? `${Math.round(f.weight * 100)}%` : '–'}</td>
              <td className="right num">
                {f.known ? (
                  <span className="factor-points">
                    <span className="factor-bar"><span style={{ width: `${f.points}%` }} /></span>
                    +{f.points.toFixed(1)}
                  </span>
                ) : '–'}
              </td>
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <td colSpan={2} className="hide-sm">Score (rounded). High is 65 or more, Medium 40 to 64, Low below 40.</td>
            <td className="show-sm">Score</td>
            <td />
            <td className="right num strong">{topic.priorityScore}</td>
          </tr>
        </tfoot>
      </table>
      <p className="faint small">
        Unknown factors are left out and the remaining weights are scaled up to 100%, so a topic without an exam date
        or assessment still gets a fair rank.
      </p>
    </div>
  )
}

export default function Priorities() {
  const { priorities, courses, openTopic } = useWorkspace()
  const [course, setCourse] = useState('all')
  const [filter, setFilter] = useState('all')
  const [open, setOpen] = useState(() => new Set())

  const toggle = (id) =>
    setOpen((s) => {
      const next = new Set(s)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })

  const list = (priorities || [])
    .map((t, i) => ({ ...t, rank: i + 1 }))
    .filter((t) => course === 'all' || t.courseId === Number(course))
    .filter((t) => (filter === 'all' ? true : filter === 'attention' ? needsAttention(t) : t.priority === filter))

  const counts = { High: 0, Medium: 0, Low: 0 }
  for (const t of priorities || []) counts[t.priority] += 1

  return (
    <div className="page">
      <PageHeader
        title="Priorities"
        description={priorities ? `${counts.High} high, ${counts.Medium} medium and ${counts.Low} low priority topics, ranked by score.` : null}
      />

      <div className="toolbar">
        <div className="chips" role="group" aria-label="Filter by priority">
          {FILTERS.map((f) => (
            <button key={f.value} type="button" className="chip" aria-pressed={filter === f.value} onClick={() => setFilter(f.value)}>
              {f.label}
            </button>
          ))}
        </div>
        <select className="input toolbar-select" value={course} onChange={(e) => setCourse(e.target.value)} aria-label="Filter by course">
          <option value="all">All courses</option>
          {(courses || []).map((c) => <option key={c.id} value={c.id}>{c.courseName}</option>)}
        </select>
      </div>

      <section className="panel">
        {!priorities ? (
          <SkeletonRows rows={6} />
        ) : priorities.length === 0 ? (
          <EmptyState icon={ListOrdered} title="No topics yet">
            Add topics to your courses and StudyWise will rank them here with the reasons.
          </EmptyState>
        ) : list.length === 0 ? (
          <EmptyState title="No topics match these filters" compact />
        ) : (
          <div className="table-wrap">
            <table className="table priorities-table">
              <thead>
                <tr>
                  <th className="shrink">#</th>
                  <th>Topic</th>
                  <th className="hide-md">Readiness</th>
                  <th className="hide-sm">Main reasons</th>
                  <th className="shrink">Priority</th>
                  <th className="shrink right">Score</th>
                  <th className="shrink"><span className="sr-only">Details</span></th>
                </tr>
              </thead>
              <tbody>
                {list.map((t) => {
                  const isOpen = open.has(t.id)
                  return (
                    <Fragment key={t.id}>
                      <tr className="clickable" onClick={() => toggle(t.id)}>
                        <td className="num faint">{t.rank}</td>
                        <td>
                          <button type="button" className="row-title-btn" onClick={(e) => { e.stopPropagation(); openTopic(t.id) }}>
                            {t.topicName}
                          </button>
                          <span className="cell-sub"><CourseDot courseId={t.courseId} />{t.courseName}</span>
                        </td>
                        <td className="hide-md"><ReadinessBadge status={t.readinessStatus} /></td>
                        <td className="muted hide-sm">{t.priorityReasons.join(' · ')}</td>
                        <td><PriorityBadge level={t.priority} /></td>
                        <td className="right"><ScoreBar score={t.priorityScore} level={t.priority} /></td>
                        <td>
                          <button type="button" className="icon-btn" aria-expanded={isOpen} aria-label={`Why ${t.topicName} has this rank`}
                            onClick={(e) => { e.stopPropagation(); toggle(t.id) }}>
                            {isOpen ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
                          </button>
                        </td>
                      </tr>
                      {isOpen && (
                        <tr className="expand-row">
                          <td colSpan={7}>
                            <p className="show-sm muted small" style={{ marginBottom: 8 }}>{t.priorityReasons.join(' · ')}</p>
                            <FactorBreakdown topic={t} />
                          </td>
                        </tr>
                      )}
                    </Fragment>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}
