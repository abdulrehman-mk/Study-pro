import { useState } from 'react'
import { Dialog, Notice, Spinner } from '../components/ui'

// Ask before a delete. `onConfirm` returns a promise; errors stay in the dialog.
export default function ConfirmDialog({ title, children, confirmLabel = 'Delete', onConfirm, onClose }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const confirm = async () => {
    setBusy(true)
    setError('')
    try {
      await onConfirm()
      onClose()
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }
  return (
    <Dialog
      title={title}
      onClose={onClose}
      footer={
        <>
          <button type="button" className="btn btn-secondary" onClick={onClose} data-autofocus>Cancel</button>
          <button type="button" className="btn btn-danger" onClick={confirm} disabled={busy}>{busy && <Spinner />} {confirmLabel}</button>
        </>
      }
    >
      <div className="muted">{children}</div>
      {error && <Notice type="error">{error}</Notice>}
    </Dialog>
  )
}
