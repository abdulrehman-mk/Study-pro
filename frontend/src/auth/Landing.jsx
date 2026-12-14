// Public landing page: what StudyWise does, in the student's terms.
import { ArrowRight, BarChart3, Bell, CalendarClock, CalendarDays, ClipboardCheck, Code2, ListChecks, ListOrdered, MessagesSquare, Moon, Presentation, PlayCircle, Sun } from 'lucide-react'
import { Wordmark } from '../components/ui'
import { StoryDemo } from './AuthStory'
import HeroBackdrop from '../components/HeroBackdrop'

// The real priority weights (backend/priority.py), shown as one bar
const WEIGHTS = [
  { label: 'Exam or deadline', share: 35, color: 'var(--chart-petrol)' },
  { label: 'Importance', share: 20, color: 'var(--chart-sky)' },
  { label: 'Quiz score', share: 20, color: 'var(--chart-sage)' },
  { label: 'Readiness', share: 15, color: 'var(--chart-sand)' },
  { label: 'Confidence', share: 10, color: 'var(--chart-rose)' },
]

const FEATURES = [
  { icon: ListOrdered, title: 'See what to study first', visual: 'rank' },
  { icon: CalendarDays, title: 'Get a plan for your week', visual: 'week' },
  { icon: ClipboardCheck, title: 'Check how ready you are', visual: 'check' },
  { icon: PlayCircle, title: 'Save videos for each topic', visual: 'video' },
]

// Planned for the next release (FYP-II); shown as planned, not as working features
const COMING = [
  { icon: CalendarClock, title: 'Plans that adjust when you miss a day' },
  { icon: MessagesSquare, title: 'Ask questions about a topic' },
  { icon: Presentation, title: 'Study notes from your slides' },
  { icon: ListChecks, title: 'Full quizzes for every topic' },
  { icon: Code2, title: 'Coding Lab' },
  { icon: BarChart3, title: 'Progress charts' },
  { icon: Bell, title: 'Reminders' },
]

const YEAR = new Date().getFullYear()

const STEPS = ['Add your courses', 'Rate each topic', 'Follow your plan']

function FeatureVisual({ kind }) {
  if (kind === 'rank') {
    return (
      <div className="fv fv-rank">
        {[['Memory Management', 94, 'High'], ['Indexing & B-Trees', 81, 'High'], ['Eigenvalues', 48, 'Medium']].map(([t, s, l]) => (
          <div key={t} className="fv-row">
            <span className="fv-name">{t}</span>
            <span className={`badge badge-${l === 'High' ? 'urgent' : 'attention'}`}>{l}</span>
            <span className="num">{s}</span>
          </div>
        ))}
      </div>
    )
  }
  if (kind === 'week') {
    const days = [[1, 2], [1, 3], [2], [1, 4], [3], [1, 2, 4], [1]]
    return (
      <div className="fv fv-week">
        {days.map((blocks, d) => (
          <div key={d} className="fv-day">
            <span>{'MTWTFSS'[d]}</span>
            {blocks.map((c, i) => <i key={i} style={{ '--c': `var(--course-${c})` }} />)}
          </div>
        ))}
      </div>
    )
  }
  if (kind === 'check') {
    return (
      <div className="fv fv-check">
        <div className="fv-score"><span className="num">80%</span> 4 of 5 correct</div>
        <div className="fv-suggest">Suggested: <span className="badge badge-good">Performing well</span></div>
      </div>
    )
  }
  return (
    <div className="fv fv-video">
      {['Paging explained step by step', 'Deadlock avoidance in 10 minutes'].map((t) => (
        <div key={t} className="fv-row">
          <span className="fv-thumb"><PlayCircle size={14} /></span>
          <span className="fv-name">{t}</span>
        </div>
      ))}
    </div>
  )
}

