import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { FileText, LoaderCircle, RefreshCw, Search } from 'lucide-react'
import {
  ApiError,
  getAnalysisReport,
  getResearchReports,
  getSavedResearchReport,
  type AnalysisReportResponse,
  type ResearchReportHistoryItem,
  type StoredResearchReport,
} from '../services/api.ts'

function displayDate(value: string | null): string {
  if (!value) return 'Date unavailable'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString()
}

function fixtureFlag(report: StoredResearchReport): boolean {
  return Boolean(report.is_test_fixture || report.report.is_test_fixture)
}

export function ResearchReports() {
  const [items, setItems] = useState<ResearchReportHistoryItem[]>([])
  const [loadingList, setLoadingList] = useState(true)
  const [listError, setListError] = useState<ApiError | null>(null)
  const [hasMore, setHasMore] = useState(false)
  const [loadingMore, setLoadingMore] = useState(false)
  const [selectedId, setSelectedId] = useState('')
  const [selectedReport, setSelectedReport] = useState<StoredResearchReport | null>(null)
  const [loadingDetail, setLoadingDetail] = useState(false)
  const [detailError, setDetailError] = useState<ApiError | null>(null)
  const [analysisId, setAnalysisId] = useState('')
  const [analysisReport, setAnalysisReport] = useState<AnalysisReportResponse | null>(null)
  const [analysisError, setAnalysisError] = useState<ApiError | null>(null)
  const [analysisLoading, setAnalysisLoading] = useState(false)

  const loadHistory = useCallback(async () => {
    setLoadingList(true)
    setListError(null)
    try {
      const response = await getResearchReports()
      setItems(response.items)
      setHasMore(response.items.length === response.limit)
    } catch (cause) {
      setListError(cause instanceof ApiError ? cause : new ApiError('Could not load research-report history.', 'request_failed', 0))
    } finally { setLoadingList(false) }
  }, [])

  useEffect(() => {
    let active = true
    getResearchReports()
      .then((response) => {
        if (!active) return
        setItems(response.items)
        setHasMore(response.items.length === response.limit)
      })
      .catch((cause: unknown) => {
        if (active) setListError(cause instanceof ApiError ? cause : new ApiError('Could not load research-report history.', 'request_failed', 0))
      })
      .finally(() => { if (active) setLoadingList(false) })
    return () => { active = false }
  }, [])

  async function loadMore() {
    setLoadingMore(true)
    setListError(null)
    try {
      const response = await getResearchReports(25, items.length)
      setItems((current) => [...current, ...response.items])
      setHasMore(response.items.length === response.limit)
    } catch (cause) {
      setListError(cause instanceof ApiError ? cause : new ApiError('Could not load more research reports.', 'request_failed', 0))
    } finally { setLoadingMore(false) }
  }

  async function selectReport(reportId: string) {
    setSelectedId(reportId)
    setSelectedReport(null)
    setDetailError(null)
    setLoadingDetail(true)
    try { setSelectedReport(await getSavedResearchReport(reportId)) }
    catch (cause) { setDetailError(cause instanceof ApiError ? cause : new ApiError('Could not load this research report.', 'request_failed', 0)) }
    finally { setLoadingDetail(false) }
  }

  async function lookupAnalysis(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setAnalysisLoading(true)
    setAnalysisError(null)
    setAnalysisReport(null)
    try { setAnalysisReport(await getAnalysisReport(analysisId)) }
    catch (cause) { setAnalysisError(cause instanceof ApiError ? cause : new ApiError('The analysis-report lookup failed.', 'request_failed', 0)) }
    finally { setAnalysisLoading(false) }
  }

  const detail = selectedReport?.report
  const validation = selectedReport?.citation_validation
  const analysisFixture = Boolean(analysisReport?.report?.is_test_fixture || analysisReport?.report?.prediction_information?.is_test_fixture)

  return <div className="integration-page research-history-page">
    <section className="panel result-panel">
      <div className="panel-heading">
        <div><div className="panel-kicker">SAVED RAG RESEARCH</div><h3>Research report history</h3><p>Standalone evidence-grounded reports saved from the GPT + RAG Assistant.</p></div>
        <button className="secondary-button" type="button" onClick={() => void loadHistory()} disabled={loadingList}><RefreshCw size={14} className={loadingList ? 'spin' : ''} /> Refresh</button>
      </div>
      {loadingList ? <div className="empty-state"><LoaderCircle className="spin" /><span>Loading saved research reports.</span></div>
        : listError ? <div className="api-alert error result-error" role="alert"><strong>{listError.code}</strong><span>{listError.message}</span>{listError.status > 0 && <small>HTTP {listError.status}</small>}</div>
        : items.length === 0 ? <div className="empty-state"><FileText size={19} /><span>No saved RAG research reports yet. Submit a question through the GPT + RAG Assistant to create one.</span></div>
        : <div className="research-history-layout">
          <div className="research-history-list" aria-label="Saved research reports">
            {items.map((item) => <button className={`research-history-item ${selectedId === item.report_id ? 'selected' : ''}`} key={item.report_id} type="button" onClick={() => void selectReport(item.report_id)}>
              <span className="research-history-title">{item.query}</span>
              <span>{item.cancer_type || 'Indication not specified'} · {displayDate(item.created_at)}</span>
              <span>{item.source_count} sources · {item.provider || 'provider unavailable'} / {item.model || 'model unavailable'}</span>
              <span className={item.is_test_fixture ? 'fixture-status' : 'real-status'}>{item.is_test_fixture ? 'TEST FIXTURE' : 'RAG REPORT'}</span>
            </button>)}
            {hasMore && <button className="secondary-button history-load-more" type="button" disabled={loadingMore} onClick={() => void loadMore()}>{loadingMore && <LoaderCircle className="spin" size={14} />}{loadingMore ? 'Loading…' : 'Load more reports'}</button>}
          </div>
          <div className="research-history-detail" aria-live="polite">
            {loadingDetail ? <div className="empty-state"><LoaderCircle className="spin" /><span>Loading selected report.</span></div>
              : detailError ? <div className="api-alert error result-error" role="alert"><strong>{detailError.code}</strong><span>{detailError.message}</span></div>
              : selectedReport && detail ? <div className="result-content">
                {fixtureFlag(selectedReport) && <div className="api-alert fixture" role="status"><strong>TEST FIXTURE</strong><span>This stored report is fixture output, not real scientific evidence or a model prediction.</span></div>}
                <div className="form-context"><span>Research report ID</span><strong>{selectedReport.report_id}</strong></div>
                <div className="form-context"><span>Saved</span><strong>{displayDate(selectedReport.created_at)}</strong></div>
                <div className="form-context"><span>Indication</span><strong>{selectedReport.cancer_type || 'Not specified'}</strong></div>
                <div className="prediction-meta"><span>Provider: {selectedReport.provider || 'not reported'}</span><span>Model: {selectedReport.model || 'not reported'}</span><span>Sources: {selectedReport.supporting_sources.length}</span></div>
                <div className="report-summary"><strong>Question</strong><p>{selectedReport.query}</p></div>
                <div className="report-summary"><strong>Final summary</strong><p>{detail.final_summary}</p></div>
                {detail.evidence_summary && <div className="report-summary"><strong>Evidence summary</strong><p>{detail.evidence_summary}</p></div>}
                {detail.biological_rationale && <div className="report-summary"><strong>Biological rationale · interpretation</strong><p>{detail.biological_rationale}</p></div>}
                {detail.cancer_relevance && <div className="report-summary"><strong>Cancer relevance</strong><p>{detail.cancer_relevance}</p></div>}
                {detail.mechanism && <div className="report-summary"><strong>Mechanism</strong><p>{detail.mechanism}</p></div>}
                {detail.ml_prediction_interpretation && <div className="report-summary"><strong>ML prediction interpretation</strong><p>{detail.ml_prediction_interpretation}</p></div>}
                {detail.prediction_information && <div className="report-summary"><strong>ML prediction information</strong><pre>{JSON.stringify(detail.prediction_information, null, 2)}</pre></div>}
                <div className="report-summary"><strong>Sources</strong>
                  {selectedReport.supporting_sources.length ? <div className="research-sources">{selectedReport.supporting_sources.map((source, index) => <article className="research-source" key={`${source.source_id ?? source.source_title}-${index}`}><strong>{source.source_title}</strong><span>{source.source_type}{source.source_id ? ` · ${source.source_id}` : ''}</span><p>{source.snippet}</p>{source.source_url?.startsWith('https://') || source.source_url?.startsWith('http://') ? <a href={source.source_url} target="_blank" rel="noreferrer">Open source</a> : null}</article>)}</div> : <p>No sources were returned for this report.</p>}
                </div>
                <div className="report-summary"><strong>Citation validation{typeof validation?.status === 'string' ? ` · ${validation.status}` : ''}</strong><pre>{JSON.stringify(validation ?? detail.generation_metadata.validation ?? {}, null, 2)}</pre></div>
                <div className="report-summary"><strong>Claims and citations</strong>{detail.claims_and_citations.length ? <div className="research-claims">{detail.claims_and_citations.map((claim, index) => <article className="research-claim" key={claim.claim_id ?? index}><span className="claim-kind">{claim.nature ?? 'claim'}{claim.support_status ? ` · ${claim.support_status}` : ''}</span><p>{claim.claim}</p><small>{claim.source_ids?.length ? `Source IDs: ${claim.source_ids.join(', ')}` : 'No linked source IDs supplied.'}</small>{claim.support_detail && <small>{claim.support_detail}</small>}</article>)}</div> : <p>No structured claims returned.</p>}</div>
                {!!detail.limitations.length && <div className="report-summary"><strong>Limitations</strong><ul>{detail.limitations.map((limitation, index) => <li key={index}>{limitation}</li>)}</ul></div>}
                <details className="report-summary"><summary>Full structured report and generation metadata</summary><pre>{JSON.stringify(detail, null, 2)}</pre></details>
              </div> : <div className="empty-state"><FileText size={19} /><span>Select a saved research report to inspect its full content.</span></div>}
          </div>
        </div>}
    </section>

    <section className="panel integration-form-panel analysis-report-lookup">
      <div className="panel-kicker">SEPARATE WORKFLOW</div><h2>ML analysis reports</h2>
      <p className="integration-description">These reports belong to a persisted ML analysis and are retrieved by `analysis_id`. They are separate from the standalone RAG research reports listed above.</p>
      <form className="integration-form report-lookup-form" onSubmit={lookupAnalysis}>
        <label className="full-width"><span>Analysis ID</span><input required value={analysisId} onChange={(event) => setAnalysisId(event.target.value)} placeholder="Paste an analysis_id" /></label>
        <button className="primary-button submit-button" type="submit" disabled={analysisLoading}>{analysisLoading ? <LoaderCircle className="spin" size={16} /> : <Search size={16} />}{analysisLoading ? 'Looking up…' : 'Retrieve ML analysis'}</button>
      </form>
      {analysisError && <div className="api-alert error result-error" role="alert"><strong>{analysisError.code}</strong><span>{analysisError.message}</span></div>}
      {analysisReport && <div className="report-summary analysis-report-result"><strong>Persisted ML analysis report</strong><p>Analysis {analysisReport.analysis_id} · {analysisReport.status}</p>{analysisFixture && <span className="fixture-status">TEST FIXTURE</span>}{analysisReport.report ? <p>{analysisReport.report.summary ?? 'No summary stored.'}</p> : <p>No structured ML analysis report is stored for this analysis.</p>}</div>}
    </section>
  </div>
}
