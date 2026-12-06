import assert from 'node:assert/strict'
import { afterEach, test } from 'node:test'
import {
  analyzeTargetPair,
  analyzeExpression,
  ApiError,
  getFeatureStores,
  getCandidateTargets,
  getDatasetMetadata,
  getDatasetSampleMetadata,
  getDatasetClustering,
  filterDatasetSampleRecords,
  getDatasetGeneCoverage,
  getAnalysisReport,
  getResearchReports,
  getSavedResearchReport,
  getIndicationAvailability,
  isTestFixture,
  rankTargetPairs,
  selectDatasetMetadata,
  researchQuery,
  type FeatureStoresResponse,
} from './api.ts'
import { buildResearchReportDisplay, classifyResearchClaim } from './researchReportDisplay.ts'
import { describeMlReadinessError } from './mlReadiness.ts'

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

test('feature store API rejects an HTML page served by a misrouted proxy', async () => {
  globalThis.fetch = async () => new Response('<html>Frontend</html>', {
    headers: { 'Content-Type': 'text/html' },
  })

  await assert.rejects(getFeatureStores('/api'),
    (error: unknown) => error instanceof ApiError && error.code === 'invalid_api_response')
})

test('candidate target API keeps the draft registry explicitly unapproved', async () => {
  globalThis.fetch = async (input) => {
    assert.equal(String(input), 'http://backend/api/target-candidates')
    return jsonResponse({
      source: 'docs/target_universe/target_universe_draft_v3.csv',
      universe_version: 'draft_v3',
      approval_status: 'pending_scientific_approval',
      scientifically_approved: false,
      gene_coverage_verified: false,
      items: [{ gene_symbol: 'CD274', status: 'proposed_unapproved' }],
    })
  }

  const response = await getCandidateTargets('http://backend/api')
  assert.equal(response.scientifically_approved, false)
  assert.equal(response.gene_coverage_verified, false)
  assert.equal(response.items[0]?.status, 'proposed_unapproved')
  assert.equal(response.universe_version, 'draft_v3')
})

test('dataset metadata requests and selected-page mapping stay indication-specific', async () => {
  const metrics = { NSCLC: 208505, PDAC: 200000, HNSCC: 143441, HCC: 73589 } as const
  for (const indication of ['NSCLC', 'PDAC', 'HNSCC', 'HCC'] as const) {
    globalThis.fetch = async (input) => {
      assert.equal(String(input), `http://backend/api/datasets/${indication}`)
      return jsonResponse({
        indication,
        dataset_id: `GSE-${indication}`,
        name: `${indication} dataset`,
        description: `${indication} description`,
        status: 'available',
        dataset_file: `data/${indication}.h5ad`,
        dataset_available: true,
        metadata_source: `data/${indication}.json`,
        processing_status_source: `data/${indication}.json`,
        metadata_available: true,
        metrics: { cell_count: metrics[indication] },
        processing_stages: {},
        feature_store: { status: 'complete', available: true, row_count: 1, complete_rows: 1, incomplete_rows: 0, missing_features: [] },
        ...(indication === 'PDAC' ? {
          preprocessing_readiness: {
            status: 'incomplete',
            source_matrix: { archive: 'data/raw/GSE205013_RAW.tar', archive_available: true, complete_sample_triplets: 27, gene_rows_per_sample: 36601, unique_gene_ids: 36601, feature_tables_identical_across_samples: true, counts_scanned_for_nonzero_target_expression: false, note: 'metadata only' },
            target_genes: { target_universe: 'docs/target_universe/target_universe_draft_v3.csv', required_target_count: 64, source_feature_symbol_coverage: 64, source_feature_coverage_status: 'mapped', current_2000_hvg_checkpoint_retained: 22, current_2000_hvg_checkpoint_not_retained: 42, pdac_clinical_target_count: 5, pdac_clinical_targets_in_current_hvg: 1, pdac_clinical_targets_not_in_current_hvg: 4, clinical_target_genes: ['CD274', 'CTLA4', 'ERBB2', 'ERBB3', 'PDCD1'] },
            sample_metadata: { status: 'missing_local_manifest', sample_ids_present: 27, sample_ids_classified_locally: 0, required_fields: [], reason: 'classification missing', recommended_policy: 'primary_pre_treatment', policy_enforced: false },
            cell_annotations: { status: 'review_required', reason: 'no verified annotations' },
            normal_reference: { status: 'unavailable', reason: 'missing', safety_score_status: 'unavailable' },
            feature_store: { status: 'unavailable', code: 'feature_store_unavailable', message: 'No PDAC store.' },
            next_dependencies: [],
          },
        } : {}),
      })
    }
    const metadata = await getDatasetMetadata(indication, 'http://backend/api')
    assert.equal(metadata.indication, indication)
    assert.equal(selectDatasetMetadata(indication, metadata)?.metrics.cell_count, metrics[indication])
    assert.equal(selectDatasetMetadata('NSCLC', metadata)?.indication, indication === 'NSCLC' ? 'NSCLC' : undefined)
    if (indication === 'PDAC') {
      assert.equal(metadata.preprocessing_readiness?.target_genes.source_feature_symbol_coverage, 64)
      assert.equal(metadata.preprocessing_readiness?.sample_metadata.status, 'missing_local_manifest')
    }
  }
})

