import { useState, type FormEvent } from 'react'
import { Activity, LoaderCircle, Microscope, Search } from 'lucide-react'
import { IndicationAvailability } from '../components/IndicationAvailability.tsx'
import {
  analyzeTargetPair,
  ApiError,
  isTestFixture,
  type FeatureStoresResponse,
  type Indication,
  type AnalysisResponse,
} from '../services/api.ts'
import { describeMlReadinessError } from '../services/mlReadiness.ts'

interface Props {
  indication: Indication
  onIndicationChange: (indication: Indication) => void
  stores: FeatureStoresResponse | null
  storesLoading: boolean
  storesError: ApiError | null
  onRetry: () => void
}

export function TargetAnalysis({
  indication,
  onIndicationChange,
  stores,
  storesLoading,
  storesError,
  onRetry,
}: Props) {
  const [target1, setTarget1] = useState('CD274')
  const [target2, setTarget2] = useState('CTLA4')
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<AnalysisResponse | null>(null)
  const [error, setError] = useState<ApiError | null>(null)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const response = await analyzeTargetPair({
        target1: target1.trim(),
        target2: target2.trim(),
        cancer_type: indication,
        ...(query.trim() ? { query: query.trim() } : {}),
      })
      setResult(response)
    } catch (cause) {
      setError(cause instanceof ApiError
        ? cause
        : new ApiError('The analysis request failed unexpectedly.', 'request_failed', 0))
    } finally {
      setLoading(false)
    }
  }

  const prediction = result?.prediction
  const fixture = isTestFixture(
    prediction?.model ?? result?.prediction_information?.model,
    Boolean(result?.is_test_fixture || result?.prediction_information?.is_test_fixture),
  )
  const score = prediction?.prediction_score
  const reportSummary = result?.report?.summary
  const readinessMessage = error ? describeMlReadinessError(error, indication, 'analysis') : null

  return (
    <div className="integration-page">
      <IndicationAvailability
        summary={stores}
        loading={storesLoading}
        error={storesError}
        selected={indication}
        onSelect={onIndicationChange}
        onRetry={onRetry}
      />

      <section className="panel integration-form-panel">
        <div className="panel-kicker">ML TARGET ANALYSIS</div>
        <h2>Run readiness-gated ML analysis</h2>
        <p className="integration-description">
          This explicit action requests a model prediction and evidence report. It may be blocked by the selected dataset’s scientific readiness gate. Descriptive measurements are separate under Expression Analysis and do not call ML.
        </p>
        <form className="integration-form" onSubmit={submit}>
          <label>
            <span>Target 1</span>
            <input value={target1} onChange={(event) => setTarget1(event.target.value)} required maxLength={50} />
          </label>
          <label>
            <span>Target 2</span>
            <input value={target2} onChange={(event) => setTarget2(event.target.value)} required maxLength={50} />
          </label>
          <label>
            <span>Research question <small>(optional)</small></span>
            <input value={query} onChange={(event) => setQuery(event.target.value)} maxLength={2000} placeholder="Add a question for the evidence report" />
          </label>
          <div className="form-context">
            <span>Selected indication</span>
            <strong>{indication}</strong>
          </div>
          <button className="primary-button submit-button" type="submit" disabled={loading}>
            {loading ? <LoaderCircle className="spin" size={16} /> : <Search size={16} />}
            {loading ? 'Checking ML readiness…' : 'Run ML analysis'}
          </button>
        </form>
      </section>

      <section className="panel result-panel" aria-live="polite">
        <div className="panel-heading">
          <div>
            <div className="panel-kicker">ANALYSIS RESULT</div>
            <h3>Backend response</h3>
          </div>
          {loading && <span className="inline-loading"><LoaderCircle className="spin" size={15} /> Loading</span>}
        </div>

        {loading ? (
          <div className="empty-state"><LoaderCircle className="spin" /><span>Waiting for ML readiness and the model service.</span></div>
        ) : error ? (
          <div className="api-alert error result-error" role="alert">
            <strong>{readinessMessage?.title}</strong>
            <span>{readinessMessage?.reason}</span>
            <span>{readinessMessage?.resultStatement}</span>
            <span>{readinessMessage?.descriptiveAccess}</span>
          </div>
        ) : result ? (
          <div className="result-content">
            {fixture && (
              <div className="api-alert fixture" role="status">
                <strong>TEST FIXTURE</strong>
                <span>This response is mock output, not a scientific prediction.</span>
              </div>
            )}
            {prediction && typeof score === 'number' && Number.isFinite(score) ? (
              <div className="prediction-summary">
                <div className="prediction-score">
                  <span>{fixture ? 'Fixture score' : 'Model score'}</span>
                  <strong>{(score * 100).toFixed(1)}%</strong>
                  <small>{fixture ? 'Not a scientific result' : 'Model output · not a clinical probability'}</small>
                </div>
                <div className="prediction-meta">
                  <span><Activity size={15} /> {prediction.model || 'Model unavailable'}</span>
                  <span><Microscope size={15} /> {prediction.indication ?? indication}</span>
                  {prediction.feature_status && <span>Feature status: {prediction.feature_status}</span>}
                  {!!prediction.missing_features?.length && (
                    <span>Missing: {prediction.missing_features.join(', ')}</span>
                  )}
                </div>
              </div>
            ) : (
              <div className="empty-state">
                <Microscope size={20} />
                <span>The backend returned no model prediction.</span>
              </div>
            )}
            {typeof reportSummary === 'string' && (
              <div className="report-summary">
                <strong>Evidence report</strong>
                <p>{reportSummary}</p>
              </div>
            )}
          </div>
        ) : (
          <div className="empty-state"><Search size={19} /><span>Submit a target pair to see the backend response.</span></div>
        )}
      </section>
    </div>
  )
}
