import { AlertTriangle, X } from 'lucide-react'

export default function ErrorBanner({ message, onDismiss }) {
  return (
    <div className="error-banner" id="error-banner">
      <AlertTriangle size={20} className="error-icon" />
      <p style={{ flex: 1 }}>{message}</p>
      <X
        size={18}
        style={{ cursor: 'pointer', color: 'var(--text-muted)' }}
        onClick={onDismiss}
      />
    </div>
  )
}
