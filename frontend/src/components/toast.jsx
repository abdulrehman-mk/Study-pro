// Short confirmations ("Course saved") shown bottom-right for four seconds.
import { createContext, useCallback, useContext, useMemo, useRef, useState } from 'react'
import { AlertTriangle, CircleCheck } from 'lucide-react'

const ToastContext = createContext(() => {})

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([])
  const nextId = useRef(1)
  const show = useCallback((message, type = 'success') => {
    const id = nextId.current++
    setToasts((list) => [...list.slice(-2), { id, message, type }])
    setTimeout(() => setToasts((list) => list.filter((t) => t.id !== id)), 4000)
  }, [])
  const value = useMemo(() => show, [show])
  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="toasts" aria-live="polite">
        {toasts.map((t) => (
          <div key={t.id} className={`toast ${t.type}`} role={t.type === 'error' ? 'alert' : 'status'}>
            {t.type === 'error' ? <AlertTriangle size={16} aria-hidden="true" /> : <CircleCheck size={16} aria-hidden="true" />}
            <span>{t.message}</span>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  )
}

export const useToast = () => useContext(ToastContext)
