// A short looping demo of what StudyWise does, on example data: used beside
// the sign-in forms and in the landing page hero. Decorative, so hidden from
// screen readers; it stops on one scene when reduced motion is preferred.
import { useEffect, useState } from 'react'
import HeroBackdrop from '../components/HeroBackdrop'

const SCENES = [
  {
    step: 'Add courses',
    title: 'Your exams and deadlines in one place',
    caption: 'Add each course with its exam date, assignments and the topics it covers.',
  },
  {
    step: 'See what comes first',
    title: 'Every topic ranked, with its reasons',
    caption: 'Exam urgency, deadlines, importance and how ready you are make one score you can check.',
  },
  {
    step: 'Plan the week',
    title: 'A plan that fits the hours you have',
    caption: 'Sessions go to the topics that need them most, and stop before each exam.',
  },
]

const COURSES = [
  { name: 'Operating Systems', meta: 'Exam in 6 days', c: 1, urgent: true },
  { name: 'Software Engineering', meta: 'SRS assignment due in 3 days', c: 3, urgent: true },
  { name: 'Database Systems', meta: 'Exam in 12 days', c: 2 },
  { name: 'Linear Algebra', meta: 'Problem set due in 9 days', c: 4 },
]

const TOPICS = [
  { name: 'Memory Management', reason: 'Exam in 6 days · Needs revision', score: 94, c: 1 },
  { name: 'Indexing & B-Trees', reason: 'Exam in 12 days · Needs practice', score: 81, c: 2 },
  { name: 'UML Diagrams', reason: 'SRS due in 3 days · Medium confidence', score: 66, c: 3 },
  { name: 'Eigenvalues', reason: 'Problem set in 9 days · Improving', score: 48, c: 4 },
]

const WEEK = [
  ['Mon', [1, 2]], ['Tue', [1, 3]], ['Wed', [3, 2]], ['Thu', [1, 4]], ['Fri', [2]], ['Sat', [1, 2, 4]], ['Sun', [1]],
]

const level = (s) => (s >= 65 ? 'High' : s >= 40 ? 'Medium' : 'Low')

export function StoryDemo({ showText = true }) {
  // With reduced motion, show one still scene instead of cycling through them
  const [reducedMotion] = useState(() => Boolean(window.matchMedia?.('(prefers-reduced-motion: reduce)').matches))
  const [scene, setScene] = useState(reducedMotion ? 1 : 0)

  useEffect(() => {
    if (reducedMotion) return undefined
    const timer = setInterval(() => setScene((s) => (s + 1) % SCENES.length), 4200)
    return () => clearInterval(timer)
  }, [reducedMotion])

  const current = SCENES[scene]
  return (
    <div className="story" aria-hidden="true">
      <div className="story-chrome">
        <span className="story-chrome-dots"><i /><i /><i /></span>
        <span className="story-chrome-title">StudyWise</span>
        <span className="story-chrome-tag">Example</span>
      </div>
      <ol className="story-steps">
        {SCENES.map((s, i) => (
          <li key={s.step} className={i === scene ? 'active' : i < scene ? 'done' : ''}>
            <span className="story-step-num">{i + 1}</span>
            <span className="story-step-label">{s.step}</span>
            {i === scene && <span className="story-progress" key={scene} />}
          </li>
        ))}
      </ol>

      <div className="story-stage" key={scene}>
        {showText && (
          <>
            <p className="story-title">{current.title}</p>
            <p className="story-caption">{current.caption}</p>
          </>
        )}

        <div className="story-card">
          {scene === 0 && (
            <ul className="story-list">
              {COURSES.map((c, i) => (
                <li key={c.name} style={{ '--i': i }}>
                  <span className="story-dot" style={{ background: `var(--course-${c.c})` }} />
                  <span className="story-name">{c.name}</span>
                  <span className={`story-meta ${c.urgent ? 'urgent' : ''}`}>{c.meta}</span>
                </li>
              ))}
            </ul>
          )}
          {scene === 1 && (
            <ul className="story-list">
              {TOPICS.map((t, i) => (
                <li key={t.name} style={{ '--i': i }} className="story-ranked">
                  <span className="story-rank num">{i + 1}</span>
                  <span className="story-topic">
                    <span className="story-name">{t.name}</span>
                    <span className="story-meta">{t.reason}</span>
                  </span>
                  <span className={`story-level level-${level(t.score).toLowerCase()}`}>{level(t.score)}</span>
                  <span className="story-bar"><span style={{ '--w': `${t.score}%` }} /></span>
                  <span className="story-score num">{t.score}</span>
                </li>
              ))}
            </ul>
          )}
          {scene === 2 && (
            <div className="story-week">
              {WEEK.map(([day, blocks], d) => (
                <div key={day} className="story-day">
                  <span className="story-day-name">{day}</span>
                  {blocks.map((c, b) => (
                    <span key={b} className="story-block" style={{ '--c': `var(--course-${c})`, '--i': d * 2 + b }} />
                  ))}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default function AuthStory() {
  return (
    <aside className="auth-aside hero-surface" aria-hidden="true">
      <HeroBackdrop />
      <div className="story-window story-scope">
        <StoryDemo />
      </div>
    </aside>
  )
}
