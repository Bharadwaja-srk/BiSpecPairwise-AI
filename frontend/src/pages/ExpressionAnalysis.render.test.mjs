import assert from 'node:assert/strict'
import { after, test } from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

const vite = await createServer({
  configFile: 'vite.config.ts',
  appType: 'custom',
  logLevel: 'silent',
  server: { middlewareMode: true },
})
const { ExpressionAnalysis, ExpressionAnalysisResult } = await vite.ssrLoadModule('/src/pages/ExpressionAnalysis.tsx')
const { TargetAnalysis } = await vite.ssrLoadModule('/src/pages/TargetAnalysis.tsx')
const { buildPatientExpressionChartRows, filterExpressionGroups } = await vite.ssrLoadModule('/src/services/expressionCharts.ts')
const { DatasetSampleMetric } = await vite.ssrLoadModule('/src/components/DatasetSampleMetric.tsx')

after(async () => {
  await vite.close()
})

const unavailable = {
  status: 'unavailable',
  readiness_status: 'blocked',
  disclaimer: 'Descriptive biological analysis — not a clinical prediction.',
  indication: 'PDAC',
  dataset_accession: 'GSE205013',
  target1: 'CD274',
  target2: 'CTLA4',
  population_context: 'No validated analytical population is available.',
  expression_unit: 'mean normalized log1p expression',
  biological_group_unit: 'patient',
  biological_group_count: 0,
  specimen_count: 0,
  source_specimen_count: null,
  excluded_specimen_count: null,
  available_analyses: [],
  unavailable_analyses: [{ analysis: 'expression', reason: 'Sample manifest and cell annotation are not validated.' }],
  provenance: {},
  patient_records: [],
  limitations: ['No expression value was fabricated.'],
}

test('unavailable result renders an explicit reason and no prediction language', () => {
  const html = renderToStaticMarkup(createElement(ExpressionAnalysisResult, { result: unavailable }))
  assert.match(html, /Unavailable/)
  assert.match(html, /Sample manifest and cell annotation are not validated/)
  assert.match(html, /Descriptive biological analysis/)
  assert.match(html, /No expression value was fabricated/)
  assert.doesNotMatch(html, /XGBoost prediction|clinical probability|model score/i)
})

test('available patient result renders patient group, units, provenance and unavailable co-expression', () => {
  const result = {
    ...unavailable,
    status: 'available',
    readiness_status: 'review_required',
    indication: 'HCC',
    dataset_accession: 'GSE156625',
    target1: 'CD274',
    target2: 'CTLA4',
    biological_group_unit: 'patientno',
    biological_group_count: 1,
    specimen_count: 2,
    source_specimen_count: 58,
    excluded_specimen_count: 56,
    available_analyses: ['expression', 'tumor_reference'],
    unavailable_analyses: [{ analysis: 'coexpression', reason: 'No validated same-cell values are available.' }],
    provenance: { artifact_manifest: 'data/processed/hcc_v2/artifact_manifest.json' },
    patient_records: [{
      biological_group_id: 'P1',
      tumor_specimens: ['P1_T1'],
      reference_specimens: ['P1_N'],
      tumor_geo_accessions: [],
      reference_geo_accessions: [],
      tumor_cell_count: 100,
      reference_cell_count: 50,
      target_expression: [{
        gene: 'CD274', tumor_mean_log1p: 0.12,
        reference_mean_log1p: 0.03, tumor_minus_reference_log1p: 0.09,
      }],
      coexpression_fraction: null,
      missing_measurements: [],
    }],
  }
  const html = renderToStaticMarkup(createElement(ExpressionAnalysisResult, { result }))
  assert.match(html, /P1/)
  assert.match(html, /P1_T1/)
  assert.match(html, /P1_N/)
  assert.match(html, /0\.12000/)
  assert.match(html, /coexpression unavailable/)
  assert.match(html, /No validated same-cell values are available/)
  assert.match(html, /artifact_manifest/)
  assert.match(html, /Patient group summaries/)
  assert.match(html, /Cell-type comparisons/)
})

