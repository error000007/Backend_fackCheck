import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import ClaimCard from './ClaimCard'

const FILTERS = ['All', 'Verified', 'Inaccurate', 'False', 'Unverified']

export default function ResultsPanel({ results }) {
  const [filter, setFilter] = useState('All')

  const filtered =
    filter === 'All'
      ? results
      : results.filter(
          (r) => r.verdict.toLowerCase() === filter.toLowerCase()
        )

  return (
    <div className="results-section" id="results-section">
      <div className="results-header">
        <h2>Detailed Claims ({filtered.length})</h2>
        <div className="filter-bar">
          {FILTERS.map((f) => (
            <button
              key={f}
              className={`filter-btn ${filter === f ? 'active' : ''}`}
              onClick={() => setFilter(f)}
              id={`filter-${f.toLowerCase()}`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      <AnimatePresence mode="popLayout">
        {filtered.map((claim, i) => (
          <motion.div
            key={`${claim.claim}-${i}`}
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ delay: i * 0.05, duration: 0.35 }}
          >
            <ClaimCard claim={claim} index={i} />
          </motion.div>
        ))}
      </AnimatePresence>

      {filtered.length === 0 && (
        <p style={{ textAlign: 'center', color: 'var(--text-muted)', padding: 32 }}>
          No claims match this filter.
        </p>
      )}
    </div>
  )
}
