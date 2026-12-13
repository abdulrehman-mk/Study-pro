// Hero backdrop: graph paper fading out from the centre, and a study route
// (the same shape as the logo) with stops along the way. Colours follow the theme.
export default function HeroBackdrop() {
  return (
    <svg className="hero-backdrop" aria-hidden="true" preserveAspectRatio="xMidYMid slice" viewBox="0 0 1440 760">
      <defs>
        <pattern id="hero-grid" width="40" height="40" patternUnits="userSpaceOnUse">
          <path d="M40 0H0V40" fill="none" stroke="var(--hero-grid)" strokeWidth="1" />
        </pattern>
        <radialGradient id="hero-fade" cx="50%" cy="40%" r="65%">
          <stop offset="0" stopColor="#fff" stopOpacity="1" />
          <stop offset="1" stopColor="#fff" stopOpacity="0" />
        </radialGradient>
        <mask id="hero-mask">
          <rect width="1440" height="760" fill="url(#hero-fade)" />
        </mask>
      </defs>
      <rect width="1440" height="760" fill="url(#hero-grid)" mask="url(#hero-mask)" />
      <path className="hero-route" d="M-40 730 C 260 730 420 700 620 700 S 880 650 1000 560 S 1240 330 1360 300 S 1460 240 1500 220"
        fill="none" stroke="var(--hero-route)" strokeWidth="2" strokeDasharray="2 10" strokeLinecap="round" />
      {[[200, 726], [620, 700], [1360, 300]].map(([x, y], i) => (
        <g key={i} className="hero-stop" style={{ '--i': i }}>
          <circle cx={x} cy={y} r="14" fill="var(--hero-stop-ring)" />
          <circle cx={x} cy={y} r="5" fill="var(--hero-stop)" />
        </g>
      ))}
    </svg>
  )
}