test('clustering endpoint exposes computational status without upgrading biological interpretation', async () => {
  for (const status of ['unavailable', 'computed_unvalidated', 'validated_computational'] as const) {
    globalThis.fetch = async (input) => {
      assert.equal(String(input), 'http://backend/api/datasets/HCC/clustering')
      return jsonResponse({
        indication: 'HCC',
        status,
        status_label: status,
        available: status !== 'unavailable',
        report_present: status !== 'unavailable',
        cluster_count: status === 'unavailable' ? null : 21,
        cell_count: status === 'unavailable' ? null : 73589,
        metrics: { determinism_ari: 1.0, seed_stability_ari: 0.741 },
        biological_interpretation: {
          status: 'not_independently_validated',
          cell_type_labels_provided: false,
          note: 'Cluster IDs are not validated cell types.',
        },
        ...(status === 'unavailable' ? { reason: 'No clustering report is available.' } : {}),
      })
    }

    const clustering = await getDatasetClustering('HCC', 'http://backend/api')
    assert.equal(clustering.status, status)
    assert.equal(clustering.biological_interpretation.status, 'not_independently_validated')
    assert.equal(clustering.biological_interpretation.cell_type_labels_provided, false)
    if (status === 'unavailable') {
      assert.equal(clustering.available, false)
      assert.match(clustering.reason ?? '', /No clustering report/)
    } else {
      assert.equal(clustering.cluster_count, 21)
    }
  }
})

test('selected dataset mapping never reuses metadata from the previous indication', () => {
  const stale = {
    indication: 'PDAC' as const,
    dataset_id: 'GSE205013',
    name: 'PDAC dataset',
    description: 'Pancreatic dataset',
    status: 'available' as const,
    dataset_file: 'data/pdac_200k.h5ad',
    dataset_available: true,
    metadata_source: 'data/pdac.json',
    processing_status_source: 'data/pdac.json',
    metadata_available: true,
    metrics: { cell_count: 200000, sample_count: 27 },
    processing_stages: {},
    feature_store: { status: 'unavailable' as const, available: false, row_count: 0, complete_rows: 0, incomplete_rows: 0, missing_features: [] },
  }
  for (const indication of ['NSCLC', 'HNSCC', 'HCC'] as const) {
    assert.equal(selectDatasetMetadata(indication, stale), null)
  }
})

