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
const { ExpressionAnalysisResult } = await vite.ssrLoadModule('/src/pages/ExpressionAnalysis.tsx')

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
})
