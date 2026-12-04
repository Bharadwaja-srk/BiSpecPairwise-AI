export const INDICATIONS = ['HCC', 'HNSCC', 'NSCLC', 'PDAC'] as const

export type Indication = (typeof INDICATIONS)[number]
export type StoreStatus = 'complete' | 'incomplete' | 'review_required' | 'unavailable'

export interface FeatureStoreState {
  available: boolean
  status: StoreStatus
  path?: string
  tumor?: string
  row_count?: number
  complete_rows?: number
  incomplete_rows?: number
  missing_features?: string[]
  provenance_status?: string
  population_annotation_status?: string | null
  pbl_exclusion_status?: string | null
  pathway_source_status_counts?: Record<string, number>
  provenance?: {
    status?: string
    lineage_status?: string
    feature_source?: string | null
    canonical_preprocessing_artifact?: string
    normal_split_audit?: Record<string, unknown>
    population_annotation_status?: string
    population_annotation_reason?: string
    pbl_exclusion_status?: string
    pbl_exclusion_reason?: string
    review_reasons?: string[]
  }
  error?: { code: string; message: string }
}

export interface FeatureStoresResponse {
  feature_order: string[]
  stores: Record<Indication, FeatureStoreState>
}

export interface DatasetMetadata {
  indication: Indication
  dataset_id: string
  name: string
  description: string
  status: 'available' | 'incomplete' | 'unavailable'
  dataset_file: string
  dataset_available: boolean
  metadata_source: string | null
  processing_status_source: string | null
  metadata_available: boolean
  metrics: Record<string, number | string>
  processing_stages: Record<string, 'completed' | 'pending' | 'unavailable' | 'unverified'>
  feature_store: {
    status: StoreStatus
    available: boolean
    row_count: number
    complete_rows: number
    incomplete_rows: number
    missing_features: string[]
    provenance?: FeatureStoreState['provenance']
    provenance_status?: string
    population_annotation_status?: string | null
    pbl_exclusion_status?: string | null
    pathway_source_status_counts?: Record<string, number>
    error?: { code: string; message: string } | null
  }
  preprocessing_readiness?: {
    status: string
    source_matrix: {
      archive: string
      archive_available: boolean
      active_hvg_checkpoint: string
      active_hvg_checkpoint_available: boolean
      complete_sample_triplets: number
      gene_rows_per_sample: number
      unique_gene_ids: number
      feature_tables_identical_across_samples: boolean
      counts_scanned_for_nonzero_target_expression: boolean
      note: string
    }
    target_genes: {
      target_universe: string
      required_target_count: number
      source_feature_symbol_coverage: number
      source_feature_coverage_status: string
      current_2000_hvg_checkpoint_retained: number
      current_2000_hvg_checkpoint_not_retained: number
      pdac_clinical_target_count: number
      pdac_clinical_targets_in_current_hvg: number
      pdac_clinical_targets_not_in_current_hvg: number
      clinical_target_genes: string[]
    }
    pathway_resource: {
      resource: string
      pathway_count: number
      full_target_universe_coverage: number
      full_target_universe_count: number
      pdac_clinical_target_coverage: number
      pdac_clinical_target_count: number
      go_resource_configured: boolean
      values_generated: boolean
    }
    embedding_resource: {
      resource: string
      full_target_universe_coverage: number
      full_target_universe_count: number
      missing_symbols: string[]
      pdac_clinical_target_coverage: number
      pdac_clinical_target_count: number
      values_generated: boolean
    }
    feature_readiness: Record<string, { status: string; missing_inputs: string[]; resource_coverage?: string }>
    sample_metadata: {
      status: string
      sample_ids_present: number
      sample_ids_classified_locally: number
      required_fields: string[]
      reason: string
      recommended_policy: string
      policy_enforced: boolean
    }
    cell_annotations: { status: string; reason: string }
    normal_reference: { status: string; reason: string; safety_score_status: string }
    feature_store: { status: string; code: string; message: string }
    next_dependencies: string[]
  }
}

