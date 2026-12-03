import { useState, type FormEvent } from 'react'
import { BookOpen, ExternalLink, LoaderCircle, Search } from 'lucide-react'
import { ApiError, researchQuery, type Indication, type ResearchResponse } from '../services/api.ts'

interface Props { indication: Indication }

function safeHttpUrl(value?: string | null): string | null {
  if (!value) return null
  try {
    const url = new URL(value)
    return url.protocol === 'https:' || url.protocol === 'http:' ? url.toString() : null
  } catch { return null }
}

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
  const citationValidation = metadata.validation && typeof metadata.validation === 'object'
    ? metadata.validation as Record<string, unknown>
    : null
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

    <section className="panel result-panel" aria-live="polite">
      <div className="panel-heading"><div><div className="panel-kicker">RESEARCH RESPONSE</div><h3>Retrieved evidence and interpretation</h3></div>{loading && <span className="inline-loading"><LoaderCircle className="spin" size={15} /> Waiting for RAG and LLM</span>}</div>
      {loading ? <div className="empty-state"><LoaderCircle className="spin" /><span>The configured research service is processing this question.</span></div>
        : error ? <div className="api-alert error result-error" role="alert"><strong>{error.code}</strong><span>{error.message}</span>{error.status > 0 && <small>HTTP {error.status}</small>}</div>
        : report ? <div className="result-content">
          {fixture && <div className="api-alert fixture" role="status"><strong>TEST FIXTURE</strong><span>This response is mock/test output and is not biomedical evidence.</span></div>}
          <div className="report-summary"><strong>Research summary</strong><p>{report.final_summary}</p></div>
          <div className="form-context"><span>Saved research report</span><strong>{report.persistence === 'persisted' ? displayReportDate(report.created_at) : 'Persistence not confirmed'}</strong></div>
          <div className="form-context"><span>Report ID</span><strong>{report.report_id}</strong></div>
          <div className="prediction-meta"><span>Provider: {report.provider ?? (typeof metadata.provider === 'string' ? metadata.provider : 'not reported')}</span><span>Model: {report.model ?? (typeof metadata.model === 'string' ? metadata.model : 'not reported')}</span><span>Retrieved sources: {report.supporting_sources.length}</span></div>
          {citationValidation && <div className="report-summary"><strong>Citation validation · {typeof citationValidation.status === 'string' ? citationValidation.status : 'status not reported'}</strong><pre>{JSON.stringify(citationValidation, null, 2)}</pre></div>}
          {report.prediction_information && <div className="report-summary"><strong>ML prediction information</strong><p>{String(report.prediction_information.is_test_fixture ? 'Test fixture' : report.prediction_information.available === false ? 'Unavailable' : 'Backend supplied prediction snapshot; see metadata below.')}</p><pre>{JSON.stringify(report.prediction_information, null, 2)}</pre></div>}
          {report.evidence_summary && <div className="report-summary"><strong>Evidence summary</strong><p>{report.evidence_summary}</p></div>}
          <div className="report-summary"><strong><BookOpen size={14} /> Supporting sources</strong>
            {report.supporting_sources.length ? <div className="research-sources">{report.supporting_sources.map((source, index) => {
              const href = safeHttpUrl(source.source_url)
              return <article className="research-source" key={`${source.source_id ?? source.source_title}-${index}`}>
                <strong>{source.source_title}</strong><span>{source.source_type}{source.source_id ? ` · ${source.source_id}` : ''}{typeof source.relevance_score === 'number' ? ` · relevance ${source.relevance_score.toFixed(2)}` : ''}</span><p>{source.snippet}</p>
                {href && <a href={href} target="_blank" rel="noreferrer">Open source <ExternalLink size={12} /></a>}
              </article>
            })}</div> : <p>No supporting sources were returned for this response.</p>}
          </div>
          <div className="report-summary"><strong>Claims and citation validation</strong>
            {report.claims_and_citations.length ? <div className="research-claims">{report.claims_and_citations.map((claim, index) => <article className="research-claim" key={claim.claim_id ?? index}><span className="claim-kind">{claim.nature ?? 'claim'}{claim.support_status ? ` · ${claim.support_status}` : ''}</span><p>{claim.claim}</p>{claim.source_ids?.length ? <small>Source IDs: {claim.source_ids.join(', ')}</small> : <small>No linked source IDs supplied.</small>}{claim.support_detail && <small>{claim.support_detail}</small>}</article>)}</div> : <p>No structured claims were returned.</p>}
          </div>
          {report.biological_rationale && <div className="report-summary"><strong>Biological rationale · interpretation</strong><p>{report.biological_rationale}</p></div>}
          {report.ml_prediction_interpretation && <div className="report-summary"><strong>ML interpretation</strong><p>{report.ml_prediction_interpretation}</p></div>}
          {!!report.limitations.length && <div className="report-summary"><strong>Limitations</strong><ul>{report.limitations.map((item, index) => <li key={index}>{item}</li>)}</ul></div>}
          <details className="report-summary"><summary>Generation and validation metadata</summary><pre>{JSON.stringify(metadata, null, 2)}</pre></details>
          <p className="result-footnote">This is a standalone RAG research report. It is stored separately from ML analysis reports.</p>
        </div>
        : <div className="empty-state"><Search size={19} /><span>Submit a question to retrieve evidence and a structured interpretation.</span></div>}
    </section>
  </div>
}

function displayReportDate(value: string): string {
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? 'Saved' : `Saved ${date.toLocaleString()}`
}
