// Tiny hash router: each page has its own address (#/plan, #/courses/4), so
// Back, refresh and bookmarks work without adding a routing library.
import { useEffect, useState } from 'react'

const read = () => window.location.hash.replace(/^#/, '') || '/'

export function navigate(path, { replace = false } = {}) {
  const target = `#${path}`
  if (window.location.hash === target) return
  if (replace) window.history.replaceState(null, '', target)
  else window.location.hash = path
  if (replace) window.dispatchEvent(new HashChangeEvent('hashchange'))
}

export function useRoute() {
  const [path, setPath] = useState(read)
  useEffect(() => {
    const onChange = () => setPath(read())
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])
  return path
}

// "/courses/4" -> { page: "courses", id: 4 }
export function parseRoute(path) {
  const [page = '', id] = path.split('?')[0].replace(/^\/+/, '').split('/')
  const n = Number(id)
  return { page, id: Number.isInteger(n) && n > 0 ? n : null }
}
