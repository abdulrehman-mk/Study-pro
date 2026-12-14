// Admin only: account totals and connectivity checks (the API refuses students).
import { Fragment, useEffect, useState } from 'react'
import { api } from '../api'
import { Notice, SkeletonRows, Spinner } from '../components/ui'
import PageHeader from './PageHeader'

export default function System() {
  const [totals, setTotals] = useState(null)
  const [error, setError] = useState('')
  const [health, setHealth] = useState(null)
  const [db, setDb] = useState(null)
  const [busy, setBusy] = useState('')

  useEffect(() => {
    api('/api/admin/overview').then(setTotals).catch((err) => setError(err.message))
  }, [])

  const check = async (kind) => {
    setBusy(kind)
    try {
      const data = await api(kind === 'api' ? '/api/health' : '/api/db-check', { auth: kind !== 'api' })
      ;(kind === 'api' ? setHealth : setDb)({ ok: true, text: data.message || 'Connected' })
    } catch (err) {
      ;(kind === 'api' ? setHealth : setDb)({ ok: false, text: err.message })
    } finally {
      setBusy('')
    }
  }

  const rows = totals ? [
    ['Students', totals.students], ['Admins', totals.admins], ['Courses', totals.courses], ['Topics', totals.topics], ['Active sessions', totals.activeSessions],
  ] : []

  return (
    <div className="page narrow">
      <PageHeader title="System status" description="Visible to administrators only." />
      {error && <Notice type="error">{error}</Notice>}
      <section className="panel">
        <div className="panel-head"><h2>Totals</h2></div>
        {!totals ? !error && <SkeletonRows rows={3} /> : (
          <dl className="dl panel-body">
            {rows.map(([k, v]) => <Fragment key={k}><dt>{k}</dt><dd className="num">{v ?? '–'}</dd></Fragment>)}
          </dl>
        )}
      </section>
      <section className="panel">
        <div className="panel-head"><h2>Connectivity</h2></div>
        <div className="panel-body form-stack">
          {[['api', 'API server', health], ['db', 'PostgreSQL database', db]].map(([kind, label, state]) => (
            <div key={kind} className="form-foot">
              <span>{label} {state && <span className={`badge ${state.ok ? 'badge-good' : 'badge-urgent'}`}>{state.ok ? 'OK' : 'Failed'}</span>} {state && <span className="faint small">{state.text}</span>}</span>
              <button type="button" className="btn btn-secondary btn-sm" onClick={() => check(kind)} disabled={busy === kind}>{busy === kind && <Spinner />} Check</button>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
