import { ShieldCheck } from 'lucide-react'

export default function Header() {
  return (
    <header className="header" id="header">
      <div className="header-brand">
        <div className="header-icon">
          <ShieldCheck size={22} color="#fff" />
        </div>
        <h1>FactCheck Agent</h1>
      </div>
      <span className="header-badge">AI Powered</span>
    </header>
  )
}
