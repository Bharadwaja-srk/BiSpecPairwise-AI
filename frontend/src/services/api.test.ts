import assert from 'node:assert/strict'
import { afterEach, test } from 'node:test'
import {
  analyzeTargetPair,
  ApiError,
  getFeatureStores,
  getAnalysisReport,
  getResearchReports,
  getSavedResearchReport,
  getIndicationAvailability,
  isTestFixture,
  rankTargetPairs,
  researchQuery,
  type FeatureStoresResponse,
} from './api.ts'

const originalFetch = globalThis.fetch

afterEach(() => {
  globalThis.fetch = originalFetch
})

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

test('feature store API returns all four indication availability states', async () => {
  const summary: FeatureStoresResponse = {
    feature_order: [],
    stores: {
      HCC: { available: true, status: 'complete' },
      HNSCC: { available: true, status: 'incomplete', missing_features: ['safety_score'] },
      NSCLC: { available: true, status: 'complete' },
      PDAC: {
        available: false,
        status: 'unavailable',
        error: { code: 'feature_store_unavailable', message: 'No PDAC feature store.' },
      },
    },
  }
  globalThis.fetch = async (input) => {
    assert.equal(String(input), 'http://backend/api/features/stores')
    return jsonResponse(summary)
  }

  const actual = await getFeatureStores('http://backend/api/')
  assert.equal(getIndicationAvailability(actual, 'HCC')?.status, 'complete')
  assert.equal(getIndicationAvailability(actual, 'HNSCC')?.missing_features?.[0], 'safety_score')
  assert.equal(getIndicationAvailability(actual, 'NSCLC')?.status, 'complete')
  assert.equal(getIndicationAvailability(actual, 'PDAC')?.error?.code, 'feature_store_unavailable')
})

test('analysis posts the backend schema and preserves cancer_type', async () => {
  const payload = { target1: 'CD274', target2: 'CTLA4', cancer_type: 'NSCLC' as const, top_k: 5 }
  globalThis.fetch = async (input, init) => {
    assert.equal(String(input), 'http://backend/api/analyze')
    assert.equal(init?.method, 'POST')
    assert.deepEqual(JSON.parse(String(init?.body)), payload)
    return jsonResponse({
      target1: 'CD274',
      target2: 'CTLA4',
      status: 'completed',
      prediction: { prediction_score: 0.6, model: 'xgboost_pairwise', indication: 'NSCLC' },
      is_test_fixture: false,
    })
  }
  const result = await analyzeTargetPair(payload, 'http://backend/api')
  assert.equal(result.prediction?.indication, 'NSCLC')
  assert.equal(result.is_test_fixture, false)
})

test('analysis errors preserve model and feature readiness codes', async () => {
  for (const code of ['model_unavailable', 'features_incomplete', 'feature_store_unavailable']) {
    globalThis.fetch = async () => jsonResponse({
      error: { code, message: `Backend says ${code}` },
      status_code: 503,
    }, 503)
    await assert.rejects(
      analyzeTargetPair({ target1: 'CD274', target2: 'CTLA4', cancer_type: 'HCC' }, '/api'),
      (error: unknown) => error instanceof ApiError
        && error.code === code
        && error.status === 503
        && error.message === `Backend says ${code}`,
    )
  }
})

test('ranking uses repeated candidate query values and keeps indication', async () => {
  globalThis.fetch = async (input) => {
    const url = new URL(String(input), 'http://frontend')
    assert.equal(url.pathname, '/api/ranking')
    assert.deepEqual(url.searchParams.getAll('candidate'), ['CD274:CTLA4', 'PDCD1:CTLA4'])
    assert.equal(url.searchParams.get('indication'), 'HCC')
    assert.equal(url.searchParams.get('top_k'), '2')
    return jsonResponse({ items: [], total: 0, source: 'caller-supplied' })
  }
  const result = await rankTargetPairs([
    { target1: 'CD274', target2: 'CTLA4' },
    { target1: 'PDCD1', target2: 'CTLA4' },
  ], 'HCC', 2, '/api')
  assert.equal(result.total, 0)
  assert.deepEqual(result.items, [])
})

test('ranking exposes backend incomplete-store error details', async () => {
  globalThis.fetch = async () => jsonResponse({
    error: { code: 'features_incomplete', message: 'HNSCC safety_score unavailable.' },
    status_code: 503,
  }, 503)
  await assert.rejects(
    rankTargetPairs([{ target1: 'CD274', target2: 'CTLA4' }], 'HNSCC', 1, '/api'),
    (error: unknown) => error instanceof ApiError
      && error.code === 'features_incomplete'
      && error.status === 503,
  )
})

test('backend connection failures become a useful api_unavailable error', async () => {
  globalThis.fetch = async () => { throw new TypeError('fetch failed') }
  await assert.rejects(
    getFeatureStores('/api'),
    (error: unknown) => error instanceof ApiError
      && error.code === 'api_unavailable'
      && error.status === 0
      && error.message.includes('Could not connect'),
  )
})

