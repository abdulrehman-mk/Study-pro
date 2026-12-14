// All courses as a table: exam, next deadline, topics and readiness.
import { useState } from 'react'
import { BookOpen, ChevronRight, MoreHorizontal, Pencil, Plus, Trash2 } from 'lucide-react'
import { api } from '../api'
import { daysUntil, formatIsoDate } from '../lib/dates'
import { CourseDot, EmptyState, Menu, ReadinessBar, SkeletonRows } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'
import PageHeader from './PageHeader'
import CourseDialog from './CourseDialog'
import ConfirmDialog from './ConfirmDialog'
import { Countdown } from './Overview'

function nextDeadline(course) {
  return (course.deadlines || []).find((d) => daysUntil(d.dueDate) >= 0) || null
}

export default function Courses() {
  const { courses, addCourse, go, refresh } = useWorkspace()
  const toast = useToast()
  const [editing, setEditing] = useState(null)
  const [deleting, setDeleting] = useState(null)

  const sorted = [...(courses || [])].sort((a, b) => {
    const ax = a.examDate && daysUntil(a.examDate) >= 0 ? a.examDate : '9999'
    const bx = b.examDate && daysUntil(b.examDate) >= 0 ? b.examDate : '9999'
    return ax.localeCompare(bx) || a.courseName.localeCompare(b.courseName)
  })
  const topicCount = (courses || []).reduce((a, c) => a + c.topics.length, 0)

  return (
    <div className="page">
      <PageHeader
        title="Courses"
        description={courses ? `${courses.length} ${courses.length === 1 ? 'course' : 'courses'} · ${topicCount} ${topicCount === 1 ? 'topic' : 'topics'}` : null}
        actions={<button type="button" className="btn btn-primary" onClick={addCourse}><Plus size={16} /> Add course</button>}
      />
      <section className="panel">
        {!courses ? (
          <SkeletonRows rows={5} />
        ) : courses.length === 0 ? (
          <EmptyState icon={BookOpen} title="No courses yet"
            action={<button type="button" className="btn btn-primary" onClick={addCourse}><Plus size={16} /> Add your first course</button>}>
            Add the courses you are taking this semester. Exam dates and deadlines help StudyWise rank what to study first.
          </EmptyState>
        ) : (
          <div className="table-wrap">
            <table className="table stack">
              <thead>
                <tr>
                  <th>Course</th>
                  <th>Exam</th>
                  <th className="hide-md">Next deadline</th>
                  <th className="shrink right">Topics</th>
                  <th className="hide-sm">Readiness</th>
                  <th className="shrink"><span className="sr-only">Actions</span></th>
                </tr>
              </thead>
              <tbody>
                {sorted.map((c) => {
                  const dl = nextDeadline(c)
                  return (
                    <tr key={c.id} className="clickable" onClick={() => go(`/courses/${c.id}`)}>
                      <td>
                        <a href={`#/courses/${c.id}`} className="cell-title row-link" onClick={(e) => e.stopPropagation()}>{c.courseName}</a>
                        <span className="cell-sub"><CourseDot courseId={c.id} />{c.creditHours ? <span>{c.creditHours} credit hours</span> : null}</span>
                      </td>
                      <td>
                        {c.examDate ? (
                          <span className="cell-stack">
                            <span>{formatIsoDate(c.examDate, { withYear: false })}</span>
                            <Countdown date={c.examDate} />
                          </span>
                        ) : <span className="faint">Not set</span>}
                      </td>
                      <td className="hide-md">
                        {dl ? (
                          <span className="cell-stack">
                            <span>{dl.title}</span>
                            <span className="faint small">{formatIsoDate(dl.dueDate, { withYear: false })} · <Countdown date={dl.dueDate} /></span>
                          </span>
                        ) : <span className="faint">None</span>}
                      </td>
                      <td className="right num">{c.topics.length}</td>
                      <td className="hide-sm"><ReadinessBar topics={c.topics} summary /></td>
                      <td className="nowrap">
                        <Menu label={`Actions for ${c.courseName}`} icon={<MoreHorizontal size={16} />} items={[
                          { label: 'Edit course', icon: <Pencil size={14} />, onSelect: () => setEditing(c) },
                          { label: 'Delete course', icon: <Trash2 size={14} />, danger: true, onSelect: () => setDeleting(c) },
                        ]} />
                        <ChevronRight size={16} className="row-chevron hide-sm" style={{ display: 'inline-block', verticalAlign: 'middle' }} />
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {editing && <CourseDialog course={editing} onClose={() => setEditing(null)} />}
      {deleting && (
        <ConfirmDialog
          title={`Delete ${deleting.courseName}?`}
          confirmLabel="Delete course"
          onClose={() => setDeleting(null)}
          onConfirm={async () => {
            await api(`/api/courses/${deleting.id}`, { method: 'DELETE' })
            await refresh()
            toast(`Deleted ${deleting.courseName}`)
          }}
        >
          Its {deleting.topics.length} topics, deadlines, saved videos and planned sessions are deleted too. This cannot be undone.
        </ConfirmDialog>
      )}
    </div>
  )
}
