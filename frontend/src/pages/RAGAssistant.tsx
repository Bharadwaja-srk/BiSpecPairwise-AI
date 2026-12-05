import { useState, type FormEvent } from 'react'
import { LoaderCircle, Search } from 'lucide-react'
import { ApiError, researchQuery, type Indication, type ResearchResponse } from '../services/api.ts'
import { CitationChallenge } from '../components/CitationChallenge.tsx'
import { ResearchReportDisplay } from '../components/ResearchReportDisplay.tsx'
import { reviewEvidenceFixture } from '../services/reviewEvidenceFixture.ts'

interface Props { indication: Indication }

export function RAGAssistant({ indication }: Props) {
  const [query, setQuery] = useState('')
  const [target1, setTarget1] = useState('')
  const [target2, setTarget2] = useState('')
  const [topK, setTopK] = useState(5)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)
  const [report, setReport] = useState<ResearchResponse | null>(null)
  const [formError, setFormError] = useState('')

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setFormError('')
    setReport(null)
    if (Boolean(target1.trim()) !== Boolean(target2.trim())) {
      setFormError('Enter both targets or leave both blank.')
      return
    }
    setLoading(true)
    try {
      const result = await researchQuery({
        query: query.trim(), cancer_type: indication, top_k: topK,
        ...(target1.trim() && target2.trim() ? { target1: target1.trim(), target2: target2.trim() } : {}),
      })
      setReport(result)
    } catch (cause) {
      setError(cause instanceof ApiError ? cause : new ApiError('The research request failed unexpectedly.', 'request_failed', 0))
    } finally { setLoading(false) }
  }

  const metadata = report?.generation_metadata ?? {}
  const fixture = Boolean(report?.is_test_fixture || metadata.is_test_fixture || metadata.status === 'mock' || report?.provider === 'mock')

  return <div className="integration-page">
    <section className="panel integration-form-panel">
      <div className="panel-kicker">EVIDENCE-GROUNDED RESEARCH</div>
      <h2>Ask the RAG research assistant</h2>
      <p className="integration-description">Submit a biomedical question to the configured retrieval and language-model workflow. The selected indication is sent with every request.</p>
      <form className="integration-form" onSubmit={submit}>
        <label className="full-width"><span>Research question</span><textarea required minLength={3} maxLength={2000} value={query} onChange={(event) => setQuery(event.target.value)} placeholder="What evidence is available for this target pair in this indication?" /></label>
        <label><span>Target 1 <small>(optional)</small></span><input value={target1} maxLength={50} onChange={(event) => setTarget1(event.target.value)} /></label>
        <label><span>Target 2 <small>(optional)</small></span><input value={target2} maxLength={50} onChange={(event) => setTarget2(event.target.value)} /></label>
        <label><span>Sources to retrieve</span><input type="number" min={1} max={20} value={topK} onChange={(event) => setTopK(Number(event.target.value))} /></label>
        <div className="form-context"><span>Selected indication</span><strong>{indication}</strong></div>
        <button className="primary-button submit-button" type="submit" disabled={loading}>{loading ? <LoaderCircle className="spin" size={16} /> : <Search size={16} />}{loading ? 'Researching…' : 'Generate research report'}</button>
      </form>
      {formError && <div className="api-alert error result-error" role="alert"><strong>invalid_request</strong><span>{formError}</span></div>}
    </section>

    <CitationChallenge />
    <details className="panel citation-challenge">
      <summary>Explore a synthetic evidence report</summary>
      <ResearchReportDisplay report={reviewEvidenceFixture} />
    </details>

    <section className="panel result-panel" aria-live="polite">
      <div className="panel-heading"><div><div className="panel-kicker">RESEARCH RESPONSE</div><h3>Retrieved evidence and interpretation</h3></div>{loading && <span className="inline-loading"><LoaderCircle className="spin" size={15} /> Waiting for RAG and LLM</span>}</div>
      {loading ? <div className="empty-state"><LoaderCircle className="spin" /><span>The configured research service is processing this question.</span></div>
        : error ? <div className="api-alert error result-error" role="alert"><strong>{error.code}</strong><span>{error.message}</span>{error.status > 0 && <small>HTTP {error.status}</small>}</div>
        : report ? <>
          <ResearchReportDisplay report={report} isFixture={fixture} savedAt={report.persistence === 'persisted' ? displayReportDate(report.created_at) : 'Persistence not confirmed'} />
          <p className="result-footnote">This is a standalone RAG research report. It is stored separately from ML analysis reports.</p>
        </>
        : <div className="empty-state"><Search size={19} /><span>Submit a question to retrieve evidence and a structured interpretation.</span></div>}
    </section>
  </div>
}

function displayReportDate(value: string): string {
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? 'Saved' : `Saved ${date.toLocaleString()}`
}
