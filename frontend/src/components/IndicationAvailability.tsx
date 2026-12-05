import { CheckCircle2, CircleAlert, CircleDashed, LoaderCircle } from 'lucide-react'
import {
  INDICATIONS,
  type ApiError,
  type FeatureStoresResponse,
  type Indication,
} from '../services/api.ts'

interface Props {
  summary: FeatureStoresResponse | null
  loading: boolean
  error: ApiError | null
  selected: Indication
  onSelect: (indication: Indication) => void
  onRetry: () => void
}

export function IndicationAvailability({ summary, loading, error, selected, onSelect, onRetry }: Props) {
  return (
    <section className="panel availability-panel" aria-labelledby="availability-title">
      <div className="panel-heading">
        <div>
          <div className="panel-kicker">INDICATION READINESS</div>
          <h3 id="availability-title">Feature-store availability</h3>
          <p>Select an indication to use its corresponding backend store.</p>
        </div>
        {loading && <span className="inline-loading"><LoaderCircle size={15} /> Loading</span>}
      </div>

      <p className="integration-description">
        Feature-store completeness is not ML ranking or training readiness; ML operations also enforce indication-specific provenance and label gates.
      </p>

      {error && (
        <div className="api-alert error" role="alert">
          <strong>Feature-store status unavailable</strong>
          <span>{error.message}</span>
          <button className="text-button retry-button" type="button" onClick={onRetry}>Retry</button>
        </div>
      )}

      <div className="availability-grid">
        {INDICATIONS.map((indication) => {
          const store = summary?.stores?.[indication]
          const status = store?.status ?? (error ? 'unavailable' : 'loading')
          const StatusIcon = status === 'complete'
            ? CheckCircle2
            : status === 'incomplete' || status === 'review_required'
              ? CircleAlert
              : status === 'unavailable'
                ? CircleDashed
                : LoaderCircle

          return (
            <button
              className={`availability-card ${selected === indication ? 'selected' : ''} ${status}`}
              key={indication}
              type="button"
              onClick={() => onSelect(indication)}
              aria-pressed={selected === indication}
            >
              <span className="availability-card-top">
                <strong>{indication}</strong>
                <StatusIcon size={17} />
              </span>
              <span className="availability-status">
                {status === 'loading' ? 'Checking…' : status}
              </span>
              {store?.missing_features?.length ? (
                <span className="availability-detail">Missing: {store.missing_features.join(', ')}</span>
              ) : null}
              {store?.provenance?.review_reasons?.length ? (
                <span className="availability-detail">Review: {store.provenance.review_reasons.join('; ')}</span>
              ) : null}
              {store?.pathway_source_status_counts && (
                <span className="availability-detail">
                  Pathway source: {Object.entries(store.pathway_source_status_counts).map(([key, count]) => `${key} (${count})`).join(', ')}
                </span>
              )}
              {store?.available && !store?.missing_features?.length && !store?.provenance?.review_reasons?.length ? (
                <span className="availability-detail">
                  {store.complete_rows ?? 0} complete pair{store.complete_rows === 1 ? '' : 's'}
                </span>
              ) : !store?.available ? (
                <span className="availability-detail">
                  {store?.error?.message ?? (error ? 'Backend unavailable' : 'No store data')}
                </span>
              ) : null}
            </button>
          )
        })}
      </div>
    </section>
  )
}