export interface DatasetSampleMetadata {
  indication: 'NSCLC' | 'HCC'
  record_label: 'sample' | 'specimen'
  identifier_label: string
  metadata_label: string
  records: Array<{ identifier: string; metadata: string | null }>
  record_count: number
  /** HCC patient count; null when patient count is not provided for the indication. */
  unique_patient_count: number | null
  missing_identifier_rows: number
  missing_metadata_count: number
  status: 'complete' | 'incomplete'
}

export interface AnalysisRequest {
  target1: string
  target2: string
  cancer_type: Indication
  query?: string
  top_k?: number
}

export interface AnalysisResponse {
  target1: string
  target2: string
  status: string
  prediction?: {
    prediction_score?: number
    rank?: number
    model?: string | null
    feature_status?: string
    missing_features?: string[]
    features?: Record<string, number | null>
    indication?: Indication
  } | null
  report?: Record<string, unknown> | null
  prediction_information?: {
    available?: boolean
    is_test_fixture?: boolean
    model?: string | null
    prediction_score?: number | null
  } | null
  is_test_fixture?: boolean
  rag_error?: string | null
}

export interface RankingItem {
  rank: number
  target1: string
  target2: string
  prediction_score: number
  model?: string | null
}

export interface RankingResponse {
  items: RankingItem[]
  total: number
  source: string
}

export interface ResearchRequest {
  query: string
  cancer_type: Indication
  target1?: string
  target2?: string
  top_k?: number
}

export interface ResearchSource {
  source_id?: string | null
  chunk_id?: string | null
  source_title: string
  source_type?: string
  source_url?: string | null
  publication_date?: string | null
  snippet: string
  relevance_score?: number
}

export interface ResearchClaim {
  claim_id?: string
  section?: string
  claim: string
  nature?: 'evidence' | 'inference' | 'hypothesis'
  source_ids?: string[]
  quotes?: Array<{ source_id: string; quote?: string }>
  support_status?: string | null
  support_detail?: string | null
}

export interface ResearchResponse {
  report_id: string
  query: string
  cancer_type?: string | null
  target_pair?: { target1: string; target2: string } | null
  evidence_summary?: string
  clinical_evidence?: string
  biological_rationale?: string
  cancer_relevance?: string
  mechanism?: string
  safety_considerations?: string
  ml_prediction_interpretation?: string | null
  supporting_sources: ResearchSource[]
  claims_and_citations: ResearchClaim[]
  llm_interpretation?: string
  limitations: string[]
  final_summary: string
  provider?: string
  model?: string
  generation_metadata: Record<string, unknown>
  citation_validation?: Record<string, unknown> | null
  is_test_fixture?: boolean
  prediction_information?: Record<string, unknown> | null
  persistence: 'persisted'
  created_at: string
}

export interface AnalysisReportResponse {
  analysis_id: string
  status: string
  prediction: { score: number; rank?: number | null; model?: string | null } | null
  report: {
    summary?: string
    biological_interpretation?: string
    mechanistic_rationale?: string
    safety_considerations?: string
    clinical_evidence?: string
    retrieved_evidence?: ResearchSource[]
    limitations?: string[]
    confidence?: string
    query?: string | null
    cancer_type?: string | null
    evidence_summary?: string | null
    claims_and_citations?: ResearchClaim[]
    prediction_information?: Record<string, unknown> | null
    generation_metadata?: Record<string, unknown>
    is_test_fixture?: boolean
    model_name?: string | null
  } | null
}

export interface ResearchReportHistoryItem {
  report_id: string
  query: string
  cancer_type?: string | null
  created_at: string | null
  is_test_fixture: boolean
  provider?: string | null
  model?: string | null
  source_count: number
  citation_validation?: Record<string, unknown> | null
  generation_metadata?: Record<string, unknown>
}

export interface ResearchReportHistoryResponse {
  items: ResearchReportHistoryItem[]
  limit: number
  offset: number
}

export interface StoredResearchReport {
  report_id: string
  query: string
  cancer_type?: string | null
  created_at: string | null
  is_test_fixture: boolean
  provider?: string | null
  model?: string | null
  supporting_sources: ResearchSource[]
  citation_validation?: Record<string, unknown> | null
  report: Omit<ResearchResponse, 'persistence' | 'created_at'>
}

export class ApiError extends Error {
  readonly code: string
  readonly status: number
  readonly details: unknown

  constructor(message: string, code: string, status: number, details?: unknown) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.status = status
    this.details = details
  }
}

