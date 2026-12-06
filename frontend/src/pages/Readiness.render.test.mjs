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
const { overviewPipeline, statusLabel } = await vite.ssrLoadModule('/src/services/datasetReadiness.ts')
const { ModelAvailabilityNotice } = await vite.ssrLoadModule('/src/components/ModelAvailabilityNotice.tsx')

after(async () => {
  await vite.close()
})

const hccMetadata = {
  indication: 'HCC',
  dataset_id: 'GSE156625',
  name: 'Hepatocellular carcinoma',
  description: 'Canonical HCC dataset',
  status: 'available',
  dataset_file: 'data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad',
  dataset_available: true,
  metadata_source: 'data/processed/experiments/hcc_canonical/qc_hcc_canonical.json',
  processing_status_source: null,
  metadata_available: true,
  metrics: {},
  processing_stages: { clustering: 'unverified' },
  processing_stage_details: {
    clustering: 'The canonical checkpoint has no clustering graph. A separate legacy artifact records 29 author-provided Louvain clusters; they are not part of the canonical artifact.',
  },
  clustering_source_evidence: {
    status: 'source_recorded',
    artifact: 'data/processed/hcc.h5ad',
    algorithm: 'author-provided Louvain',
    cluster_count: 29,
    reused_in_canonical_artifact: false,
    note: 'Separate source artifact',
  },
  pairwise_evaluation: {
    status: 'unverified',
    evaluation_available: false,
    artifact: 'data/processed/hcc_v2/artifact_manifest.json',
    training_readiness: 'BLOCKED',
    training_reason: 'the two eligible HCC target-pair groups both have stage_rank 2; there are zero unequal-rank comparisons',
    feature_pair_row_count: 9,
    reason: 'The HCC manifest records 9 feature-pair rows and training BLOCKED because the two eligible target-pair groups both have stage_rank 2; there are zero unequal-rank comparisons. It records no clinical labels, pairwise training table, or model; therefore no indication-specific evaluation is verified.',
  },
  feature_store: {
    status: 'review_required',
    available: true,
    technical_completeness_status: 'complete',
    scientific_validation_status: 'review_required',
    row_count: 9,
    complete_rows: 9,
    incomplete_rows: 0,
    missing_features: [],
    review_reasons: [
      'The legacy generator and per-feature provenance cannot reproduce the stored values.',
      'Target-specific use of source-mapped lineages remains unreviewed.',
    ],
  },
}

test('HCC pipeline distinguishes canonical clustering from separate source clusters', () => {
  const steps = overviewPipeline('HCC', hccMetadata)
  const clustering = steps.find((step) => step.name === 'Clustering')

  assert.equal(clustering.status, 'unverified')
  assert.match(clustering.detail, /canonical checkpoint has no clustering graph/)
  assert.match(clustering.detail, /29 author-provided Louvain clusters/)
  assert.match(clustering.detail, /not part of the canonical artifact/)
})

test('clustering readiness labels preserve the computational versus biological distinction', () => {
  assert.equal(statusLabel('unavailable'), 'Unavailable')
  assert.equal(statusLabel('computed_unvalidated'), 'Computed but not validated')
  assert.equal(statusLabel('validated_computational'), 'Validated computationally')
  assert.equal(
    statusLabel('not_independently_validated'),
    'Biological interpretation not independently validated',
  )
})

test('validated computational clustering is shown with its result detail', () => {
  const validatedMetadata = {
    ...hccMetadata,
    processing_stages: { clustering: 'validated_computational' },
    processing_stage_details: {
      clustering: 'Separate reproducible clustering artifact: 21 clusters over 73589 cells. Validated computationally only; biological interpretation not independently validated.',
    },
  }
  const steps = overviewPipeline('HCC', validatedMetadata)
  const clustering = steps.find((step) => step.name === 'Clustering')

  assert.equal(clustering.status, 'validated_computational')
  assert.match(clustering.detail, /21 clusters/)
  assert.match(clustering.detail, /not independently validated/)
})

test('HCC feature readiness separates numeric completeness from scientific review', () => {
  const steps = overviewPipeline('HCC', hccMetadata)
  const featureStore = steps.find((step) => step.name === 'Indication-specific feature store')

  assert.equal(featureStore.status, 'review_required')
  assert.match(featureStore.detail, /Technical completeness: Complete \(9\/9 rows\)/)
  assert.match(featureStore.detail, /Scientific validation: Review required/)
  assert.match(featureStore.detail, /legacy generator and per-feature provenance/)
})

test('HCC pairwise evaluation remains unverified and no-model notice remains explicit', () => {
  const steps = overviewPipeline('HCC', hccMetadata)
  const evaluation = steps.find((step) => step.name === 'Pairwise model evaluation')
  const notice = renderToStaticMarkup(createElement(ModelAvailabilityNotice))

  assert.equal(evaluation.status, 'unverified')
  assert.match(evaluation.detail, /zero unequal-rank comparisons/)
  assert.match(evaluation.detail, /9 feature-pair rows/)
  assert.match(evaluation.detail, /no clinical labels, pairwise training table, or model/)
  assert.match(evaluation.detail, /no indication-specific evaluation is verified/)
  assert.match(notice, /No genuine trained XGBoost artifact is present/)
  assert.match(notice, /no model predictions, rankings, or evaluation metrics/)
})
