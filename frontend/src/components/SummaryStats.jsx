import { motion } from 'framer-motion'

export default function SummaryStats({ summary, total, filename, onReset }) {
  const cards = [
    { label: 'Total Claims', value: total, cls: 'total' },
    { label: 'Verified', value: summary.verified, cls: 'verified' },
    { label: 'Inaccurate', value: summary.inaccurate, cls: 'inaccurate' },
    { label: 'False', value: summary.false, cls: 'false-card' },
  ]

  return (
    <div className="summary-section" id="summary-section">
      <div className="summary-header">
        <h2>Analysis Results</h2>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span className="summary-filename">{filename}</span>
          <button className="new-check-btn" onClick={onReset} id="new-check-btn">
            New Check
          </button>
        </div>
      </div>
      <div className="stats-grid">
        {cards.map((card, i) => (
          <motion.div
            key={card.cls}
            className={`stat-card ${card.cls}`}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1, duration: 0.4 }}
          >
            <div className="stat-number">{card.value}</div>
            <div className="stat-label">{card.label}</div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
