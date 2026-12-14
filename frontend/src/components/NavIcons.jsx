// StudyWise's own icons for the main navigation, drawn to match the logo:
// rounded strokes on a 24px grid, with one small filled mark per icon that
// turns petrol on the current page (see .nav-item[aria-current] .nav-mark).
const base = (size, children) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    {children}
  </svg>
)

// A study desk seen from above: one large tile and two small ones
export const OverviewIcon = ({ size = 16 }) => base(size, (
  <>
    <rect x="3.5" y="4" width="10" height="16" rx="2.5" />
    <rect x="16.5" y="4" width="4" height="7" rx="2" />
    <rect className="nav-mark" x="16.5" y="13.5" width="4" height="6.5" rx="2" fill="currentColor" stroke="none" />
  </>
))

// A ranked list: the first line is the longest and carries the dot
export const PrioritiesIcon = ({ size = 16 }) => base(size, (
  <>
    <circle className="nav-mark" cx="5" cy="6.5" r="1.9" fill="currentColor" stroke="none" />
    <path d="M9.5 6.5h10M5 12h11M5 17.5h7" />
  </>
))

// A week page with one session block filled in
export const PlanIcon = ({ size = 16 }) => base(size, (
  <>
    <rect x="3.5" y="5" width="17" height="15" rx="3" />
    <path d="M8 3v4M16 3v4M3.5 10h17" />
    <rect className="nav-mark" x="7" y="13" width="5" height="4" rx="1.2" fill="currentColor" stroke="none" />
  </>
))

// Two course books leaning together
export const CoursesIcon = ({ size = 16 }) => base(size, (
  <>
    <rect x="4" y="4" width="5.5" height="16" rx="1.6" />
    <path d="M12.6 5.4l3.4-.9a1.5 1.5 0 0 1 1.8 1.06l3.3 12.3a1.5 1.5 0 0 1-1.06 1.84l-3.4.9a1.5 1.5 0 0 1-1.84-1.06L11.5 7.2a1.5 1.5 0 0 1 1.1-1.8z" />
    <path className="nav-mark" d="M5.8 8h1.9" strokeWidth="2.2" />
  </>
))

// A saved video: a screen with a play mark
export const ResourcesIcon = ({ size = 16 }) => base(size, (
  <>
    <rect x="3" y="5" width="18" height="13" rx="3" />
    <path className="nav-mark" d="M10.5 9.2v4.6l3.9-2.3z" fill="currentColor" strokeWidth="1.2" />
    <path d="M8 21h8" />
  </>
))