test('on-demand HCC result renders gene summaries, co-detection, observations, provenance and limits', () => {
  const result = {
    ...unavailable,
    status: 'available',
    readiness_status: 'review_required',
    indication: 'HCC',
    dataset_accession: 'GSE156625',
    target1: 'CTLA4',
    target2: 'CD274',
    population_context: 'All cells in source-labeled tumor and matched adjacent-normal specimens; no lineage selection.',
    expression_unit: 'mean per-cell natural-log1p expression after library-size normalization to 10,000',
    coexpression_definition: 'Fraction of tumor cells with both raw UMI counts > 0; RNA co-detection is not protein co-expression.',
    biological_group_unit: 'source patientno',
    biological_group_count: 2,
    group_record_label: 'Patient group',
    record_count_label: 'Source specimens',
    group_mean_label: 'Tumor mean',
    group_expression_definition: 'Per-patient arithmetic mean of per-cell log1p-normalized values.',
    specimen_count: 4,
    source_specimen_count: 5,
    excluded_specimen_count: 1,
    available_analyses: ['expression', 'coexpression', 'tumor_reference'],
    unavailable_analyses: [],
    provenance: {
      expression_artifact: 'data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad',
      normalization: 'per-cell library-size scaling to 10,000 followed by natural log1p',
      measurement_levels: 'cell-level RNA detection; specimen-level means',
    },
    patient_records: [
      {
        biological_group_id: 'P1',
        tumor_specimens: ['P1_T1'],
        reference_specimens: ['P1_N'],
        tumor_geo_accessions: [],
        reference_geo_accessions: [],
        tumor_cell_count: 2,
        reference_cell_count: 1,
        target_expression: [
          { gene: 'CTLA4', tumor_mean_log1p: 4.258, reference_mean_log1p: 9.21, tumor_minus_reference_log1p: -4.952, group_mean_log1p: null },
          { gene: 'CD274', tumor_mean_log1p: 8.864, reference_mean_log1p: 0, tumor_minus_reference_log1p: 8.864, group_mean_log1p: null },
        ],
        coexpression_fraction: 0.5,
        missing_measurements: [],
      },
      {
        biological_group_id: 'P2',
        tumor_specimens: ['P2_T1'],
        reference_specimens: ['P2_N'],
        tumor_geo_accessions: [],
        reference_geo_accessions: [],
        tumor_cell_count: 1,
        reference_cell_count: 1,
        target_expression: [
          { gene: 'CTLA4', tumor_mean_log1p: 0, reference_mean_log1p: 8.517, tumor_minus_reference_log1p: -8.517, group_mean_log1p: null },
          { gene: 'CD274', tumor_mean_log1p: 0, reference_mean_log1p: 8.517, tumor_minus_reference_log1p: -8.517, group_mean_log1p: null },
        ],
        coexpression_fraction: 0,
        missing_measurements: [],
      },
    ],
    limitations: [
      'RNA co-detection is same-cell transcript detection only; it is not protein co-expression, physical interaction, antibody engagement, efficacy, or safety.',
      'Draft candidate symbols and pairs remain PROPOSED CANDIDATES — NOT APPROVED.',
    ],
  }
  const html = renderToStaticMarkup(createElement(ExpressionAnalysisResult, { result }))
  assert.match(html, /Gene 1 · CTLA4/)
  assert.match(html, /Gene 2 · CD274/)
  assert.match(html, /Pair-level same-cell RNA co-detection/)
  assert.match(html, /0\.00% to 50\.00% across 2 patient groups/)
  assert.match(html, /4 used of 5 specimens/)
  assert.match(html, /hcc_raw_counts_73589x33694\.h5ad/)
  assert.match(html, /Measurement levels/)
  assert.match(html, /not protein co-expression/)
  assert.match(html, /PROPOSED CANDIDATES · NOT APPROVED|candidate/)
  assert.doesNotMatch(html, /XGBoost prediction|clinical probability|model score|pairwise ranking is available/i)
})

