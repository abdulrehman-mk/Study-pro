// The signed-in workspace: navigation shell plus the shared data every page
// reads (courses with topics and deadlines, priorities, the stored plan).
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import {
  LogOut,
  Menu as MenuIcon,
  Moon,
  Plus,
  Server,
  Sun,
  User,
  X,
} from 'lucide-react'
import { api } from '../api'
import { navigate, parseRoute } from '../lib/router'
import { daysUntil } from '../lib/dates'
import { CourseDot, Menu, Wordmark } from '../components/ui'
import { CoursesIcon, OverviewIcon, PlanIcon, PrioritiesIcon, ResourcesIcon } from '../components/NavIcons'
import Overview from './Overview'
import Priorities from './Priorities'
import StudyPlan from './StudyPlan'
import Courses from './Courses'
import CourseDetail from './CourseDetail'
import Resources from './Resources'
import Profile from './Profile'
import System from './System'
import TopicDrawer from './TopicDrawer'
import CourseDialog from './CourseDialog'

const WorkspaceContext = createContext(null)
export const useWorkspace = () => useContext(WorkspaceContext)

// Ordered by how often a student opens them: today's view, the plan they
// follow every day, the ranking behind it, then setup and saved videos
const NAV = [
  { page: 'overview', label: 'Overview', icon: OverviewIcon },
  { page: 'plan', label: 'Study plan', icon: PlanIcon },
  { page: 'priorities', label: 'Priorities', icon: PrioritiesIcon },
  { page: 'courses', label: 'Courses', icon: CoursesIcon },
  { page: 'resources', label: 'Resources', icon: ResourcesIcon },
]

const initials = (name) =>
  (name || '')
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0].toUpperCase())
    .join('')

