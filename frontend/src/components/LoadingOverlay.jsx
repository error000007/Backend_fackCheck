export default function LoadingOverlay({ step }) {
  const steps = [
    'Extracting text from PDF...',
    'Identifying factual claims with AI...',
    'Verifying claims against live web data...',
  ]

  return (
    <div className="loading-overlay" id="loading-overlay">
      <div className="loading-card">
        <div className="loading-spinner" />
        <h3>Analyzing Document</h3>
        <p>This may take 30-60 seconds depending on claims found.</p>
        <div className="loading-steps">
          {steps.map((text, i) => (
            <div
              key={i}
              className={`loading-step ${i < step ? 'done' : i === step ? 'active' : ''}`}
            >
              <span className="step-dot" />
              {text}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