test('missing measurements are shown as unavailable and are never imputed', () => {
  const result = {
    ...unavailable,
    status: 'available',
    readiness_status: 'review_required',
    indication: 'HCC',
    dataset_accession: 'GSE156625',
    target1: 'CTLA4',
    target2: 'CD274',
    biological_group_count: 1,
    specimen_count: 2,
    source_specimen_count: 2,
    excluded_specimen_count: 0,
    available_analyses: ['expression'],
    unavailable_analyses: [],
    provenance: {},
    patient_records: [{
      biological_group_id: 'P1',
      tumor_specimens: ['P1_T1'],
      reference_specimens: ['P1_N'],
      tumor_geo_accessions: [],
      reference_geo_accessions: [],
      tumor_cell_count: 10,
      reference_cell_count: 8,
      target_expression: [
        { gene: 'CTLA4', tumor_mean_log1p: null, reference_mean_log1p: null, tumor_minus_reference_log1p: null, group_mean_log1p: null },
        { gene: 'CD274', tumor_mean_log1p: 0.12, reference_mean_log1p: null, tumor_minus_reference_log1p: null, group_mean_log1p: null },
      ],
      coexpression_fraction: null,
      missing_measurements: ['CTLA4'],
    }],
    limitations: [],
  }
  const html = renderToStaticMarkup(createElement(ExpressionAnalysisResult, { result }))
  assert.match(html, /Missing measurements are not imputed/)
  assert.match(html, /P1: CTLA4/)
  assert.match(html, /Unavailable/)
  assert.doesNotMatch(html, /CTLA4[^<]*0\.00000/)
})

test('chart rows preserve missing expression as null and use patient groups only', () => {
  const rows = buildPatientExpressionChartRows([{
    biological_group_id: 'P1',
    tumor_specimens: ['P1_T'],
    reference_specimens: ['P1_N'],
    tumor_geo_accessions: [],
    reference_geo_accessions: [],
    tumor_cell_count: 10,
    reference_cell_count: 8,
    target_expression: [
      { gene: 'CD274', tumor_mean_log1p: 0.12, reference_mean_log1p: null, tumor_minus_reference_log1p: null },
      { gene: 'CTLA4', tumor_mean_log1p: 0.04, reference_mean_log1p: 0.01, tumor_minus_reference_log1p: 0.03 },
    ],
    coexpression_fraction: null,
    missing_measurements: ['CD274 reference'],
  }])

  assert.deepEqual(rows, [{
    group: 'P1',
    CD274_tumor: 0.12,
    CTLA4_tumor: 0.04,
    CTLA4_reference: 0.01,
  }])
  assert.equal(rows.length, 1)
})

test('chart rows render per-sample means and tolerate legacy responses without new optional fields', () => {
  const rows = buildPatientExpressionChartRows([{
    biological_group_id: 'GSM1',
    target_expression: [
      { gene: 'CTLA4', group_mean_log1p: 0.42, tumor_mean_log1p: null, reference_mean_log1p: null, tumor_minus_reference_log1p: null },
      { gene: 'LAG3', group_mean_log1p: 0.18, tumor_mean_log1p: null, reference_mean_log1p: null, tumor_minus_reference_log1p: null },
    ],
  }])
  assert.deepEqual(rows, [{ group: 'GSM1', CTLA4_group: 0.42, LAG3_group: 0.18 }])

  const legacyRows = buildPatientExpressionChartRows([{
    biological_group_id: 'P1',
    target_expression: [{ gene: 'CD274', tumor_mean_log1p: 0.12, reference_mean_log1p: null, tumor_minus_reference_log1p: null }],
  }])
  assert.deepEqual(legacyRows, [{ group: 'P1', CD274_tumor: 0.12 }])
})

test('expression group filter selects only the requested source group', () => {
  const records = [
    { biological_group_id: 'GSM1', target_expression: [] },
    { biological_group_id: 'GSM2', target_expression: [] },
  ]
  assert.equal(filterExpressionGroups(records, 'all').length, 2)
  assert.deepEqual(filterExpressionGroups(records, 'GSM2'), [records[1]])
})

test('target selection view labels the draft universe unapproved and uses descriptive language', () => {
  const html = renderToStaticMarkup(createElement(ExpressionAnalysis, { indication: 'NSCLC', mode: 'target-pair' }))
  assert.match(html, /PROPOSED CANDIDATES · NOT APPROVED/)
  assert.match(html, /Explore available RNA evidence/)
  assert.match(html, /does not score or rank pairs/)
  assert.doesNotMatch(html, /Run ML analysis|clinical treatment ranking|Model score/i)
})