export default function Workspace({ user, onUserChange, onSignOut, theme, onToggleTheme, path }) {
  const { page, id } = parseRoute(path)
  const [courses, setCourses] = useState(null)
  const [priorities, setPriorities] = useState(null)
  const [plan, setPlan] = useState(null)
  const [loadError, setLoadError] = useState('')
  const [planStale, setPlanStale] = useState(false)
  const [drawerTopicId, setDrawerTopicId] = useState(null)
  const [addingCourse, setAddingCourse] = useState(false)
  const [navOpen, setNavOpen] = useState(false)

  const loadCourses = useCallback(() =>
    api('/api/courses').then((d) => setCourses(d.courses || [])), [])
  const loadPriorities = useCallback(() =>
    api('/api/priorities').then((d) => setPriorities(d.topics || [])), [])
  const loadPlan = useCallback(() => api('/api/plan').then(setPlan), [])

  useEffect(() => {
    Promise.all([loadCourses(), loadPriorities(), loadPlan()]).catch((err) => setLoadError(err.message))
  }, [loadCourses, loadPriorities, loadPlan])

  // After any change to courses, topics, deadlines or readiness
  const refresh = useCallback(async ({ planChanged = true } = {}) => {
    if (planChanged) setPlanStale(true)
    try {
      await Promise.all([loadCourses(), loadPriorities(), loadPlan()])
    } catch (err) {
      setLoadError(err.message)
    }
  }, [loadCourses, loadPriorities, loadPlan])

  const generatePlan = useCallback(async () => {
    const data = await api('/api/plan/generate', { method: 'POST' })
    setPlan(data)
    setPlanStale(false)
    loadPriorities().catch(() => {})
    return data
  }, [loadPriorities])

  const updateSession = useCallback(async (sessionId, status) => {
    await api(`/api/sessions/${sessionId}`, { method: 'PATCH', body: { status } })
    await loadPlan()
  }, [loadPlan])

  const go = useCallback((to) => {
    setNavOpen(false)
    navigate(to)
    window.scrollTo(0, 0)
  }, [])

  const value = useMemo(() => ({
    user, onUserChange, courses, priorities, plan, planStale, setPlanStale,
    refresh, loadPlan, generatePlan, updateSession,
    openTopic: setDrawerTopicId, addCourse: () => setAddingCourse(true), go,
  }), [user, onUserChange, courses, priorities, plan, planStale, refresh, loadPlan, generatePlan, updateSession, go])

  const highCount = (priorities || []).filter((t) => t.priority === 'High').length
  const sortedCourses = [...(courses || [])].sort((a, b) => a.courseName.localeCompare(b.courseName))
  const isAdmin = user.role === 'admin'
  const activeNav = page === 'courses' && id ? 'courses' : page

  let content
  if (page === 'priorities') content = <Priorities />
  else if (page === 'plan') content = <StudyPlan />
  else if (page === 'courses' && id) content = <CourseDetail courseId={id} />
  else if (page === 'courses') content = <Courses />
  else if (page === 'resources') content = <Resources />
  else if (page === 'profile') content = <Profile />
  else if (page === 'system' && isAdmin) content = <System />
  else content = <Overview />

  return (
    <WorkspaceContext.Provider value={value}>
      <a href="#main" className="skip-link" onClick={(e) => { e.preventDefault(); document.getElementById('main')?.focus() }}>Skip to content</a>
      <div className="shell">
        <aside className={`sidebar ${navOpen ? 'open' : ''}`} aria-label="Main navigation">
          <div className="sidebar-top">
            <a href="#/overview" className="sidebar-brand"><Wordmark /></a>
            <div className="theme-switch" role="group" aria-label="Theme">
              <button type="button" aria-pressed={theme !== 'dark'} aria-label="Light theme" title="Light theme"
                onClick={() => theme === 'dark' && onToggleTheme()}><Sun size={14} /></button>
              <button type="button" aria-pressed={theme === 'dark'} aria-label="Dark theme" title="Dark theme"
                onClick={() => theme !== 'dark' && onToggleTheme()}><Moon size={14} /></button>
            </div>
            <button type="button" className="icon-btn sidebar-close" onClick={() => setNavOpen(false)} aria-label="Close menu">
              <X size={16} />
            </button>
          </div>
          <nav className="sidebar-nav">
            {NAV.map(({ page: p, label, icon: Icon }) => (
              <a key={p} href={`#/${p}`} className="nav-item" aria-current={activeNav === p ? 'page' : undefined}
                onClick={() => setNavOpen(false)} title={label}>
                <Icon size={18} />
                <span className="nav-label">{label}</span>
                {p === 'priorities' && highCount > 0 && <span className="nav-count num">{highCount}</span>}
              </a>
            ))}
            {isAdmin && (
              <a href="#/system" className="nav-item" aria-current={page === 'system' ? 'page' : undefined} onClick={() => setNavOpen(false)} title="System status">
                <Server size={16} aria-hidden="true" />
                <span className="nav-label">System status</span>
              </a>
            )}
          </nav>

          <div className="sidebar-section">
            <div className="sidebar-section-head">
              <span>Your courses</span>
              <button type="button" className="icon-btn sm" onClick={() => setAddingCourse(true)} aria-label="Add course" title="Add course">
                <Plus size={14} />
              </button>
            </div>
            <ul className="sidebar-courses">
              {sortedCourses.map((c) => {
                const days = c.examDate ? daysUntil(c.examDate) : null
                return (
                  <li key={c.id}>
                    <a href={`#/courses/${c.id}`} className="nav-item course-link" aria-current={page === 'courses' && id === c.id ? 'page' : undefined}
                      onClick={() => setNavOpen(false)}>
                      <CourseDot courseId={c.id} />
                      <span className="nav-label">{c.courseName}</span>
                      {days !== null && days >= 0 && (
                        <span className={`nav-count num ${days <= 7 ? 'soon' : ''}`} title={`Exam in ${days} days`}>{days}d</span>
                      )}
                    </a>
                  </li>
                )
              })}
              {courses && courses.length === 0 && <li className="sidebar-empty">No courses yet</li>}
            </ul>
          </div>

          <div className="sidebar-account">
            <Menu
              label="Account menu"
              up
              className="account-btn"
              icon={
                <>
                  <span className="avatar" aria-hidden="true">{initials(user.fullName)}</span>
                  <span className="account-text">
                    <span className="account-name">{user.fullName}</span>
                    <span className="account-email">{user.email}</span>
                  </span>
                </>
              }
              items={[
                { label: 'Profile and study hours', icon: <User size={14} />, onSelect: () => go('/profile') },
                { label: theme === 'dark' ? 'Light theme' : 'Dark theme', icon: theme === 'dark' ? <Sun size={14} /> : <Moon size={14} />, onSelect: onToggleTheme },
                'divider',
                { label: 'Sign out', icon: <LogOut size={14} />, onSelect: onSignOut },
              ]}
            />
          </div>
        </aside>
        {navOpen && <div className="sidebar-scrim" onClick={() => setNavOpen(false)} aria-hidden="true" />}

        <div className="main-col">
          <header className="topbar">
            <button type="button" className="icon-btn" onClick={() => setNavOpen(true)} aria-label="Open menu">
              <MenuIcon size={18} />
            </button>
            <a href="#/overview"><Wordmark size={18} /></a>
            <button type="button" className="icon-btn" onClick={onToggleTheme} aria-label={theme === 'dark' ? 'Use light theme' : 'Use dark theme'}>
              {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
            </button>
          </header>
          <main id="main" className="main" tabIndex={-1}>
            {loadError && (
              <div className="page-error" role="alert">{loadError}</div>
            )}
            {content}
          </main>
        </div>

        <nav className="tabbar" aria-label="Main navigation">
          {NAV.map(({ page: p, label, icon: Icon }) => (
            <a key={p} href={`#/${p}`} aria-current={activeNav === p ? 'page' : undefined}>
              <Icon size={20} />
              <span>{label === 'Study plan' ? 'Plan' : label}</span>
            </a>
          ))}
        </nav>
      </div>

      {drawerTopicId && <TopicDrawer topicId={drawerTopicId} onClose={() => setDrawerTopicId(null)} />}
      {addingCourse && <CourseDialog onClose={() => setAddingCourse(false)} />}
    </WorkspaceContext.Provider>
  )
}
