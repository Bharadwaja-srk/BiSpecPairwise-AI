import { useState, type FormEvent } from 'react'
import { Activity, Database, Dna, LoaderCircle, Microscope, Search } from 'lucide-react'
import {
  analyzeExpression,
  ApiError,
  type ExpressionAnalysisResponse,
  type Indication,
} from '../services/api.ts'

interface Props {
  indication: Indication
}

function expression(value: number | null): string {
  return typeof value === 'number' && Number.isFinite(value) ? value.toFixed(5) : 'Unavailable'
}

export function ExpressionAnalysisResult({ result }: { result: ExpressionAnalysisResponse }) {
  return <>
    <section className="panel result-panel" aria-live="polite">
      <div className="panel-heading">
        <div><div className="panel-kicker">EXPRESSION ANALYSIS · {result.dataset_accession}</div><h3>{result.target1} + {result.target2}</h3></div>
        <span className={`step-status ${result.status === 'available' ? 'complete' : 'unverified'}`}>{result.status === 'available' ? 'Descriptive measurements' : 'Unavailable'}</span>
      </div>
      <p className="integration-description">{result.disclaimer}</p>
      <div className="status-row"><span>Scientific readiness</span><strong>{result.readiness_status.replace('_', ' ')}</strong></div>
      <div className="status-row"><span>Biological groups</span><strong>{result.biological_group_count} · {result.biological_group_unit}</strong></div>
      <div className="status-row"><span>Source specimens</span><strong>{result.specimen_count}</strong></div>
      {result.source_specimen_count !== null && <div className="status-row"><span>Source crosswalk coverage</span><strong>{result.specimen_count} used of {result.source_specimen_count} specimens · {result.excluded_specimen_count ?? 0} excluded</strong></div>}
      <div className="status-row"><span>Population</span><strong>{result.population_context}</strong></div>
      <div className="status-row"><span>Expression unit</span><strong>{result.expression_unit}</strong></div>
      {result.coexpression_definition && <p className="integration-description">Co-expression: {result.coexpression_definition}</p>}

      {result.patient_records.length > 0 && <div className="table-scroll">
        <table className="data-table">
          <thead><tr><th>Patient group</th><th>Tumor specimens / GEO</th><th>Reference specimens / GEO</th><th>Target</th><th>Tumor mean</th><th>Reference mean</th><th>Tumor − reference</th><th>Co-expressing cells</th></tr></thead>
          <tbody>{result.patient_records.flatMap((patient) => patient.target_expression.map((measurement) => (
            <tr key={`${patient.biological_group_id}-${measurement.gene}`}>
              <td>{patient.biological_group_id}</td>
              <td>{patient.tumor_specimens.join(', ') || 'Unavailable'}<small>{patient.tumor_geo_accessions.join(', ') || (patient.tumor_cell_count === null ? '' : `${patient.tumor_cell_count} cells`)}</small></td>
              <td>{patient.reference_specimens.join(', ') || 'Unavailable'}<small>{patient.reference_geo_accessions.join(', ') || (patient.reference_cell_count === null ? '' : `${patient.reference_cell_count} cells`)}</small></td>
              <td>{measurement.gene}</td>
              <td>{expression(measurement.tumor_mean_log1p)}</td>
              <td>{expression(measurement.reference_mean_log1p)}</td>
              <td>{expression(measurement.tumor_minus_reference_log1p)}</td>
              <td>{patient.coexpression_fraction === null ? 'Unavailable' : `${(patient.coexpression_fraction * 100).toFixed(2)}%`}</td>
            </tr>
          )))}</tbody>
        </table>
      </div>}

      {result.unavailable_analyses.map((item) => <div className="status-row" key={item.analysis}><span>{item.analysis.replace('_', ' ')} unavailable</span><strong>{item.reason}</strong></div>)}
      {result.limitations.map((item) => <p className="integration-description" key={item}>{item}</p>)}
    </section>

    <section className="panel dataset-note">
      <div className="panel-heading"><div><div className="panel-kicker">PROVENANCE</div><h3>Versioned source artifacts</h3></div></div>
      {Object.entries(result.provenance).map(([key, value]) => <div className="status-row" key={key}><span>{key.replaceAll('_', ' ')}</span><strong>{value}</strong></div>)}
      <p><Database size={15} /> Literature evidence, clinical program evidence and ML predictions are separate result types.</p>
    </section>
  </>
}

export function ExpressionAnalysis({ indication }: Props) {
  const [target1, setTarget1] = useState('CD274')
  const [target2, setTarget2] = useState('CTLA4')
  const [result, setResult] = useState<ExpressionAnalysisResponse | null>(null)
  const [error, setError] = useState<ApiError | null>(null)
  const [loading, setLoading] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setLoading(true)
    setResult(null)
    setError(null)
    try {
      setResult(await analyzeExpression({ indication, target1: target1.trim(), target2: target2.trim() }))
    } catch (cause) {
      setError(cause instanceof ApiError
        ? cause
        : new ApiError('The expression analysis request failed unexpectedly.', 'request_failed', 0))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="integration-page">
      <section className="panel integration-form-panel">
        <div className="panel-kicker">PATIENT-LEVEL EXPRESSION</div>
        <h2>Descriptive biological analysis — not a clinical prediction</h2>
        <p className="integration-description">
          Reports persisted expression measurements for supported target pairs. It does not train or call an ML model.
        </p>
        <form className="integration-form" onSubmit={submit}>
          <label><span>Target 1</span><input value={target1} onChange={(event) => setTarget1(event.target.value)} required maxLength={50} /></label>
          <label><span>Target 2</span><input value={target2} onChange={(event) => setTarget2(event.target.value)} required maxLength={50} /></label>
          <div className="form-context"><span>Selected indication</span><strong>{indication}</strong></div>
          <button className="primary-button submit-button" type="submit" disabled={loading}>
            {loading ? <LoaderCircle className="spin" size={16} /> : <Search size={16} />}
            {loading ? 'Loading measurements…' : 'View expression analysis'}
          </button>
        </form>
      </section>

      {error && <div className="api-alert error" role="alert"><strong>{error.code}</strong><span>{error.message}</span></div>}
      {loading && <div className="panel empty-state" role="status"><LoaderCircle className="spin" /><span>Reading versioned analytical artifacts.</span></div>}

      {result && <ExpressionAnalysisResult result={result} />}

      {!result && !error && !loading && <section className="panel empty-state"><Dna size={18} /><span>Select a target pair to inspect supported patient-level measurements.</span><Activity size={16} /><Microscope size={16} /></section>}
    </div>
  )
}
