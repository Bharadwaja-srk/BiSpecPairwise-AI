import { useState, type FormEvent } from 'react'
import { BarChart3, LoaderCircle, Trophy } from 'lucide-react'
import { IndicationAvailability } from '../components/IndicationAvailability.tsx'
import { ModelAvailabilityNotice } from '../components/ModelAvailabilityNotice.tsx'
import {
  ApiError,
  isTestFixture,
  rankTargetPairs,
  type FeatureStoresResponse,
  type Indication,
  type RankingResponse,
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

export function ModelEvaluation({
  indication,
  onIndicationChange,
  stores,
  storesLoading,
  storesError,
  onRetry,
}: Props) {
  const [candidateText, setCandidateText] = useState('CD274:CTLA4')
  const [topK, setTopK] = useState(10)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<RankingResponse | null>(null)
  const [error, setError] = useState<ApiError | null>(null)
  const readinessMessage = error ? describeMlReadinessError(error, indication, 'ranking') : null

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const candidates = candidateText.split(/\r?\n/).map((line) => {
      const [target1, target2, ...extra] = line.split(':').map((value) => value.trim())
      return target1 && target2 && extra.length === 0 ? { target1, target2 } : null
    }).filter((pair): pair is { target1: string; target2: string } => pair !== null)
    if (!candidates.length || candidates.length !== candidateText.split(/\r?\n/).filter((line) => line.trim()).length) {
      setResult(null)
      setError(new ApiError('Enter one or more target pairs as TARGET1:TARGET2, one per line.', 'invalid_candidate', 422))
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult(await rankTargetPairs(candidates, indication, topK))
    } catch (cause) {
      setError(cause instanceof ApiError
        ? cause
        : new ApiError('The ranking request failed unexpectedly.', 'request_failed', 0))
    } finally {
      setLoading(false)
    }
  }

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
        <div className="panel-kicker">BACKEND RANKING</div>
        <h2>Rank target pairs</h2>
        <p className="integration-description">
          Ranking is an explicit ML request; opening this page does not rank candidates or train a model. The selected indication’s scientific readiness gate applies to each submission.
        </p>
        <ModelAvailabilityNotice />
        <form className="integration-form ranking-form" onSubmit={submit}>
          <label className="full-width">
            <span>Candidate pairs <small>(one TARGET1:TARGET2 pair per line)</small></span>
            <textarea value={candidateText} onChange={(event) => setCandidateText(event.target.value)} rows={4} required />
          </label>
          <label>
            <span>Maximum results</span>
            <input type="number" min={1} max={100} value={topK} onChange={(event) => setTopK(Number(event.target.value))} required />
          </label>
          <div className="form-context">
            <span>Selected indication</span>
            <strong>{indication}</strong>
          </div>
          <button className="primary-button submit-button" type="submit" disabled={loading}>
            {loading ? <LoaderCircle className="spin" size={16} /> : <BarChart3 size={16} />}
            {loading ? 'Ranking…' : 'Rank candidates'}
          </button>
        </form>
      </section>

      <section className="panel result-panel" aria-live="polite">
        <div className="panel-heading">
          <div>
            <div className="panel-kicker">RANKING RESULT</div>
            <h3>Backend response</h3>
          </div>
          {loading && <span className="inline-loading"><LoaderCircle className="spin" size={15} /> Loading</span>}
        </div>

        {loading ? (
          <div className="empty-state"><LoaderCircle className="spin" /><span>Waiting for ranking readiness and the model service.</span></div>
        ) : error ? (
          <div className="api-alert error result-error" role="alert">
            <strong>{readinessMessage?.title}</strong>
            <span>{readinessMessage?.reason}</span>
            <span>{readinessMessage?.resultStatement}</span>
            <span>{readinessMessage?.descriptiveAccess}</span>
          </div>
        ) : result ? result.items.length ? (
          <div className="ranking-results">
            {result.items.map((item) => {
              const fixture = isTestFixture(item.model)
              return (
                <article className="ranking-result" key={`${item.rank}-${item.target1}-${item.target2}`}>
                  <div className="ranking-position"><Trophy size={16} /> #{item.rank}</div>
                  <div className="ranking-pair"><strong>{item.target1} + {item.target2}</strong><span>{item.model ?? 'Model unspecified'}</span></div>
                  <div className="ranking-score">
                    {fixture && <span className="fixture-tag">TEST FIXTURE</span>}
                    <strong>{(item.prediction_score * 100).toFixed(1)}%</strong>
                    <small>{fixture ? 'Not a scientific result' : 'Model score · not a clinical probability'}</small>
                  </div>
                </article>
              )
            })}
            <p className="result-footnote">Source: {result.source}. Scores are model outputs, not clinical probabilities.</p>
          </div>
        ) : (
          <div className="empty-state"><BarChart3 size={19} /><span>The ranking endpoint returned no candidates.</span></div>
        ) : (
          <div className="empty-state"><BarChart3 size={19} /><span>Submit candidate pairs to see backend ranking results.</span></div>
        )}
      </section>
    </div>
  )
}