export default function Landing({ theme, onToggleTheme }) {
  return (
    <div className="landing">
      <header className="landing-nav">
        <div className="landing-container landing-nav-inner">
          <a href="#/" aria-label="StudyWise home"><Wordmark /></a>
          <nav className="landing-nav-links" aria-label="Account">
            <button type="button" className="icon-btn" onClick={onToggleTheme} aria-label={theme === 'dark' ? 'Use light theme' : 'Use dark theme'}>
              {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
            </button>
            <a href="#/sign-in" className="landing-link">Sign in</a>
            <a href="#/sign-up" className="btn btn-hero btn-sm">Create account</a>
          </nav>
        </div>
      </header>

      <div className="landing-top hero-surface">
        <HeroBackdrop />
        <main id="main">
          <section className="landing-hero landing-container">
            <div className="landing-hero-copy">
              <p className="landing-kicker">For university students</p>
              <h1 className="landing-title">Know what to study before every exam</h1>
              <p className="landing-lead">
                Add your courses and exam dates. StudyWise shows which topic to study first and makes a plan for your week.
              </p>
              <div className="landing-actions">
                <a href="#/sign-up" className="btn btn-hero btn-lg">Create a free account <ArrowRight size={16} /></a>
                <a href="#/sign-in" className="btn btn-hero-ghost btn-lg">Sign in</a>
              </div>
              <ul className="landing-points">
                <li>Free for students</li>
                <li>Every score explained</li>
              </ul>
            </div>
            <div className="landing-hero-demo story-window story-scope">
              <StoryDemo showText={false} />
            </div>
          </section>
        </main>
      </div>

      <section className="landing-container landing-weights" aria-labelledby="weights-title">
        <div className="landing-section-head">
          <h2 id="weights-title" className="landing-h2">How the score works</h2>
          <p>Five things decide which topic comes first</p>
        </div>
        <ul className="weights-chart">
          {WEIGHTS.map((w) => (
            <li key={w.label}>
              <span className="weights-label">{w.label}</span>
              <span className="weights-track"><span className="weights-fill" style={{ width: `${(w.share / 35) * 100}%`, '--tone': w.color }} /></span>
              <span className="weights-share num">{w.share}%</span>
            </li>
          ))}
        </ul>
      </section>

      <div className="landing-band">
        <section className="landing-container landing-features" aria-labelledby="features-title">
          <div className="landing-section-head">
            <h2 id="features-title" className="landing-h2">What you can do</h2>
          </div>
          <div className="landing-feature-grid">
            {FEATURES.map(({ icon: Icon, title, visual }) => (
              <article key={title} className="landing-feature">
                <FeatureVisual kind={visual} />
                <h3><Icon size={18} aria-hidden="true" /> {title}</h3>
              </article>
            ))}
          </div>
        </section>
      </div>

      <section className="landing-container landing-coming" aria-labelledby="coming-title">
        <div className="landing-section-head">
          <span className="planned-tag">Planned</span>
          <h2 id="coming-title" className="landing-h2">Coming next</h2>
          <p>Not available yet</p>
        </div>
        <ul className="landing-coming-grid">
          {COMING.map(({ icon: Icon, title }) => (
            <li key={title}>
              <span className="coming-icon"><Icon size={18} aria-hidden="true" /></span>
              <h3>{title}</h3>
            </li>
          ))}
        </ul>
      </section>

      <div className="landing-band">
        <section className="landing-container landing-steps" aria-labelledby="steps-title">
          <h2 id="steps-title" className="landing-h2">Get started in three steps</h2>
          <ol>
            {STEPS.map((title, i) => (
              <li key={title}>
                <span className="landing-step-num num">{i + 1}</span>
                <strong>{title}</strong>
              </li>
            ))}
          </ol>
        </section>
      </div>

      <section className="landing-cta story-scope" aria-labelledby="cta-title">
        <div className="landing-container landing-cta-inner">
          <h2 id="cta-title">Start with your next exam</h2>
          <p>Setup takes a few minutes</p>
          <a href="#/sign-up" className="btn btn-hero btn-lg">Get started <ArrowRight size={16} /></a>
        </div>
      </section>

      <footer className="landing-footer">
        <div className="landing-container landing-footer-inner">
          <a href="#/" className="landing-footer-brand" aria-label="StudyWise home"><Wordmark size={20} /></a>
          <nav className="landing-footer-links" aria-label="Account">
            <a href="#/sign-in">Sign in</a>
            <a href="#/sign-up">Create account</a>
          </nav>
          <p className="landing-footer-copy">© {YEAR} StudyWise</p>
        </div>
      </footer>
    </div>
  )
}