test('target pair explorer uses persisted descriptive expression and never requests ML ranking', () => {
  const html = renderToStaticMarkup(createElement(TargetAnalysis, { indication: 'PDAC' }))
  assert.match(html, /EXPLORATORY TARGET-PAIR VIEW/)
  assert.match(html, /PDAC/)
  assert.match(html, /Explore available RNA evidence/)
  assert.match(html, /PROPOSED CANDIDATES · NOT APPROVED/)
  assert.doesNotMatch(html, /Run ML analysis|prediction score|clinical ranking/i)
})

test('HNSCC target pair explorer preserves the selected indication and descriptive scope', () => {
  const html = renderToStaticMarkup(createElement(TargetAnalysis, { indication: 'HNSCC' }))
  assert.match(html, /HNSCC/)
  assert.match(html, /does not score or rank pairs/)
  assert.doesNotMatch(html, /tumor\/normal comparison is available/i)
})

test('HCC sample metric displays canonical specimen and source-group counts from the API', () => {
  const html = renderToStaticMarkup(createElement(DatasetSampleMetric, {
    indication: 'HCC',
    metadata: {
      indication: 'HCC',
      source_artifact: 'data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad',
      record_label: 'specimen',
      identifier_label: 'Specimen ID',
      metadata_label: 'Patient/group label',
      records: [],
      record_count: 58,
      unique_patient_count: 15,
      missing_identifier_rows: 0,
      missing_metadata_count: 0,
      status: 'complete',
    },
    loading: false,
    error: null,
  }))
  assert.match(html, /SOURCE SPECIMENS/)
  assert.match(html, /data-testid="dataset-sample-count">58</)
  assert.match(html, /15 source patient\/group labels, including HN1/)
  assert.match(html, /not an independent patient count/)
})

test('HCC sample metric explains metadata failures without falling back to cell counts', () => {
  const html = renderToStaticMarkup(createElement(DatasetSampleMetric, {
    indication: 'HCC',
    metadata: null,
    loading: false,
    error: { message: 'sample_metadata_unavailable: file not readable' },
    fallbackSampleCount: 73589,
  }))
  assert.match(html, /Unavailable/)
  assert.match(html, /sample_metadata_unavailable: file not readable/)
  assert.match(html, /hcc_bspai_2000hvg_pca50\.h5ad/)
  assert.doesNotMatch(html, />73589</)
})

test('PDAC sample metric displays source samples and distinguishes processing batches', () => {
  const html = renderToStaticMarkup(createElement(DatasetSampleMetric, {
    indication: 'PDAC',
    metadata: {
      indication: 'PDAC',
      source_artifact: 'data/processed/experiments/pdac_200k.h5ad',
      record_label: 'sample',
      identifier_label: 'GEO sample ID / study sample',
      metadata_label: 'Processing batch',
      metadata_available: true,
      metadata_value_count: 3,
      record_note: '27 source sample IDs; 3 processing batches, not patient labels.',
      records: [], record_count: 27, unique_patient_count: null,
      missing_identifier_rows: 0, missing_metadata_count: 0, status: 'complete',
    },
    loading: false, error: null,
  }))
  assert.match(html, /SOURCE SAMPLES/)
  assert.match(html, /data-testid="dataset-sample-count">27</)
  assert.match(html, /3 processing batches/)
})

test('HNSCC sample metric displays source libraries without patient or tissue claims', () => {
  const html = renderToStaticMarkup(createElement(DatasetSampleMetric, {
    indication: 'HNSCC',
    metadata: {
      indication: 'HNSCC',
      source_artifact: 'data/processed/hnscc.h5ad',
      record_label: 'library',
      identifier_label: 'GEO library/sample ID',
      metadata_label: 'Tissue/fraction annotation unavailable',
      metadata_available: false,
      metadata_value_count: null,
      record_note: '51 libraries; source tissue/fraction annotations are not stored.',
      records: [], record_count: 51, unique_patient_count: null,
      missing_identifier_rows: 0, missing_metadata_count: 0, status: 'complete',
    },
    loading: false, error: null,
  }))
  assert.match(html, /SOURCE LIBRARIES/)
  assert.match(html, /data-testid="dataset-sample-count">51</)
  assert.match(html, /not stored/)
})
