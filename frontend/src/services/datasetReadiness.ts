import {
  selectDatasetMetadata,
  type DatasetMetadata,
  type Indication,
} from './api.ts'

export const PROCESSING_LABELS: Record<string, string> = {
  quality_control: 'Quality control',
  filtering: 'Data filtering',
  normalization: 'Normalization',
  hvg_selection: 'HVG selection',
  pca: 'PCA',
  clustering: 'Clustering',
}

export function statusLabel(status: string): string {
  return ({
    completed: 'Completed',
    complete: 'Complete',
    pending: 'Pending',
    incomplete: 'Incomplete',
    unavailable: 'Unavailable',
    unverified: 'Unverified',
    computed_unvalidated: 'Computed but not validated',
    validated_computational: 'Validated computationally',
    not_independently_validated: 'Biological interpretation not independently validated',
    review_required: 'Review required',
    available: 'Available',
    source_mapped: 'Source mapped',
  } as Record<string, string>)[status] ?? 'Unverified'
}

export function overviewPipeline(indication: Indication, metadata: DatasetMetadata | null) {
  const current = selectDatasetMetadata(indication, metadata)
  const processing = current?.processing_stages ?? {}
  const processingDetails = current?.processing_stage_details ?? {}
  const entries = Object.entries(PROCESSING_LABELS).map(([key, name]) => ({
    name,
    detail: current ? processingDetails[key] ?? `${current.name} · ${statusLabel(processing[key] ?? 'unverified')}` : 'Dataset metadata unavailable.',
    status: processing[key] ?? 'unverified',
  }))
  const storeStatus = current?.feature_store.status ?? 'unavailable'
  const technicalStatus = current?.feature_store.technical_completeness_status
    ?? (current && current.feature_store.row_count > 0
      && current.feature_store.complete_rows === current.feature_store.row_count
      && current.feature_store.missing_features.length === 0 ? 'complete' : 'incomplete')
  const featureStoreDetail = current
    ? `Technical completeness: ${statusLabel(technicalStatus)} (${current.feature_store.complete_rows}/${current.feature_store.row_count} rows). Scientific validation: ${statusLabel(current.feature_store.scientific_validation_status ?? current.feature_store.status)}${current.feature_store.review_reasons?.length ? ` — ${current.feature_store.review_reasons.join('; ')}` : current.feature_store.missing_features.length ? ` — missing ${current.feature_store.missing_features.join(', ')}` : ''}`
    : 'Dataset metadata unavailable.'
  const evaluationEvidence = current?.pairwise_evaluation
  const pdac = current?.preprocessing_readiness
  return [
    { name: `${indication} dataset checkpoint`, detail: current ? `${current.dataset_id} · ${current.dataset_file}` : 'Dataset metadata unavailable.', status: current?.dataset_available ? 'completed' : 'unavailable' },
    ...entries,
    ...(pdac ? [
      { name: 'PDAC target-preserving input', detail: `${pdac.target_genes.source_feature_symbol_coverage}/${pdac.target_genes.required_target_count} symbols in source metadata; ${pdac.target_genes.current_2000_hvg_checkpoint_retained}/${pdac.target_genes.required_target_count} retained in current HVGs`, status: 'incomplete' },
      { name: 'PDAC sample classification', detail: `${pdac.sample_metadata.sample_ids_classified_locally}/${pdac.sample_metadata.sample_ids_present} samples mapped to tissue origin and treatment`, status: pdac.sample_metadata.status },
      { name: 'PDAC cell annotation', detail: pdac.cell_annotations.reason, status: pdac.cell_annotations.status },
      { name: 'Normal-pancreas reference', detail: pdac.normal_reference.reason, status: pdac.normal_reference.status },
    ] : []),
    { name: 'Indication-specific feature store', detail: featureStoreDetail, status: storeStatus },
    { name: 'Pairwise model evaluation', detail: evaluationEvidence?.reason ?? 'Unverified: no validated indication-specific held-out evaluation results are registered; no genuine trained XGBoost model is available.', status: evaluationEvidence?.status ?? 'unverified' },
  ]
}
