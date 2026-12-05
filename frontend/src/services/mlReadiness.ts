import type { ApiError, Indication } from './api.ts'

export type MlOperation = 'analysis' | 'ranking'

export interface MlReadinessMessage {
  title: string
  reason: string
  resultStatement: string
  descriptiveAccess: string
}

const DATASET_REASONS: Record<Indication, string> = {
  NSCLC: 'Expression scale, tumor/reference selection, sample provenance, and clinical-label policy still require scientific review.',
  PDAC: 'No validated PDAC feature store is available. Sample/tissue/treatment metadata, biological cell annotations, target-preserving preprocessing, and a normal-pancreas reference remain unresolved.',
  HNSCC: 'The HNSCC feature store is incomplete: safety_score is missing, cell-population annotations are unverified, and peripheral-blood sample exclusion cannot be confirmed.',
  HCC: 'HCC population annotations and specimen-to-patient provenance still require scientific review.',
}

function operationName(operation: MlOperation): string {
  return operation === 'ranking' ? 'ranking' : 'target analysis'
}

export function describeMlReadinessError(
  error: ApiError,
  indication: Indication,
  operation: MlOperation,
): MlReadinessMessage {
  const action = operationName(operation)
  const resultStatement = operation === 'ranking'
    ? 'No model ranking was generated.'
    : 'No model prediction was generated.'
  const descriptiveAccess = 'Expression Analysis is a separate descriptive workflow: NSCLC and HCC show only their persisted supported measurements; PDAC and HNSCC show their dataset-specific blocked reasons there.'

  if (error.code === 'feature_provenance_review_required') {
    return {
      title: `${indication} ${action}: review required`,
      reason: DATASET_REASONS[indication],
      resultStatement,
      descriptiveAccess,
    }
  }
  if (['feature_store_unavailable', 'features_incomplete', 'model_unavailable', 'model_incompatible'].includes(error.code)) {
    const reason = error.code === 'model_unavailable' || error.code === 'model_incompatible'
      ? 'A usable trained model artifact is not available for this request.'
      : DATASET_REASONS[indication]
    return {
      title: `${indication} ${action}: blocked`,
      reason,
      resultStatement,
      descriptiveAccess,
    }
  }
  return {
    title: `${indication} ${action} unavailable`,
    reason: 'The model service could not complete this request. The technical error was hidden; retry later if the service is available.',
    resultStatement,
    descriptiveAccess,
  }
}
