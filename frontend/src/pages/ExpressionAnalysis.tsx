import { useEffect, useState, type FormEvent } from 'react'
import {
  Activity, BarChart3, Database, Dna, LoaderCircle, Microscope, Search,
} from 'lucide-react'
import {
  Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import {
  analyzeExpression,
  ApiError,
  getCandidateTargets,
  getDatasetGeneCoverage,
  type ExpressionAnalysisResponse,
  type Indication,
} from '../services/api.ts'
import { buildPatientExpressionChartRows, filterExpressionGroups } from '../services/expressionCharts.ts'

interface Props {
  indication: Indication
  mode?: 'expression' | 'target-pair'
}

function expression(value: number | null): string {
  return typeof value === 'number' && Number.isFinite(value) ? value.toFixed(5) : 'Unavailable'
}

function numericValues(values: Array<number | null | undefined>): number[] {
  return values.filter((value): value is number => typeof value === 'number' && Number.isFinite(value))
}

function rangeText(values: number[]): string {
  if (!values.length) return 'Unavailable'
  const minimum = Math.min(...values)
  const maximum = Math.max(...values)
  return minimum === maximum ? minimum.toFixed(5) : `${minimum.toFixed(5)} to ${maximum.toFixed(5)}`
}

function percentRange(values: number[]): string {
  if (!values.length) return 'Unavailable'
  const minimum = Math.min(...values) * 100
  const maximum = Math.max(...values) * 100
  return minimum === maximum ? `${minimum.toFixed(2)}%` : `${minimum.toFixed(2)}% to ${maximum.toFixed(2)}%`
}

function pluralGroupLabel(label: string, lowercase = false): string {
  const base = lowercase ? label.toLowerCase() : label
  return /group$/i.test(label) ? `${base}s` : `${base} groups`
}

function GeneLevelSummaries({ result }: { result: ExpressionAnalysisResponse }) {
  if (result.status !== 'available' || !result.patient_records.length) return null

  const hasGroupMeans = result.patient_records.some((patient) =>
    patient.target_expression.some((measurement) => typeof measurement.group_mean_log1p === 'number'))
  const hasReference = result.available_analyses.includes('tumor_reference')
  const hasCoexpression = result.available_analyses.includes('coexpression')
  const groupLabel = result.group_record_label || 'Patient group'
  const groupMeanLabel = hasGroupMeans ? result.group_mean_label : 'Tumor mean'
  const coexpressionValues = numericValues(result.patient_records.map((patient) => patient.coexpression_fraction))

  return (
    <section className="panel analysis-charts-panel" aria-label="Gene-level descriptive summaries">
      <div className="panel-heading">
        <div><div className="panel-kicker">GENE-LEVEL DESCRIPTIVE SUMMARIES</div><h3>Selected target measurements</h3></div>
        <span className="step-status complete"><Dna size={14} /> RNA measurements only</span>
      </div>
      <div className="analysis-chart-grid">
        {[result.target1, result.target2].map((gene, index) => {
          const measurements = result.patient_records.flatMap((patient) =>
            patient.target_expression.filter((measurement) => measurement.gene === gene))
          const tumorValues = numericValues(measurements.map((measurement) =>
            hasGroupMeans ? measurement.group_mean_log1p : measurement.tumor_mean_log1p))
          const referenceValues = numericValues(measurements.map((measurement) => measurement.reference_mean_log1p))
          const differenceValues = numericValues(measurements.map((measurement) => measurement.tumor_minus_reference_log1p))
          return (
            <div className="analysis-chart-card" key={`gene-summary-${gene}`}>
              <h4>Gene {index + 1} · {gene}</h4>
              <p className="integration-description">
                {tumorValues.length} of {result.patient_records.length} {pluralGroupLabel(groupLabel, true)} have a recorded {groupMeanLabel.toLowerCase()}. Missing measurements are not replaced with zero.
              </p>
              <div className="status-row"><span>{groupMeanLabel} range</span><strong>{rangeText(tumorValues)}</strong></div>
              {hasReference && <div className="status-row"><span>Reference mean range</span><strong>{rangeText(referenceValues)}</strong></div>}
              {hasReference && <div className="status-row"><span>Tumor − reference range</span><strong>{rangeText(differenceValues)}</strong></div>}
              <div className="status-row"><span>Expression unit</span><strong>{result.expression_unit}</strong></div>
            </div>
          )
        })}
      </div>
      {hasCoexpression && <div className="status-row">
        <span>Pair-level same-cell RNA co-detection</span>
        <strong>{coexpressionValues.length
          ? `${percentRange(coexpressionValues)} across ${coexpressionValues.length} ${pluralGroupLabel(groupLabel, true)}`
          : 'Unavailable for the returned records'}</strong>
      </div>}
      <p className="integration-description">
        Ranges are calculated from the returned {groupLabel.toLowerCase()} records. They summarize group means and cell-level detection fractions; they are not per-cell distributions, protein measurements, pairwise rankings, or clinical estimates.
      </p>
    </section>
  )
}

function PatientExpressionCharts({ result }: { result: ExpressionAnalysisResponse }) {
  if (result.status !== 'available' || !result.patient_records.length) return null

  const rows = buildPatientExpressionChartRows(result.patient_records)
  const hasReference = result.available_analyses.includes('tumor_reference')
  const coexpressionRows = result.available_analyses.includes('coexpression')
    ? result.patient_records
      .filter((patient) => typeof patient.coexpression_fraction === 'number')
      .map((patient) => ({
        group: patient.biological_group_id,
        coexpression_percent: (patient.coexpression_fraction as number) * 100,
      }))
    : []
  const hasGroupMeans = result.patient_records.some((patient) =>
    patient.target_expression.some((measurement) => typeof measurement.group_mean_log1p === 'number'))
  const groupLabel = result.group_record_label || 'Patient group'

  return (
    <section className="panel analysis-charts-panel" aria-label="Patient-level expression charts">
      <div className="panel-heading">
        <div><div className="panel-kicker">DESCRIPTIVE MEASUREMENTS</div><h3>{groupLabel} summaries</h3></div>
        <span className="step-status complete"><BarChart3 size={14} /> Descriptive only</span>
      </div>
      <p className="integration-description">
        Each bar is a {groupLabel.toLowerCase()} mean, not a per-cell distribution. Values are RNA measurements and do not represent protein abundance, activity, efficacy, or safety.
      </p>
      <div className="analysis-chart-grid">
        <div className="analysis-chart-card">
          <h4>Mean expression by {groupLabel.toLowerCase()}</h4>
          <div className="analysis-chart" role="img" aria-label={`Bar chart of target expression by ${groupLabel.toLowerCase()}`}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rows} margin={{ top: 8, right: 12, bottom: 44, left: 4 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="group" angle={-35} textAnchor="end" interval={0} height={55} tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={(value) => typeof value === 'number' ? value.toFixed(5) : 'Unavailable'} />
                <Legend />
                {[result.target1, result.target2].map((gene, index) => (
                  <Bar key={`${gene}-${hasGroupMeans ? 'group' : 'tumor'}`} dataKey={`${gene}_${hasGroupMeans ? 'group' : 'tumor'}`} name={`${gene} · ${hasGroupMeans ? result.group_mean_label : 'tumor'}`} fill={index === 0 ? '#219ebc' : '#8067c7'} />
                ))}
                {hasReference && [result.target1, result.target2].map((gene, index) => (
                  <Bar key={`${gene}-reference`} dataKey={`${gene}_reference`} name={`${gene} · reference`} fill={index === 0 ? '#8ed0d9' : '#c1b5e4'} />
                ))}
              </BarChart>
            </ResponsiveContainer>
          </div>
          <small>{result.group_expression_definition ?? `Unit: ${result.expression_unit}`}</small>
        </div>

        {coexpressionRows.length > 0 && (
          <div className="analysis-chart-card">
            <h4>Same-cell RNA co-detection by {groupLabel.toLowerCase()}</h4>
            <div className="analysis-chart" role="img" aria-label={`Bar chart of same-cell RNA co-detection fractions by ${groupLabel.toLowerCase()}`}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={coexpressionRows} margin={{ top: 8, right: 12, bottom: 44, left: 4 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="group" angle={-35} textAnchor="end" interval={0} height={55} tick={{ fontSize: 10 }} />
                  <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(value) => typeof value === 'number' ? `${value.toFixed(2)}%` : 'Unavailable'} />
                  <Bar dataKey="coexpression_percent" name="Both transcripts detected" fill="#e69f55" />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <small>{result.coexpression_definition ?? 'Persisted same-cell RNA co-detection fraction.'}</small>
          </div>
        )}
      </div>
    </section>
  )
}

export function ExpressionAnalysisResult({ result }: { result: ExpressionAnalysisResponse }) {
  const [groupFilter, setGroupFilter] = useState('all')
  const filteredRecords = filterExpressionGroups(result.patient_records, groupFilter)
  const hasReference = result.available_analyses.includes('tumor_reference')
  const hasGroupMeans = filteredRecords.some((patient) =>
    patient.target_expression.some((measurement) => typeof measurement.group_mean_log1p === 'number'))
  const groupLabel = result.group_record_label || 'Patient group'
  return <>
    <section className="panel result-panel" aria-live="polite">
      <div className="panel-heading">
        <div><div className="panel-kicker">EXPRESSION ANALYSIS · {result.dataset_accession}</div><h3>{result.target1} + {result.target2}</h3></div>
        <span className={`step-status ${result.status === 'available' ? 'complete' : 'unverified'}`}>{result.status === 'available' ? 'Descriptive measurements' : 'Unavailable'}</span>
      </div>
      <p className="integration-description">{result.disclaimer}</p>
      <div className="status-row"><span>Scientific readiness</span><strong>{result.readiness_status.replace('_', ' ')}</strong></div>
      <div className="status-row"><span>{pluralGroupLabel(groupLabel)}</span><strong>{result.biological_group_count} · {result.biological_group_unit}</strong></div>
      <div className="status-row"><span>{result.record_count_label || 'Source specimens'}</span><strong>{result.specimen_count}</strong></div>
      {result.source_specimen_count !== null && <div className="status-row"><span>Source crosswalk coverage</span><strong>{result.specimen_count} used of {result.source_specimen_count} specimens · {result.excluded_specimen_count ?? 0} excluded</strong></div>}
      <div className="status-row"><span>Population</span><strong>{result.population_context}</strong></div>
      <div className="status-row"><span>Expression unit</span><strong>{result.expression_unit}</strong></div>
      <div className="status-row"><span>Measurement levels</span><strong>Cell-level RNA values are summarized per {groupLabel.toLowerCase()}; co-detection fractions, where shown, are cell-level and are not specimen-level averages.</strong></div>
      <div className="status-row"><span>Cell-type comparisons</span><strong>Unavailable: the persisted patient-level artifacts do not provide independently validated cell-type groups.</strong></div>
      {result.coexpression_definition && <p className="integration-description">Co-detection: {result.coexpression_definition}</p>}
      {result.patient_records.length > 1 && <label className="expression-group-filter">
        <span>Filter {pluralGroupLabel(groupLabel, true)}</span>
        <select value={groupFilter} onChange={(event) => setGroupFilter(event.target.value)} aria-label={`Filter ${pluralGroupLabel(groupLabel, true)}`}>
          <option value="all">All {result.patient_records.length} groups</option>
          {result.patient_records.map((patient) => <option key={patient.biological_group_id} value={patient.biological_group_id}>{patient.biological_group_id}</option>)}
        </select>
      </label>}
      {result.patient_records.length > 1 && <p className="integration-description">Showing {filteredRecords.length} of {result.patient_records.length} source groups. Filtering selects displayed records only; groups are not asserted to be independent patients.</p>}

      {filteredRecords.length > 0 && <div className="table-scroll">
        <table className="data-table">
          <thead><tr>
            <th>{groupLabel}</th><th>{hasGroupMeans ? result.record_count_label : 'Tumor specimens / GEO'}</th>
            {hasReference ? <th>Reference specimens / GEO</th> : <th>Source metadata</th>}
            <th>Target</th><th>{hasGroupMeans ? result.group_mean_label : 'Tumor mean'}</th>
            {hasReference && <><th>Reference mean</th><th>Tumor − reference</th></>}
            <th>Co-detection fraction</th>
          </tr></thead>
          <tbody>{filteredRecords.flatMap((patient) => patient.target_expression.map((measurement) => (
            <tr key={`${patient.biological_group_id}-${measurement.gene}`}>
              <td>{patient.biological_group_id}</td>
              <td>{patient.source_sample_ids?.join(', ') || patient.tumor_specimens.join(', ') || 'Unavailable'}<small>{typeof patient.group_cell_count === 'number' ? `${patient.group_cell_count} cells` : ''}</small></td>
              {hasReference
                ? <td>{patient.reference_specimens.join(', ') || 'Unavailable'}<small>{patient.reference_geo_accessions.join(', ') || (patient.reference_cell_count === null ? '' : `${patient.reference_cell_count} cells`)}</small></td>
                : <td>{Object.entries(patient.source_metadata ?? {}).map(([key, value]) => `${key.replaceAll('_', ' ')}: ${value}`).join('; ') || 'Not available in this artifact'}</td>}
              <td>{measurement.gene}</td>
              <td>{expression(hasGroupMeans ? measurement.group_mean_log1p : measurement.tumor_mean_log1p)}</td>
              {hasReference && <><td>{expression(measurement.reference_mean_log1p)}</td><td>{expression(measurement.tumor_minus_reference_log1p)}</td></>}
              <td>{typeof patient.coexpression_fraction === 'number' ? `${(patient.coexpression_fraction * 100).toFixed(2)}%` : 'Unavailable'}</td>
            </tr>
          )))}</tbody>
        </table>
      </div>}

      {filteredRecords.some((patient) => patient.missing_measurements.length > 0) && <div className="api-alert warning" role="note">
        <strong>Missing measurements are not imputed</strong>
        <span>{filteredRecords.flatMap((patient) => patient.missing_measurements.map((item) => `${patient.biological_group_id}: ${item}`)).join('; ')}</span>
      </div>}

      {result.unavailable_analyses.map((item) => <div className="status-row" key={item.analysis}><span>{item.analysis.replace('_', ' ')} unavailable</span><strong>{item.reason}</strong></div>)}
      {result.limitations.map((item) => <p className="integration-description" key={item}>{item}</p>)}
    </section>

    <GeneLevelSummaries result={result} />

    <PatientExpressionCharts result={{ ...result, patient_records: filteredRecords }} />

    <section className="panel dataset-note">
      <div className="panel-heading"><div><div className="panel-kicker">PROVENANCE</div><h3>Versioned source artifacts</h3></div></div>
      {Object.entries(result.provenance).map(([key, value]) => <div className="status-row" key={key}><span>{key.replaceAll('_', ' ')}</span><strong>{value}</strong></div>)}
      <p><Database size={15} /> Literature evidence, clinical program evidence and exploratory RNA measurements are separate evidence types.</p>
    </section>
  </>
}

export function ExpressionAnalysis({ indication, mode = 'expression' }: Props) {
  const [target1, setTarget1] = useState('')
  const [target2, setTarget2] = useState('')
  const [candidateSymbols, setCandidateSymbols] = useState<string[]>([])
  const [candidateSource, setCandidateSource] = useState('')
  const [candidateCoverage, setCandidateCoverage] = useState<Awaited<ReturnType<typeof getDatasetGeneCoverage>> | null>(null)
  const [candidateError, setCandidateError] = useState<ApiError | null>(null)
  const [result, setResult] = useState<ExpressionAnalysisResponse | null>(null)
  const [error, setError] = useState<ApiError | null>(null)
  const [loadingCandidates, setLoadingCandidates] = useState(true)
  const [loading, setLoading] = useState(false)
  const isTargetPairMode = mode === 'target-pair'
  const pairIsValid = Boolean(target1 && target2 && target1 !== target2)

  useEffect(() => {
    let active = true
    const coverageRequest = indication === 'NSCLC'
      ? Promise.resolve(null)
      : getDatasetGeneCoverage(indication)
    Promise.all([getCandidateTargets(), coverageRequest]).then(([response, coverage]) => {
      if (!active) return
      setCandidateCoverage(coverage)
      setCandidateSymbols(coverage
        ? coverage.available_target_symbols
        : response.items.map((item) => item.gene_symbol))
      setCandidateSource(coverage ? coverage.expression_artifact : response.source)
    }).catch((cause: unknown) => {
      if (!active) return
      setCandidateError(cause instanceof ApiError
        ? cause
        : new ApiError('The draft candidate catalogue could not be loaded.', 'candidate_registry_unavailable', 0))
      setCandidateSymbols([])
    }).finally(() => {
      if (active) setLoadingCandidates(false)
    })
    return () => { active = false }
  }, [indication])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!pairIsValid || !candidateSymbols.includes(target1) || !candidateSymbols.includes(target2)) return
    setLoading(true)
    setResult(null)
    setError(null)
    try {
      setResult(await analyzeExpression({ indication, target1, target2 }))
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
        <div className="panel-kicker">{isTargetPairMode ? 'EXPLORATORY TARGET-PAIR VIEW' : 'PATIENT-LEVEL EXPRESSION'}</div>
        <h2>{isTargetPairMode ? 'Explore RNA evidence for a proposed pair' : 'Descriptive biological analysis — not a clinical prediction'}</h2>
        <p className="integration-description">
          {isTargetPairMode
            ? 'Choose two draft candidates with gene coverage in the selected indication. This page shows descriptive RNA measurements only; it does not score or rank pairs.'
            : 'Shows measurements from validated persisted artifacts or read-only calculations on supported source matrices. It does not train or call an ML model.'}
        </p>
        <div className="api-alert warning" role="note">
          <strong>PROPOSED CANDIDATES · NOT APPROVED</strong>
          <span>{candidateCoverage
            ? `${candidateCoverage.available_count}/${candidateCoverage.candidate_count} draft symbols map uniquely into the selected expression artifact. The selector contains only available symbols; presence does not establish nonzero expression. The target universe remains pending scientific approval. Source: ${candidateCoverage.candidate_catalogue}; expression matrix: ${candidateSource}. ${candidateCoverage.coverage_scope}`
            : `The symbols come from a draft target universe. Selection does not mean the target or pair has scientific approval, and gene coverage has not been independently rechecked for this indication. Source: ${candidateSource || 'draft catalogue'}`}</span>
        </div>
        {candidateError && <div className="api-alert error" role="alert"><strong>{candidateError.code}</strong><span>{candidateError.message}</span></div>}
        <form className="integration-form" onSubmit={submit}>
          <label>
            <span>Target 1</span>
            <select value={target1} onChange={(event) => setTarget1(event.target.value)} required disabled={loadingCandidates || Boolean(candidateError)}>
              <option value="">{loadingCandidates ? 'Loading candidate symbols…' : 'Select a proposed target'}</option>
              {candidateSymbols.map((symbol) => <option key={symbol} value={symbol}>{symbol}</option>)}
            </select>
          </label>
          <label>
            <span>Target 2</span>
            <select value={target2} onChange={(event) => setTarget2(event.target.value)} required disabled={loadingCandidates || Boolean(candidateError)}>
              <option value="">{loadingCandidates ? 'Loading candidate symbols…' : 'Select a proposed target'}</option>
              {candidateSymbols.filter((symbol) => symbol !== target1).map((symbol) => <option key={symbol} value={symbol}>{symbol}</option>)}
            </select>
          </label>
          <div className="form-context"><span>Selected indication</span><strong>{indication}</strong></div>
          <button className="primary-button submit-button" type="submit" disabled={loading || loadingCandidates || Boolean(candidateError) || !pairIsValid}>
            {loading ? <LoaderCircle className="spin" size={16} /> : <Search size={16} />}
            {loading ? 'Calculating source measurements…' : 'Explore available RNA evidence'}
          </button>
        </form>
        {!loadingCandidates && !candidateError && <p className="form-help"><Dna size={14} /> The catalogue is a draft only. Available measurements are descriptive and are never converted into target approval, safety, efficacy, or ranking.</p>}
      </section>

      {error && <div className="api-alert error" role="alert"><strong>{error.code}</strong><span>{error.message}</span></div>}
      {loading && <div className="panel empty-state" role="status"><LoaderCircle className="spin" /><span>Reading the selected genes from the verified source artifact in read-only mode.</span></div>}
    {result && <ExpressionAnalysisResult key={`${result.indication}:${result.target1}:${result.target2}`} result={result} />}
      {!result && !error && !loading && <section className="panel empty-state"><Activity size={18} /><span>Choose a proposed pair to inspect measurements supported by the selected indication's expression artifact.</span><Microscope size={16} /></section>}
    </div>
  )
}