function apiBaseUrl(override?: string): string {
  const configured = (override ?? import.meta.env.VITE_API_BASE_URL ?? '').trim()
  return (configured || '/api').replace(/\/+$/, '')
}

async function request<T>(path: string, init?: RequestInit, baseUrl?: string): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${apiBaseUrl(baseUrl)}${path}`, {
      ...init,
      headers: { Accept: 'application/json', ...init?.headers },
    })
  } catch {
    throw new ApiError(
      'Could not connect to the BSPAI backend. Check that the backend is running and the API URL is configured.',
      'api_unavailable',
      0,
    )
  }

  const body: unknown = await response.json().catch(() => null)
  if (!response.ok) {
    const envelope = body as { error?: unknown; detail?: unknown } | null
    const error = envelope?.error ?? envelope?.detail ?? body
    const errorObject = error && typeof error === 'object'
      ? error as { code?: unknown; message?: unknown }
      : null
    const code = typeof errorObject?.code === 'string' ? errorObject.code : `http_${response.status}`
    const message = typeof errorObject?.message === 'string'
      ? errorObject.message
      : typeof error === 'string'
        ? error
        : `Backend request failed with HTTP ${response.status}.`
    throw new ApiError(message, code, response.status, error)
  }
  return body as T
}

export function getFeatureStores(baseUrl?: string): Promise<FeatureStoresResponse> {
  return request<FeatureStoresResponse>('/features/stores', undefined, baseUrl)
}

export function getDatasetMetadata(indication: Indication, baseUrl?: string): Promise<DatasetMetadata> {
  return request<DatasetMetadata>(`/datasets/${encodeURIComponent(indication)}`, undefined, baseUrl)
}

export function getDatasetSampleMetadata(
  indication: 'NSCLC' | 'HCC',
  baseUrl?: string,
): Promise<DatasetSampleMetadata> {
  return request<DatasetSampleMetadata>(`/datasets/${encodeURIComponent(indication)}/samples`, undefined, baseUrl)
}

export function selectDatasetMetadata(
  indication: Indication,
  metadata: DatasetMetadata | null,
): DatasetMetadata | null {
  return metadata?.indication === indication ? metadata : null
}

export function getIndicationAvailability(
  summary: FeatureStoresResponse | null,
  indication: Indication,
): FeatureStoreState | null {
  return summary?.stores?.[indication] ?? null
}

export function analyzeTargetPair(payload: AnalysisRequest, baseUrl?: string): Promise<AnalysisResponse> {
  return request<AnalysisResponse>('/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }, baseUrl)
}

export function rankTargetPairs(
  candidates: Array<{ target1: string; target2: string }>,
  indication: Indication,
  topK = 10,
  baseUrl?: string,
): Promise<RankingResponse> {
  const query = new URLSearchParams({ indication, top_k: String(topK) })
  for (const candidate of candidates) {
    query.append('candidate', `${candidate.target1}:${candidate.target2}`)
  }
  return request<RankingResponse>(`/ranking?${query.toString()}`, undefined, baseUrl)
}

export function researchQuery(payload: ResearchRequest, baseUrl?: string): Promise<ResearchResponse> {
  return request<ResearchResponse>('/research', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }, baseUrl)
}

export function getAnalysisReport(analysisId: string, baseUrl?: string): Promise<AnalysisReportResponse> {
  return request<AnalysisReportResponse>(`/reports/${encodeURIComponent(analysisId.trim())}`, undefined, baseUrl)
}

export function getResearchReports(limit = 25, offset = 0, baseUrl?: string): Promise<ResearchReportHistoryResponse> {
  const query = new URLSearchParams({ limit: String(limit), offset: String(offset) })
  return request<ResearchReportHistoryResponse>(`/research-reports?${query.toString()}`, undefined, baseUrl)
}

export function getSavedResearchReport(reportId: string, baseUrl?: string): Promise<StoredResearchReport> {
  return request<StoredResearchReport>(`/research-reports/${encodeURIComponent(reportId.trim())}`, undefined, baseUrl)
}

export function isTestFixture(model?: string | null, explicitFlag = false): boolean {
  return explicitFlag || Boolean(model?.toLowerCase().startsWith('mock'))
}