test('sample metadata API preserves verified sample, library, specimen and source-group semantics', async () => {
  const fixtures = {
    NSCLC: {
      indication: 'NSCLC', record_label: 'sample', identifier_label: 'Sample ID', metadata_label: 'Sample origin',
      source_artifact: 'data/processed/nsclc.h5ad',
      records: [{ identifier: 'sample-1', metadata: 'primary tumor' }], record_count: 58,
      unique_patient_count: null, missing_identifier_rows: 0, missing_metadata_count: 0, status: 'complete',
    },
    HCC: {
      indication: 'HCC', record_label: 'specimen', identifier_label: 'Specimen ID', metadata_label: 'Patient/group label',
      source_artifact: 'data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad',
      records: [{ identifier: 'section-1', metadata: 'patient-1' }], record_count: 58,
      unique_patient_count: 15, missing_identifier_rows: 0, missing_metadata_count: 0, status: 'complete',
    },
    PDAC: {
      indication: 'PDAC', record_label: 'sample', identifier_label: 'GEO sample ID / study sample',
      metadata_label: 'Processing batch (`sample` field)', metadata_available: true, metadata_value_count: 3,
      source_artifact: 'data/processed/experiments/pdac_200k.h5ad',
      record_note: 'Sample IDs are not patient labels.',
      records: [{ identifier: 'GSM1', metadata: 'batch-a' }], record_count: 27,
      unique_patient_count: null, missing_identifier_rows: 0, missing_metadata_count: 0, status: 'complete',
    },
    HNSCC: {
      indication: 'HNSCC', record_label: 'library', identifier_label: 'GEO library/sample ID',
      metadata_label: 'Tissue/fraction annotation is not stored', metadata_available: false, metadata_value_count: null,
      source_artifact: 'data/processed/hnscc.h5ad',
      record_note: 'Library IDs are not tumor/normal labels or patient counts.',
      records: [{ identifier: 'GSM1', metadata: null }], record_count: 51,
      unique_patient_count: null, missing_identifier_rows: 0, missing_metadata_count: 0, status: 'complete',
    },
  } as const
  for (const indication of ['NSCLC', 'HCC', 'PDAC', 'HNSCC'] as const) {
    globalThis.fetch = async (input) => {
      assert.equal(String(input), `http://backend/api/datasets/${indication}/samples`)
      return jsonResponse(fixtures[indication])
    }
    const response = await getDatasetSampleMetadata(indication, 'http://backend/api')
    assert.equal(response.record_count, fixtures[indication].record_count)
    assert.equal(response.records[0].metadata, fixtures[indication].records[0].metadata)
    assert.equal(response.record_label, fixtures[indication].record_label)
    assert.equal(response.unique_patient_count, indication === 'HCC' ? 15 : null)
    if (indication === 'HCC') {
      assert.equal(response.source_artifact, 'data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad')
      assert.equal(response.unique_patient_count, 15)
      assert.equal(response.metadata_label, 'Patient/group label')
    }
  }
})

test('dataset gene coverage API preserves indication and pending-approval scope', async () => {
  for (const indication of ['PDAC', 'HNSCC', 'HCC'] as const) {
    globalThis.fetch = async (input) => {
      assert.equal(String(input), `http://backend/api/datasets/${indication}/target-gene-coverage`)
      return jsonResponse({
        indication,
        dataset_accession: indication === 'PDAC' ? 'GSE205013' : indication === 'HCC' ? 'GSE156625' : 'GSE164690',
        expression_artifact: indication === 'PDAC'
          ? 'data/processed/experiments/pdac_200k.h5ad'
          : indication === 'HCC'
            ? 'data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad'
            : 'data/processed/hnscc_leiden.h5ad',
        gene_identifier_format: 'verified fixture identifier mapping',
        feature_count: 2000,
        candidate_catalogue: 'docs/target_universe/target_universe_draft_v3.csv',
        candidate_catalogue_status: 'pending_scientific_approval',
        candidate_count: 64,
        available_count: 1,
        available_target_symbols: ['CTLA4'],
        unavailable_target_symbols: ['CD274'],
        ambiguous_target_symbols: {},
        coverage_scope: 'Presence only; not evidence of expression or target approval.',
      })
    }
    const response = await getDatasetGeneCoverage(indication, 'http://backend/api')
    assert.equal(response.indication, indication)
    assert.equal(response.candidate_catalogue_status, 'pending_scientific_approval')
    assert.deepEqual(response.available_target_symbols, ['CTLA4'])
    assert.match(response.coverage_scope, /not evidence of expression/)
  }
})

