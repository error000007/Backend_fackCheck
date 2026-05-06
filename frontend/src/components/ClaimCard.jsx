import { ExternalLink } from 'lucide-react'

export default function ClaimCard({ claim, index }) {
  const verdictClass = claim.verdict.toLowerCase().replace(' ', '-')
  const confidence = claim.confidence || 0
  const confLevel = confidence >= 70 ? 'high' : confidence >= 40 ? 'medium' : 'low'

  return (
    <div className={`claim-card verdict-${verdictClass}`} id={`claim-${index}`}>
      <div className="claim-top">
        <p className="claim-text">{claim.claim}</p>
        <span className={`verdict-badge ${verdictClass}`}>{claim.verdict}</span>
      </div>

      <div className="claim-meta">
        <span className="category-tag">{claim.category}</span>
        <div className="confidence-bar-container">
          <div className="confidence-track">
            <div
              className={`confidence-fill ${confLevel}`}
              style={{ width: `${confidence}%` }}
            />
          </div>
          <span className="confidence-value">{confidence}%</span>
        </div>
      </div>

      {claim.explanation && (
        <p className="claim-explanation">{claim.explanation}</p>
      )}

      {claim.sources && claim.sources.length > 0 && (
        <div className="claim-sources">
          <span className="source-label">Sources</span>
          {claim.sources.map((s, i) => (
            <a
              key={i}
              href={s.url}
              target="_blank"
              rel="noopener noreferrer"
              className="source-link"
            >
              <span className="source-dot" />
              <ExternalLink size={12} />
              {s.title || s.url}
            </a>
          ))}
        </div>
      )}
    </div>
  )
}
