// Small display helpers shared by several pages

// "1 h", "1.5 h"
export const hoursText = (h) => `${Number(h) % 1 ? Number(h).toFixed(1) : Number(h)} h`

// A stable colour per course, from the six course tokens
export const courseColor = (courseId) => `var(--course-${((Number(courseId) || 1) - 1) % 6 + 1})`

// Plain words for the three priority levels the backend computes
export const PRIORITY_LABEL = { High: 'Study first', Medium: 'Study soon', Low: 'Can wait' }
