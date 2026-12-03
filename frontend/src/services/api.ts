export const INDICATIONS = ['HCC', 'HNSCC', 'NSCLC', 'PDAC'] as const

export type Indication = (typeof INDICATIONS)[number]
export type StoreStatus = 'complete' | 'incomplete' | 'unavailable'

export interface FeatureStoreState {
  available: boolean
  status: StoreStatus
  path?: string
  tumor?: string
  row_count?: number
  complete_rows?: number
  incomplete_rows?: number
  missing_features?: string[]
  error?: { code: string; message: string }
}

export interface FeatureStoresResponse {
  feature_order: string[]
  stores: Record<Indication, FeatureStoreState>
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
  biological_rationale?: string
  cancer_relevance?: string
  mechanism?: string
  ml_prediction_interpretation?: string | null
  supporting_sources: ResearchSource[]
  claims_and_citations: ResearchClaim[]
  llm_interpretation?: string
  limitations: string[]
  final_summary: string
  provider?: string
  model?: string
  generation_metadata: Record<string, unknown>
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
