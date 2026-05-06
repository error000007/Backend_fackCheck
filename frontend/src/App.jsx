import { useState } from 'react'
import Header from './components/Header'
import UploadZone from './components/UploadZone'
import SummaryStats from './components/SummaryStats'
import ResultsPanel from './components/ResultsPanel'
import LoadingOverlay from './components/LoadingOverlay'
import ErrorBanner from './components/ErrorBanner'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function App() {
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [loadingStep, setLoadingStep] = useState(0)

  const handleUpload = async (file) => {
    setLoading(true)
    setError(null)
    setResults(null)
    setLoadingStep(0)

    const formData = new FormData()
    formData.append('file', file)

    // Simulate step progression
    const stepTimer1 = setTimeout(() => setLoadingStep(1), 2000)
    const stepTimer2 = setTimeout(() => setLoadingStep(2), 6000)

    try {
      const response = await axios.post(`${API_URL}/fact-check`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 120000,
      })
      setResults(response.data)
      setLoadingStep(3)
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Something went wrong.'
      setError(msg)
    } finally {
      clearTimeout(stepTimer1)
      clearTimeout(stepTimer2)
      setLoading(false)
    }
  }

  const handleReset = () => {
    setResults(null)
    setError(null)
    setLoadingStep(0)
  }

  return (
    <div className="app-container">
      <Header />

      {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}

      {loading && <LoadingOverlay step={loadingStep} />}

      {!results ? (
        <UploadZone onUpload={handleUpload} disabled={loading} />
      ) : (
        <>
          <SummaryStats
            summary={results.summary}
            total={results.total_claims}
            filename={results.filename}
            onReset={handleReset}
          />
          <ResultsPanel results={results.results} />
        </>
      )}

      <footer className="footer">
        FactCheck Agent &mdash; AI-Powered Claim Verification &middot; Built with Gemini + Tavily
      </footer>
    </div>
  )
}

export default App