test('research request posts the actual schema and returns source and validation metadata', async () => {
  const payload = { query: 'What evidence supports CD274 and CTLA4 in NSCLC?', cancer_type: 'NSCLC' as const, target1: 'CD274', target2: 'CTLA4', top_k: 5 }
  globalThis.fetch = async (input, init) => {
    assert.equal(String(input), '/api/research')
    assert.equal(init?.method, 'POST')
    assert.deepEqual(JSON.parse(String(init?.body)), payload)
    return jsonResponse({
      report_id: 'r-123', query: payload.query, cancer_type: 'NSCLC',
      supporting_sources: [{ source_id: 'PMID:123', source_title: 'Study', source_type: 'paper', source_url: 'https://example.org', snippet: 'Evidence', relevance_score: 0.9 }],
      claims_and_citations: [{ claim_id: 'c1', claim: 'A sourced claim', nature: 'evidence', source_ids: ['PMID:123'], support_status: 'verified' }],
      limitations: ['Limited evidence'], final_summary: 'A cautious summary.', generation_metadata: { provider: 'ollama', model: 'qwen3:8b', validation: { status: 'passed' } },
      provider: 'ollama', model: 'qwen3:8b', is_test_fixture: false,
      persistence: 'persisted', created_at: '2026-12-03T10:00:00Z',
    })
  }
  const response = await researchQuery(payload, '/api')
  assert.equal(response.report_id, 'r-123')
  assert.equal(response.supporting_sources[0].source_id, 'PMID:123')
  assert.equal(response.claims_and_citations[0].support_status, 'verified')
  assert.equal(response.generation_metadata.model, 'qwen3:8b')
  assert.equal(response.persistence, 'persisted')
})

test('research API exposes validation, RAG, LLM and timeout errors without fallback output', async () => {
  for (const [status, code] of [[422, 'http_422'], [502, 'rag_error'], [503, 'llm_unavailable'], [504, 'rag_timeout']] as const) {
    globalThis.fetch = async () => jsonResponse({ detail: { code, message: `Backend says ${code}` } }, status)
    await assert.rejects(researchQuery({ query: 'question', cancer_type: 'HCC' }, '/api'),
      (error: unknown) => error instanceof ApiError && error.code === code && error.status === status)
  }
})

test('research report history lists saved items and handles store errors', async () => {
  globalThis.fetch = async (input) => {
    assert.equal(String(input), '/api/research-reports?limit=25&offset=0')
    return jsonResponse({ items: [{ report_id: 'r-1', query: 'question', cancer_type: 'HCC', created_at: '2026-12-03T10:00:00Z', is_test_fixture: true, provider: 'mock', model: 'mock-llm', source_count: 0 }], limit: 25, offset: 0 })
  }
  const history = await getResearchReports(25, 0, '/api')
  assert.equal(history.items[0].report_id, 'r-1')
  assert.equal(history.items[0].is_test_fixture, true)
  globalThis.fetch = async (input) => {
    assert.equal(String(input), '/api/research-reports/r-1')
    return jsonResponse({ report_id: 'r-1', query: 'question', cancer_type: 'HCC', created_at: '2026-12-03T10:00:00Z', is_test_fixture: true, provider: 'mock', model: 'mock-llm', supporting_sources: [], citation_validation: { status: 'fixture' }, report: { report_id: 'r-1', query: 'question', final_summary: 'saved fixture', supporting_sources: [], claims_and_citations: [], limitations: [], generation_metadata: {}, is_test_fixture: true, persistence: 'persisted', created_at: '2026-12-03T10:00:00Z' } })
  }
  const saved = await getSavedResearchReport('r-1', '/api')
  assert.equal(saved.report.final_summary, 'saved fixture')
  assert.equal(saved.report.is_test_fixture, true)
  for (const [status, detail] of [[404, 'research_report_not_found'], [503, 'research_report_store_unavailable']] as const) {
    globalThis.fetch = async () => jsonResponse({ error: { code: detail, message: detail }, status_code: status }, status)
    await assert.rejects(getSavedResearchReport('missing-id', '/api'),
      (error: unknown) => error instanceof ApiError && error.status === status && error.code === detail)
  }
})

test('ML analysis-report lookup remains on the existing analysis ID endpoint', async () => {
  globalThis.fetch = async (input) => {
    assert.equal(String(input), '/api/reports/analysis-123')
    return jsonResponse({ analysis_id: 'analysis-123', status: 'completed', prediction: null, report: { summary: 'Stored analysis', is_test_fixture: true } })
  }
  const report = await getAnalysisReport('analysis-123', '/api')
  assert.equal(report.analysis_id, 'analysis-123')
  assert.equal(report.report?.summary, 'Stored analysis')
})

test('mock model responses are distinguished from genuine model output', () => {
  assert.equal(isTestFixture('mock-xgboost_pairwise'), true)
  assert.equal(isTestFixture('xgboost_pairwise'), false)
  assert.equal(isTestFixture('xgboost_pairwise', true), true)
})