test('sample record filter matches identifiers and available annotations without inventing missing metadata', () => {
  const records = [
    { identifier: 'GSM-P01', metadata: 'batch-2' },
    { identifier: 'GSM-P02', metadata: null },
  ]
  assert.deepEqual(filterDatasetSampleRecords(records, 'gsm-p02'), [records[1]])
  assert.deepEqual(filterDatasetSampleRecords(records, 'BATCH-2'), [records[0]])
  assert.deepEqual(filterDatasetSampleRecords(records, 'unknown'), [])
  assert.equal(filterDatasetSampleRecords(records, '').length, 2)
})

test('sample metadata API exposes backend errors without hiding their code', async () => {
  globalThis.fetch = async () => jsonResponse({
    error: { code: 'sample_metadata_unavailable', message: 'Dataset file is unavailable.' },
  }, 503)
  await assert.rejects(
    getDatasetSampleMetadata('HCC', 'http://backend/api'),
    (error: unknown) => error instanceof ApiError
      && error.code === 'sample_metadata_unavailable'
      && error.status === 503,
  )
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

test('expression analysis uses a separate endpoint and preserves unavailable states', async () => {
  const payload = { indication: 'PDAC' as const, target1: 'CD274', target2: 'CTLA4' }
  globalThis.fetch = async (input, init) => {
    assert.equal(String(input), 'http://backend/api/expression-analysis')
    assert.equal(init?.method, 'POST')
    assert.deepEqual(JSON.parse(String(init?.body)), payload)
    return jsonResponse({
      status: 'unavailable',
      readiness_status: 'blocked',
      disclaimer: 'Descriptive biological analysis — not a clinical prediction.',
      indication: 'PDAC',
      dataset_accession: 'GSE205013',
      target1: 'CD274',
      target2: 'CTLA4',
      population_context: 'Unavailable',
      expression_unit: 'mean log1p normalized expression',
      biological_group_unit: 'patient',
      biological_group_count: 0,
      specimen_count: 0,
      source_specimen_count: null,
      excluded_specimen_count: null,
      available_analyses: [],
      unavailable_analyses: [{ analysis: 'expression', reason: 'No validated sample manifest.' }],
      provenance: {},
      patient_records: [],
      limitations: ['No values were fabricated.'],
    })
  }
  const result = await analyzeExpression(payload, 'http://backend/api')
  assert.equal(result.status, 'unavailable')
  assert.equal(result.readiness_status, 'blocked')
  assert.equal(result.patient_records.length, 0)
  assert.match(result.unavailable_analyses[0].reason, /manifest/)
})

test('expression requests preserve the selected indication when switching datasets', async () => {
  const seen: string[] = []
  globalThis.fetch = async (_input, init) => {
    const body = JSON.parse(String(init?.body))
    seen.push(body.indication)
    return jsonResponse({
      status: 'available', readiness_status: 'review_required', indication: body.indication,
      dataset_accession: body.indication === 'HCC' ? 'GSE156625' : 'GSE205013',
      target1: body.target1, target2: body.target2, population_context: 'Source-labeled cells',
      expression_unit: 'log1p normalized expression', biological_group_unit: 'source group',
      biological_group_count: 1, specimen_count: 2, source_specimen_count: 2,
      excluded_specimen_count: 0, available_analyses: ['expression'], unavailable_analyses: [],
      provenance: {}, patient_records: [], limitations: [],
    })
  }

  await analyzeExpression({ indication: 'HCC', target1: 'CTLA4', target2: 'CD274' }, '/api')
  await analyzeExpression({ indication: 'PDAC', target1: 'CTLA4', target2: 'CD274' }, '/api')

  assert.deepEqual(seen, ['HCC', 'PDAC'])
})

test('HCC and NSCLC descriptive expression requests use no ML or ranking endpoint', async () => {
  for (const indication of ['HCC', 'NSCLC'] as const) {
    let calls = 0
    globalThis.fetch = async (input, init) => {
      calls += 1
      assert.equal(new URL(String(input), 'http://frontend').pathname, '/api/expression-analysis')
      assert.equal(init?.method, 'POST')
      const body = JSON.parse(String(init?.body))
      assert.equal(body.indication, indication)
      return jsonResponse({
        status: 'available', readiness_status: 'review_required', indication,
        dataset_accession: indication === 'HCC' ? 'GSE156625' : 'GSE131907',
        target1: 'CD274', target2: 'CTLA4', population_context: 'Persisted source mask',
        expression_unit: 'log1p normalized expression', biological_group_unit: 'patient',
        biological_group_count: 1, specimen_count: 2, source_specimen_count: 2,
        excluded_specimen_count: 0, available_analyses: ['expression'], unavailable_analyses: [],
        provenance: {}, patient_records: [], limitations: [],
      })
    }
    const result = await analyzeExpression({ indication, target1: 'CD274', target2: 'CTLA4' }, '/api')
    assert.equal(result.status, 'available')
    assert.equal(calls, 1)
  }
})

test('ML readiness errors explain dataset blockers without exposing internal codes', () => {
  const result = describeMlReadinessError(
    new ApiError('internal machine code', 'feature_provenance_review_required', 503),
    'HCC',
    'ranking',
  )
  assert.match(result.title, /HCC ranking: review required/)
  assert.match(result.reason, /population annotations and specimen-to-patient provenance/)
  assert.equal(result.resultStatement, 'No model ranking was generated.')
  assert.match(result.descriptiveAccess, /separate descriptive workflow/)
  assert.doesNotMatch(`${result.title} ${result.reason}`, /feature_provenance_review_required|internal machine code/)
})

test('ML readiness summaries distinguish blocked dataset reasons for all indications', () => {
  const cases = [
    ['NSCLC', 'feature_provenance_review_required', /clinical-label policy/],
    ['PDAC', 'feature_store_unavailable', /normal-pancreas reference/],
    ['HNSCC', 'features_incomplete', /safety_score is missing/],
    ['HCC', 'feature_provenance_review_required', /specimen-to-patient provenance/],
  ] as const
  for (const [indication, code, reason] of cases) {
    const result = describeMlReadinessError(new ApiError('private detail', code, 503), indication, 'ranking')
    assert.match(result.title, new RegExp(indication))
    assert.match(result.reason, reason)
    assert.equal(result.resultStatement, 'No model ranking was generated.')
  }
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
  for (const indication of ['NSCLC', 'PDAC', 'HNSCC', 'HCC'] as const) {
    globalThis.fetch = async (input) => {
      const url = new URL(String(input), 'http://frontend')
      assert.equal(url.pathname, '/api/ranking')
      assert.deepEqual(url.searchParams.getAll('candidate'), ['CD274:CTLA4', 'PDCD1:CTLA4'])
      assert.equal(url.searchParams.get('indication'), indication)
      assert.equal(url.searchParams.get('top_k'), '2')
      return jsonResponse({ items: [], total: 0, source: 'caller-supplied' })
    }
    const result = await rankTargetPairs([
      { target1: 'CD274', target2: 'CTLA4' },
      { target1: 'PDCD1', target2: 'CTLA4' },
    ], indication, 2, '/api')
    assert.equal(result.total, 0)
    assert.deepEqual(result.items, [])
  }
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

test('ranking keeps the backend readiness error scoped to the requested indication', async () => {
  const cases = [
    { indication: 'NSCLC', code: 'model_unavailable', message: 'model artifact not found' },
    { indication: 'PDAC', code: 'feature_store_unavailable', message: 'PDAC feature store is unavailable' },
    { indication: 'HNSCC', code: 'features_incomplete', message: 'HNSCC feature data are incomplete' },
  ] as const
  for (const item of cases) {
    globalThis.fetch = async (input) => {
      assert.equal(new URL(String(input), 'http://frontend').searchParams.get('indication'), item.indication)
      return jsonResponse({
        error: { code: item.code, message: item.message, indication: item.indication },
        status_code: 503,
      }, 503)
    }
    await assert.rejects(
      rankTargetPairs([{ target1: 'CD274', target2: 'CTLA4' }], item.indication, 1, '/api'),
      (error: unknown) => error instanceof ApiError
        && error.code === item.code
        && error.status === 503
        && (error.details as { indication?: string }).indication === item.indication,
    )
  }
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
    assert.equal(String(input), '/api/research-reports?limit=5&offset=0')
    return jsonResponse({ items: [{ report_id: 'r-1', query: 'question', cancer_type: 'HCC', created_at: '2026-12-03T10:00:00Z', is_test_fixture: true, provider: 'mock', model: 'mock-llm', source_count: 0 }], limit: 5, offset: 0 })
  }
  const history = await getResearchReports(5, 0, '/api')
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

test('saved HCC research report ID is requested through the detail endpoint', async () => {
  const reportId = 'e0f9abfe-8620-4364-b35e-a5cbb79fd719'
  globalThis.fetch = async (input) => {
    assert.equal(String(input), `/api/research-reports/${reportId}`)
    return jsonResponse({
      report_id: reportId, query: 'CD274 + CTLA4', cancer_type: 'HCC', created_at: '2026-12-03T10:00:00Z',
      is_test_fixture: false, provider: 'ollama', model: 'qwen3:8b', supporting_sources: [],
      citation_validation: { status: 'warnings' },
      report: { report_id: reportId, query: 'CD274 + CTLA4', cancer_type: 'HCC', target_pair: { target1: 'CD274', target2: 'CTLA4' },
        final_summary: 'Persisted report', supporting_sources: [], claims_and_citations: [], limitations: [],
        generation_metadata: {}, is_test_fixture: false, persistence: 'persisted', created_at: '2026-12-03T10:00:00Z' },
    })
  }
  const saved = await getSavedResearchReport(reportId, '/api')
  assert.equal(saved.report_id, reportId)
  assert.equal(saved.report.target_pair?.target2, 'CTLA4')
})

test('research report display includes report sections, source links and validation warnings', () => {
  const view = buildResearchReportDisplay({
    report_id: 'r-1', query: 'CD274 + CTLA4', cancer_type: 'HCC',
    target_pair: { target1: 'CD274', target2: 'CTLA4' },
    final_summary: 'Executive summary.', evidence_summary: 'Supporting evidence.',
    biological_rationale: 'Biology.', mechanism: 'Mechanism.', clinical_evidence: 'Clinical evidence.',
    safety_considerations: 'Safety notes.', limitations: ['Study limitation.'],
    supporting_sources: [{ source_id: 'PMID:1', source_title: 'Study title', source_type: 'paper', source_url: 'https://example.org/study', snippet: 'A source snippet.', indication_relevance: 'direct', target_pair_relevance: 'direct', evidence_directness: 'direct', evidence_type: 'clinical_trial', evidence_types: ['clinical_trial'] }],
    claims_and_citations: [
      { claim_id: 'c1', claim: 'Supported evidence claim.', nature: 'evidence', evidence_scope: 'direct', indication_relevance: 'direct', target_pair_relevance: 'direct', evidence_directness: 'direct', evidence_type: 'clinical_trial', evidence_types: ['clinical_trial'], support_status: 'verified', source_ids: ['PMID:1'] },
      { claim_id: 'c2', claim: 'A quote mismatch.', nature: 'evidence', support_status: 'quote_mismatch', support_detail: 'Returned quote does not match.' },
      { claim_id: 'c3', claim: 'Possible explanation.', nature: 'hypothesis', support_status: 'unsupported' },
    ],
    provider: 'ollama', model: 'qwen3:8b', generation_metadata: {},
    citation_validation: { status: 'warnings', warnings: ['One quote mismatch.'] },
    ml_prediction_interpretation: null, prediction_information: null,
  })
  assert.equal(view.query, 'CD274 + CTLA4')
  assert.equal(view.indication, 'HCC')
  assert.equal(view.targetPair?.target1, 'CD274')
  assert.equal(view.provider, 'ollama')
  assert.equal(view.model, 'qwen3:8b')
  assert.deepEqual(view.sections.map(({ title }) => title), [
    'Executive summary', 'Supporting evidence', 'Biological rationale', 'Mechanism', 'Clinical evidence', 'Safety considerations',
  ])
  assert.equal(view.sources[0].source_url, 'https://example.org/study')
  assert.equal(view.sources[0].indication_relevance, 'direct')
  assert.equal(view.citationWarning, true)
  assert.ok(view.citationWarningDetails.some((message) => message.includes('quote mismatch')))
  assert.ok(view.citationWarningDetails.some((message) => message.includes('does not match')))
  assert.equal(view.claims[0].validation_label, 'Citation verified')
  assert.equal(view.claims[0].indication_relevance, 'direct')
  assert.equal(view.claims[0].target_pair_relevance, 'direct')
  assert.equal(view.claims[0].evidence_directness, 'direct')
  assert.equal(view.claims[0].evidence_type, 'clinical_trial')
  assert.equal(view.claims[1].validation_state, 'unverified')
  assert.match(view.claims[1].validation_label, /quote mismatch/i)
  assert.equal(view.claims[2].validation_state, 'hypothesis')
  assert.equal(view.hasMlPrediction, false)
})

test('legacy research reports without relevance and registry fields remain readable', () => {
  const view = buildResearchReportDisplay({
    report_id: 'legacy-1', query: 'PD-L1 + CTLA4', cancer_type: 'PDAC',
    final_summary: 'Saved report.', supporting_sources: [{
      source_id: 'NCT05149326', source_title: 'ENREACH-PDAC-01', source_type: 'trial-registry', snippet: 'Historical registry record.',
    }], claims_and_citations: [], limitations: [], generation_metadata: {},
  })
  assert.equal(view.sources[0].trial_status_as_of, undefined)
  assert.equal(view.sources[0].target_pair_relevance, undefined)
  assert.equal(view.query, 'PD-L1 + CTLA4')
  assert.equal(view.indication, 'PDAC')
})

test('saved report history carries and displays indication mismatch status', async () => {
  globalThis.fetch = async () => jsonResponse({ items: [{
    report_id: 'mismatch-1', query: 'CD274 + CTLA4 in HCC', cancer_type: 'PDAC',
    requested_cancer_type: 'PDAC', indication_consistency: {
      status: 'mismatch', requested: 'PDAC', stored: 'PDAC', report: 'PDAC', query_mentions: ['HCC'],
    }, created_at: null, is_test_fixture: false, source_count: 0,
  }], limit: 5, offset: 0 })
  const history = await getResearchReports(5, 0, '/api')
  assert.equal(history.items[0].indication_consistency?.status, 'mismatch')
  assert.deepEqual(history.items[0].indication_consistency?.query_mentions, ['HCC'])
})

test('research report display never exposes a partial ML prediction as complete', () => {
  const base = {
    report_id: 'r-1', query: 'question', final_summary: 'summary', supporting_sources: [],
    claims_and_citations: [], limitations: [], generation_metadata: {},
  }
  for (const report of [
    { ...base, ml_prediction_interpretation: 'interpretation', prediction_information: null },
    { ...base, ml_prediction_interpretation: null, prediction_information: { score: 0.5 } },
  ]) {
    assert.equal(buildResearchReportDisplay(report).hasMlPrediction, false)
  }
  assert.equal(classifyResearchClaim({ claim: 'Inference', nature: 'inference' }).validation_state, 'inference')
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
