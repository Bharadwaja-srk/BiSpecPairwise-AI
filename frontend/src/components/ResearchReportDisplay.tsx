import { useId } from 'react'
import { BookOpen, ExternalLink } from 'lucide-react'
import { buildResearchReportDisplay, type ResearchReportData } from '../services/researchReportDisplay.ts'

function safeHttpUrl(value?: string | null): string | null {
  if (!value) return null
  try {
    const url = new URL(value)
    return url.protocol === 'https:' || url.protocol === 'http:' ? url.toString() : null
  } catch { return null }
}

function evidenceTypeLabel(source: { evidence_types?: string[]; evidence_type?: string }): string {
  const types = source.evidence_types?.length ? source.evidence_types : [source.evidence_type ?? 'not assessed (legacy)']
  return types.map((value) => value.replaceAll('_', ' ')).join(', ')
}

function relevanceLabel(value?: string | null): string {
  return value ? value : 'not assessed (legacy)'
}

export function ResearchReportDisplay({
  report,
  isFixture = false,
  citationValidation,
  savedAt,
  indicationConsistency,
}: {
  report: ResearchReportData
  isFixture?: boolean
  citationValidation?: Record<string, unknown> | null
  savedAt?: string | null
  indicationConsistency?: { status: 'consistent' | 'mismatch' | 'unknown'; requested?: string | null; stored?: string | null; report?: string | null; query_mentions?: string[] }
}) {
  const reportAnchor = useId()
  const view = buildResearchReportDisplay(report, citationValidation)
  const sourceLinks = new Map<string, string[]>()
  const sourceAnchor = (index: number) => `${reportAnchor}-source-${index}`
  view.sources.forEach((source, index) => {
    const ids = new Set([source.source_id, source.chunk_id ? `chunk:${source.chunk_id}` : null])
    for (const id of ids) {
      if (id) sourceLinks.set(id, [...(sourceLinks.get(id) ?? []), sourceAnchor(index)])
    }
  })
  const identifiedSources = view.sources.filter((source) => source.source_id && !source.source_id.startsWith('chunk:'))
  const distinctSourceCount = new Set(identifiedSources.map((source) => source.source_id)).size
  const unidentifiedPassages = view.sourceCount - identifiedSources.length
  const coverage = [
    { title: 'Selected indication', matches: view.sources.map((source) => source.indication_relevance === 'direct') },
    { title: 'Target pair together', matches: view.sources.map((source) => source.target_pair_relevance === 'direct') },
    { title: 'Indication and pair in one passage', matches: view.sources.map((source) =>
      source.indication_relevance === 'direct' && source.target_pair_relevance === 'direct',
    ) },
  ]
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
    {indicationConsistency?.status === 'mismatch' && <div className="api-alert error" role="alert">
      <strong>Indication mismatch</strong>
      <span>Stored indication, report indication, and/or explicit indication in the saved query do not agree. Treat cancer-specific relevance as unresolved.</span>
    </div>}
    {indicationConsistency?.status === 'unknown' && <div className="api-alert" role="status">
      <strong>Request indication unavailable</strong>
      <span>This legacy report does not preserve the requested indication, so consistency with the original request cannot be verified.</span>
    </div>}
    <div className="prediction-meta"><span>Provider: {view.provider}</span><span>Model: {view.model}</span><span>{view.sourceCount} {view.sourceCount === 1 ? 'passage' : 'passages'} · {distinctSourceCount} distinct {distinctSourceCount === 1 ? 'source ID' : 'source IDs'}{unidentifiedPassages > 0 && ` · ${unidentifiedPassages} without a source ID`}</span></div>

    <nav className="report-jump-links" aria-label="Jump within report">
      <a href={`#${reportAnchor}-claims`}>Claims ({view.claims.length})</a>
      <a href={`#${reportAnchor}-sources`}>Passages ({view.sourceCount})</a>
      <a href={`#${reportAnchor}-validation`}>Citation validation</a>
    </nav>

    <section className="report-summary evidence-coverage" aria-label="Evidence coverage">
      <strong>Evidence coverage</strong>
      {view.sourceCount === 0 ? <p>No passages were retrieved to assess.</p> : <>
        <p>Direct matches among retrieved passages. Each passage can count in more than one row.</p>
        {coverage.map(({ title, matches }) => {
          const passages = view.sources.flatMap((source, index) => matches[index] ? [{ source, index }] : [])
          return passages.length ? <details key={title}>
            <summary>{title} · {passages.length} of {view.sourceCount}</summary>
            <ul>{passages.map(({ source, index }) =>
              <li key={index}><a href={`#${sourceAnchor(index)}`}>{source.source_title} · Passage {index + 1}</a></li>,
            )}</ul>
          </details> : <div className="coverage-gap" key={title}>{title} · No direct match in this report</div>
        })}
        <p>Individual-target and outcome coverage are unassessed.</p>
      </>}
    </section>

    {view.sections.map((section) => <section className="report-summary" key={section.id}>
      <strong>{section.title}</strong><p>{section.content}</p>
    </section>)}

    {!!view.limitations.length && <section className="report-summary"><strong>Limitations</strong><ul>{view.limitations.map((item, index) => <li key={`${index}-${item}`}>{item}</li>)}</ul></section>}

    <section className="report-summary" id={`${reportAnchor}-sources`}>
      <strong><BookOpen size={14} /> Supporting sources</strong>
      {view.sources.length ? <div className="research-sources">{view.sources.map((source, index) => {
        const href = safeHttpUrl(source.source_url)
        return <article className="research-source" id={sourceAnchor(index)} key={`${source.source_id ?? source.source_title}-${index}`}>
          <strong>{source.source_title}</strong>
          <span>{source.source_type ?? 'Source'}{source.source_id ? ` · ${source.source_id}` : ''}{source.publication_date ? ` · ${source.publication_date}` : ''}</span>
          <div className="evidence-assessments" aria-label="Source relevance assessment">
            <span>Indication: {relevanceLabel(source.indication_relevance)}</span>
            <span>Target pair: {relevanceLabel(source.target_pair_relevance)}</span>
            <span>Directness: {relevanceLabel(source.evidence_directness ?? source.evidence_scope)}</span>
            <span>Evidence type: {evidenceTypeLabel(source)}</span>
            {source.trial_status_freshness === 'stale' && <span>Registry status historical · as of {source.trial_status_as_of ?? 'date unavailable'}</span>}
            {source.trial_status_freshness === 'unavailable' && <span>Registry status currency unavailable</span>}
          </div>
          <p>{source.snippet}</p>
          {href && <a href={href} target="_blank" rel="noreferrer">Open source <ExternalLink size={12} /></a>}
        </article>
      })}</div> : <p>No supporting sources were returned for this report.</p>}
    </section>

    <section className="report-summary" id={`${reportAnchor}-claims`}>
      <strong>Claims and citations</strong>
      {view.claims.length ? <div className="research-claims">{view.claims.map((claim, index) => <article className="research-claim" key={claim.claim_id ?? index}>
        <span className={`claim-kind claim-kind-${claim.validation_state}`}>{claim.validation_label}</span>
        <div className="evidence-assessments" aria-label="Claim relevance assessment">
          <span>Indication: {relevanceLabel(claim.indication_relevance)}</span>
          <span>Target pair: {relevanceLabel(claim.target_pair_relevance)}</span>
          <span>Directness: {relevanceLabel(claim.evidence_directness ?? claim.evidence_scope)}</span>
          <span>Evidence type: {evidenceTypeLabel(claim)}</span>
        </div>
        {claim.section && <small>Section: {claim.section}</small>}
        <p>{claim.claim}</p>
        {claim.source_ids?.length ? (
          <ul className="claim-source-links" aria-label="Cited sources">
            {[...new Set(claim.source_ids)].map((id) => {
              const anchors = sourceLinks.get(id)
              return <li key={id}>
                {anchors?.length === 1 ? <a href={`#${anchors[0]}`}>{id}</a> : <span>{id}</span>}
                {anchors && anchors.length > 1 && anchors.map((anchor, index) =>
                  <a key={anchor} href={`#${anchor}`} aria-label={`${id}, passage ${index + 1}`}>Passage {index + 1}</a>,
                )}
                {!anchors && <small> · Source unavailable in this report</small>}
              </li>
            })}
          </ul>
        ) : <small>No linked source IDs supplied.</small>}
        {claim.quotes?.map((quote, quoteIndex) => quote.quote ? <blockquote key={`${quote.source_id}-${quoteIndex}`}><small>Quote from {quote.source_id}</small><span>{quote.quote}</span></blockquote> : null)}
        {claim.support_detail && <small>{claim.support_detail}</small>}
      </article>)}</div> : <p>No structured claims were returned.</p>}
    </section>

    <section className="report-summary citation-validation" id={`${reportAnchor}-validation`}>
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
