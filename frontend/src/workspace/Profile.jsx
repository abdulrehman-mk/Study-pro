// Student profile: name and program, email (read only), study hours.
import { useState } from 'react'
import { api } from '../api'
import { formatTimestamp } from '../lib/dates'
import { isListedProgram } from '../lib/programs'
import { validateAcademicProgram, validateFullName } from '../lib/validation'
import { Notice, Spinner } from '../components/ui'
import { useToast } from '../components/toast'
import { useWorkspace } from './Workspace'
import PageHeader from './PageHeader'
import ProgramField from '../auth/ProgramField'
import { StudyHoursForm } from './StudyHoursDialog'

export default function Profile() {
  const { user, onUserChange } = useWorkspace()
  const toast = useToast()
  const listed = isListedProgram(user.academicProgram)
  const [name, setName] = useState(user.fullName)
  const [select, setSelect] = useState(listed ? user.academicProgram : 'Other')
  const [custom, setCustom] = useState(listed ? '' : user.academicProgram)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const save = async (e) => {
    e.preventDefault()
    setError('')
    const n = validateFullName(name)
    if (n.error) return setError(n.error)
    const p = validateAcademicProgram(select === 'Other' ? custom : select)
    if (p.error) return setError(p.error)
    setBusy(true)
    try {
      const data = await api('/api/profile', { method: 'PUT', body: { fullName: n.value, academicProgram: p.value } })
      onUserChange(data.student)
      toast('Profile saved')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="page narrow">
      <PageHeader title="Profile" description="Your details and the time you have for study each week." />

      <section className="panel">
        <div className="panel-head"><h2>Account</h2></div>
        <form className="panel-body form-stack" onSubmit={save} noValidate>
          {error && <Notice type="error">{error}</Notice>}
          <div className="field">
            <label htmlFor="p-name">Full name</label>
            <input id="p-name" className="input" value={name} onChange={(e) => setName(e.target.value)} maxLength={100} />
          </div>
          <div className="field">
            <label htmlFor="p-email">Email</label>
            <input id="p-email" className="input" value={user.email} readOnly aria-describedby="p-email-hint" />
            <span id="p-email-hint" className="field-hint">Your sign-in identity, so it cannot be changed.</span>
          </div>
          <ProgramField select={select} custom={custom} onSelect={setSelect} onCustom={setCustom} idPrefix="p-program" />
          <div className="form-foot">
            <span className="faint small">Member since {user.createdAt ? formatTimestamp(user.createdAt, { withTime: false }) : '–'}</span>
            <button type="submit" className="btn btn-primary" disabled={busy}>{busy && <Spinner />} Save profile</button>
          </div>
        </form>
      </section>

      <section className="panel">
        <div className="panel-head"><h2>Study hours</h2><span className="meta">Used to build your study plan</span></div>
        <div className="panel-body">
          <StudyHoursForm
            onSaved={() => toast('Study hours saved. Rebuild your plan to use them.')}
            footer={(saving) => (
              <div className="form-foot">
                <span />
                <button type="submit" className="btn btn-primary" disabled={saving}>{saving && <Spinner />} Save hours</button>
              </div>
            )}
          />
        </div>
      </section>
    </div>
  )
}
