import { BookOpen, ExternalLink } from 'lucide-react'
import { buildResearchReportDisplay, type ResearchReportData } from '../services/researchReportDisplay.ts'

function safeHttpUrl(value?: string | null): string | null {
  if (!value) return null
  try {
    const url = new URL(value)
    return url.protocol === 'https:' || url.protocol === 'http:' ? url.toString() : null
  } catch { return null }
}

export function ResearchReportDisplay({
  report,
  isFixture = false,
  citationValidation,
  savedAt,
}: {
  report: ResearchReportData
  isFixture?: boolean
  citationValidation?: Record<string, unknown> | null
  savedAt?: string | null
}) {
  const view = buildResearchReportDisplay(report, citationValidation)
  const fixture = isFixture || report.is_test_fixture
  const safeFullReport = view.hasMlPrediction
    ? report
    : { ...report, ml_prediction_interpretation: null, prediction_information: null }

  return <div className="result-content research-report-display">
    {fixture && <div className="api-alert fixture" role="status"><strong>TEST FIXTURE</strong><span>This is fixture output, not scientific evidence or a genuine ML result.</span></div>}
    <div className="research-report-overview">
      <div className="form-context"><span>Research question</span><strong>{view.query}</strong></div>
      <div className="form-context"><span>Indication</span><strong>{view.indication}</strong></div>
      {view.targetPair && <div className="form-context"><span>Target pair</span><strong>{view.targetPair.target1} + {view.targetPair.target2}</strong></div>}
      <div className="form-context"><span>Report ID</span><strong>{report.report_id}</strong></div>
      {savedAt !== undefined && <div className="form-context"><span>Saved</span><strong>{savedAt || 'Date unavailable'}</strong></div>}
    </div>
    <div className="prediction-meta"><span>Provider: {view.provider}</span><span>Model: {view.model}</span><span>Supporting sources: {view.sourceCount}</span></div>

    {view.sections.map((section) => <section className="report-summary" key={section.id}>
      <strong>{section.title}</strong><p>{section.content}</p>
    </section>)}

    {!!view.limitations.length && <section className="report-summary"><strong>Limitations</strong><ul>{view.limitations.map((item, index) => <li key={`${index}-${item}`}>{item}</li>)}</ul></section>}

    <section className="report-summary">
      <strong><BookOpen size={14} /> Supporting sources</strong>
      {view.sources.length ? <div className="research-sources">{view.sources.map((source, index) => {
        const href = safeHttpUrl(source.source_url)
        return <article className="research-source" key={`${source.source_id ?? source.source_title}-${index}`}>
          <strong>{source.source_title}</strong>
          <span>{source.source_type ?? 'Source'}{source.source_id ? ` · ${source.source_id}` : ''}{source.publication_date ? ` · ${source.publication_date}` : ''}</span>
          <p>{source.snippet}</p>
          {href && <a href={href} target="_blank" rel="noreferrer">Open source <ExternalLink size={12} /></a>}
        </article>
      })}</div> : <p>No supporting sources were returned for this report.</p>}
    </section>

    <section className="report-summary">
      <strong>Claims and citations</strong>
      {view.claims.length ? <div className="research-claims">{view.claims.map((claim, index) => <article className="research-claim" key={claim.claim_id ?? index}>
        <span className={`claim-kind claim-kind-${claim.validation_state}`}>{claim.validation_label}</span>
        {claim.section && <small>Section: {claim.section}</small>}
        <p>{claim.claim}</p>
        {claim.source_ids?.length ? <small>Source IDs: {claim.source_ids.join(', ')}</small> : <small>No linked source IDs supplied.</small>}
        {claim.quotes?.map((quote, quoteIndex) => quote.quote ? <blockquote key={`${quote.source_id}-${quoteIndex}`}><small>Quote from {quote.source_id}</small><span>{quote.quote}</span></blockquote> : null)}
        {claim.support_detail && <small>{claim.support_detail}</small>}
      </article>)}</div> : <p>No structured claims were returned.</p>}
    </section>

    <section className="report-summary citation-validation">
      <strong>Citation validation · {view.citationStatus}</strong>
      {view.citationWarning && <div className="api-alert error citation-warning" role="alert">
        <strong>Citation warnings</strong>
        <ul>{view.citationWarningDetails.map((message, index) => <li key={`${index}-${message}`}>{message}</li>)}</ul>
      </div>}
      <details>
        <summary>Validation details</summary>
        <pre>{JSON.stringify(view.citationValidation ?? {}, null, 2)}</pre>
      </details>
    </section>

    {view.hasMlPrediction && <section className="report-summary">
      <strong>ML prediction interpretation</strong>
      <p>{view.mlPredictionInterpretation}</p>
      <details><summary>Prediction information</summary><pre>{JSON.stringify(view.predictionInformation, null, 2)}</pre></details>
    </section>}

    <details className="report-summary"><summary>Full structured report</summary><pre>{JSON.stringify(safeFullReport, null, 2)}</pre></details>
  </div>
}
