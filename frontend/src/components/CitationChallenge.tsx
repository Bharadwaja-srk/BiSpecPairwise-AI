import { useState, type FormEvent } from 'react'
import { checkCitationChallenge } from '../services/api.ts'

const originalQuote = 'The sample dashboard showed twelve completed tasks on Monday.'

export function CitationChallenge() {
  const [quote, setQuote] = useState(originalQuote)
  const [result, setResult] = useState<Awaited<ReturnType<typeof checkCitationChallenge>> | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setResult(null)
    setError('')
    setLoading(true)
    try {
      setResult(await checkCitationChallenge(quote))
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not run the quote check.')
    } finally {
      setLoading(false)
    }
  }

  return <details className="panel citation-challenge">
    <summary>Try the citation validator</summary>
    <p>Synthetic example · Checks whether the quote appears in the passage.</p>
    <blockquote>{result?.passage ?? originalQuote}</blockquote>
    <form className="integration-form" onSubmit={submit}>
      <label className="full-width">Quote to check
        <textarea maxLength={300} disabled={loading} value={quote} onChange={(event) => {
          setQuote(event.target.value)
          setResult(null)
          setError('')
        }} />
      </label>
      <button className="primary-button" type="submit" disabled={loading}>{loading ? 'Checking…' : 'Check quote'}</button>
    </form>
    {error && <p role="alert">{error}</p>}
    {result && <p role="status">
      <strong>{result.status === 'verified' ? 'Quote found' : result.status === 'quote_missing' ? 'Quote too short or missing' : 'Quote mismatch'}</strong>
      {result.detail && <> · {result.detail}</>}
    </p>}
  </details>
}
