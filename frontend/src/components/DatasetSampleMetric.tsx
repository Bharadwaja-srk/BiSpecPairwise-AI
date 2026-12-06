import { Layers3 } from 'lucide-react'
import type { ApiError, DatasetSampleMetadata, Indication } from '../services/api.ts'

const HCC_CANONICAL_ARTIFACT = 'data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad'

interface DatasetSampleMetricProps {
  indication: Indication
  metadata: DatasetSampleMetadata | null
  loading: boolean
  error: ApiError | null
  fallbackSampleCount?: number | string
}

export function DatasetSampleMetric({
  indication,
  metadata,
  loading,
  error,
  fallbackSampleCount,
}: DatasetSampleMetricProps) {
  const specimenCount = metadata?.indication === indication
    && metadata.record_label === 'specimen'
    && Number.isSafeInteger(metadata.record_count)
    && metadata.record_count >= 0
    ? metadata.record_count
    : null
  const sourceSampleCount = metadata?.indication === indication
    && metadata.record_label === 'sample'
    && Number.isSafeInteger(metadata.record_count)
    && metadata.record_count >= 0
    ? metadata.record_count
    : null
  const libraryCount = metadata?.indication === indication
    && metadata.record_label === 'library'
    && Number.isSafeInteger(metadata.record_count)
    && metadata.record_count >= 0
    ? metadata.record_count
    : null
  const verifiedRecordCount = specimenCount ?? sourceSampleCount ?? libraryCount
  const sourceRequired = true
  const metricValue = loading
    ? 'Checking…'
    : sourceRequired
      ? verifiedRecordCount === null ? 'Unavailable' : String(verifiedRecordCount)
      : fallbackSampleCount === undefined ? 'Unavailable' : String(fallbackSampleCount)
  const label = specimenCount !== null || indication === 'HCC'
    ? 'SOURCE SPECIMENS'
    : sourceSampleCount !== null || indication === 'NSCLC'
      ? 'SOURCE SAMPLES'
      : libraryCount !== null || indication === 'HNSCC'
        ? 'SOURCE LIBRARIES'
      : 'SAMPLE GROUPS'

  let note: string
  if (metadata?.indication === indication && verifiedRecordCount !== null) {
    if (metadata.record_note) {
      note = metadata.record_note
    } else if (indication === 'HCC') {
      const groupLabelCount = metadata.unique_patient_count
      note = groupLabelCount === null
        ? 'Distinct specimen IDs from the canonical HCC artifact; patient-group label count unavailable.'
        : `${groupLabelCount} source patient/group labels, including HN1; labels are not an independent patient count.`
    } else {
      note = 'Distinct source sample IDs; not an independent patient count.'
    }
  } else if (error && sourceRequired) {
    const source = indication === 'HCC'
      ? HCC_CANONICAL_ARTIFACT
      : metadata?.source_artifact ?? 'the configured dataset artifact'
    note = `${indication} sample metadata could not be read from ${source}: ${error.message}`
  } else if (loading) {
    note = `Reading verified ${indication} sample metadata.`
  } else {
    note = indication === 'HCC'
      ? `No verified specimen count was returned from ${HCC_CANONICAL_ARTIFACT}.`
      : 'No verified sample/library count was returned by the sample metadata endpoint.'
  }

  return (
    <div className="metric-card" aria-label={`${indication} sample count`}>
      <div className="metric-top">
        <span>{label}</span>
        <div className="metric-icon blue"><Layers3 size={18} /></div>
      </div>
      <div className="metric-value" data-testid="dataset-sample-count">{metricValue}</div>
      <div className="metric-foot" role={error ? 'status' : undefined}>{note}</div>
    </div>
  )
}
