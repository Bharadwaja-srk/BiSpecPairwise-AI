
import { useCallback, useEffect, useState } from 'react'
import {
  Activity, BrainCircuit, ChartNoAxesCombined,
  ChevronLeft, CircleHelp, Database, Dna, FlaskConical,
  GitBranch, LayoutDashboard, Menu, Microscope, Network,
  Settings, ShieldCheck, Sparkles, Target, Workflow,
  ArrowUpRight, Clock3, CheckCircle2, CircleDashed,
  FileText, Bell, Layers3
} from 'lucide-react'
import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer,
  Tooltip, XAxis, YAxis, BarChart, Bar
} from 'recharts'
import { ModelEvaluation } from './pages/ModelEvaluation.tsx'
import { TargetAnalysis } from './pages/TargetAnalysis.tsx'
import { RAGAssistant } from './pages/RAGAssistant.tsx'
import { ResearchReports } from './pages/ResearchReports.tsx'
import {
  ApiError,
  getFeatureStores,
  getDatasetMetadata,
  getDatasetSampleMetadata,
  selectDatasetMetadata,
  INDICATIONS,
  type DatasetMetadata,
  type DatasetSampleMetadata,
  type FeatureStoresResponse,
  type Indication,
} from './services/api.ts'
import './App.css'

const navigation = [
  { title: 'WORKSPACE', items: [
    { name: 'Overview', icon: LayoutDashboard },
    { name: 'Dataset Explorer', icon: Database },
    { name: 'Preprocessing', icon: Workflow },
    { name: 'Feature Engineering', icon: Dna },
  ]},
  { title: 'MACHINE LEARNING', items: [
    { name: 'Pairwise Learning', icon: Network },
    { name: 'Model Evaluation', icon: ChartNoAxesCombined },
    { name: 'Target Analysis', icon: Target },
  ]},
  { title: 'INTELLIGENCE', items: [
    { name: 'GPT + RAG Assistant', icon: BrainCircuit },
    { name: 'Research Reports', icon: FileText },
  ]},
]

const expressionData = [
  { name: 'Jan', expression: 32 },
  { name: 'Feb', expression: 45 },
  { name: 'Mar', expression: 39 },
  { name: 'Apr', expression: 58 },
  { name: 'May', expression: 51 },
  { name: 'Jun', expression: 72 },
  { name: 'Jul', expression: 64 },
]

const modelData = [
  { name: 'LR', score: 72 },
  { name: 'RF', score: 81 },
  { name: 'GBDT', score: 85 },
  { name: 'XGBoost', score: 89 },
]

const PROCESSING_LABELS: Record<string, string> = {
  quality_control: 'Quality control',
  filtering: 'Data filtering',
  normalization: 'Normalization',
  hvg_selection: 'HVG selection',
  pca: 'PCA',
  clustering: 'Clustering',
}

function statusLabel(status: string): string {
  return ({ completed: 'Completed', complete: 'Complete', pending: 'Pending', incomplete: 'Incomplete', unavailable: 'Unavailable', unverified: 'Unverified', review_required: 'Review required', available: 'Available' } as Record<string, string>)[status] ?? 'Unverified'
}

function statusClass(status: string): string {
  return status === 'completed' || status === 'complete' || status === 'available' ? 'complete' : status === 'pending' ? 'pending' : 'unverified'
}

function overviewPipeline(indication: Indication, metadata: DatasetMetadata | null) {
  const current = selectDatasetMetadata(indication, metadata)
  const processing = current?.processing_stages ?? {}
  const entries = Object.entries(PROCESSING_LABELS).map(([key, name]) => ({
    name,
    detail: current ? `${current.name} · ${statusLabel(processing[key] ?? 'unverified')}` : 'Dataset metadata unavailable.',
    status: processing[key] ?? 'unverified',
  }))
  const storeStatus = current?.feature_store.status ?? 'unavailable'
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
    { name: 'Indication-specific feature store', detail: current ? `${current.feature_store.complete_rows}/${current.feature_store.row_count} complete rows${current.feature_store.missing_features.length ? ` · missing ${current.feature_store.missing_features.join(', ')}` : ''}` : 'Dataset metadata unavailable.', status: storeStatus },
    { name: 'Pairwise model evaluation', detail: 'Status not verified for this indication.', status: 'unverified' },
  ]
}

function Preprocessing({ indication, metadata }: { indication: Indication; metadata: DatasetMetadata | null }) {
  const current = selectDatasetMetadata(indication, metadata)
  const pdac = current?.preprocessing_readiness
  const stages = Object.entries(PROCESSING_LABELS).map(([key, name]) => ({
    name,
    detail: current ? `Status from ${current.processing_status_source ?? current.metadata_source ?? 'dataset metadata'}: ${statusLabel(current.processing_stages[key] ?? 'unverified')}` : 'Dataset metadata unavailable.',
    status: current?.processing_stages[key] ?? 'unverified',
  }))

  return (
    <div className="dataset-page">
      <section className="panel dataset-intro">
        <div className="panel-kicker">DATA PREPROCESSING</div>
        <h2>Single-cell RNA-seq preprocessing</h2>
        <p>{current ? `Processing metadata for ${current.name} (${current.dataset_id}).` : `Dataset metadata unavailable for ${indication}.`}</p>
      </section>

      <section className="panel dataset-file-panel">
        <div className="panel-kicker">PREPROCESSING PIPELINE</div>
        <h3>Processing stages</h3>

        {stages.map((stage, index) => (
          <div className="pipeline-step" key={stage.name}>
            <div className={`pipeline-marker ${statusClass(stage.status)}`}>
              {stage.status === 'completed'
                ? <CheckCircle2 size={17} />
                : <Clock3 size={16} />}
            </div>
            <div className="pipeline-copy">
              <strong>{index + 1}. {stage.name}</strong>
              <span>{stage.detail}</span>
            </div>
            <span className={`step-status ${statusClass(stage.status)}`}>{statusLabel(stage.status)}</span>
          </div>
        ))}
      </section>

      {pdac && <section className="panel dataset-file-panel">
        <div className="panel-kicker">PDAC READINESS</div>
        <h3>Target-preserving preprocessing inputs</h3>
        <p>
          The local 10x archive has {pdac.source_matrix.complete_sample_triplets} sample triplets and {pdac.source_matrix.gene_rows_per_sample.toLocaleString()} gene rows per sample. Source metadata maps {pdac.target_genes.source_feature_symbol_coverage}/{pdac.target_genes.required_target_count} audited symbols; this does not confirm nonzero counts for each target.
        </p>
        <div className="status-row"><span>Current HVG checkpoint</span><strong>{pdac.target_genes.current_2000_hvg_checkpoint_retained}/{pdac.target_genes.required_target_count} audited targets retained</strong></div>
        <div className="status-row"><span>Sample origin/treatment metadata</span><strong>{pdac.sample_metadata.sample_ids_classified_locally}/{pdac.sample_metadata.sample_ids_present} classified · {statusLabel(pdac.sample_metadata.status)}</strong></div>
        <p>{pdac.sample_metadata.reason}</p>
        <div className="status-row"><span>Cell-type annotation</span><strong>{statusLabel(pdac.cell_annotations.status)}</strong></div>
        <p>{pdac.cell_annotations.reason}</p>
        <div className="status-row"><span>Normal-pancreas reference / safety</span><strong>{statusLabel(pdac.normal_reference.status)} · safety {statusLabel(pdac.normal_reference.safety_score_status)}</strong></div>
        <p>{pdac.normal_reference.reason}</p>
        <div className="status-row"><span>Pathway inputs</span><strong>{pdac.pathway_resource.pdac_clinical_target_coverage}/{pdac.pathway_resource.pdac_clinical_target_count} PDAC targets · values not generated</strong></div>
        <div className="status-row"><span>Gene2Vec inputs</span><strong>{pdac.embedding_resource.pdac_clinical_target_coverage}/{pdac.embedding_resource.pdac_clinical_target_count} PDAC targets · values not generated</strong></div>
        <p>Expression-derived features remain unavailable until sample selection and cell-population annotations are verified.</p>
        <div className="status-row"><span>Genuine feature store / ranking</span><strong>{statusLabel(pdac.feature_store.status)} · {pdac.feature_store.code}</strong></div>
        <p>{pdac.feature_store.message}</p>
      </section>}

      <section className="panel dataset-note">
        <ShieldCheck size={20} />
        <div>
          <strong>Experiment status</strong>
          <p>Only stages recorded in the selected dataset metadata are marked complete. Unverified stages are not shown as running.</p>
        </div>
      </section>
    </div>
  )
}

function FeatureEngineering({ indication, metadata }: { indication: Indication; metadata: DatasetMetadata | null }) {
  const current = selectDatasetMetadata(indication, metadata)
  const features = [
    {
      name: 'Target Gene Expression',
      detail: 'Expression values of selected candidate target genes.',
    },
    {
      name: 'Positive Cell Proportion',
      detail: 'Proportion of cells expressing each candidate target.',
    },
    {
      name: 'Double-Positive Proportion',
      detail: 'Cells expressing both targets in a candidate pair.',
    },
    {
      name: 'Biological Annotations',
      detail: 'Safety and mechanism-related information for target analysis.',
    },
    {
      name: 'Feature Representation',
      detail: 'Prepare structured features for downstream pairwise learning.',
    },
  ]

  return (
    <div className="dataset-page">
      <section className="panel dataset-intro">
        <div className="panel-kicker">FEATURE ENGINEERING</div>
        <h2>From gene expression to research features</h2>
        <p>
          Explore the feature categories for {current?.name ?? indication}. Store availability is reported separately from model readiness.
        </p>
      </section>

      <section className="panel dataset-file-panel">
        <div className="panel-kicker">FEATURE PIPELINE</div>
        <h3>Feature store readiness</h3>
        <p>{current ? `${statusLabel(current.feature_store.status)} · ${current.feature_store.complete_rows} complete of ${current.feature_store.row_count} rows${current.feature_store.missing_features.length ? ` · missing: ${current.feature_store.missing_features.join(', ')}` : ''}` : 'Dataset metadata unavailable.'}</p>

        {features.map((feature, index) => (
          <div className="pipeline-step" key={feature.name}>
            <div className="pipeline-marker pending">
              <CircleDashed size={17} />
            </div>
            <div className="pipeline-copy">
              <strong>{index + 1}. {feature.name}</strong>
              <span>{feature.detail}</span>
            </div>
            <span className="step-status pending">Planned</span>
          </div>
        ))}
      </section>

      <section className="panel dataset-note">
        <ShieldCheck size={20} />
        <div>
          <strong>Research integrity</strong>
          <p>
            These are planned feature categories, not completed
            experimental outputs. Their values will be displayed
            after the feature-engineering pipeline is implemented
            and validated.
          </p>
        </div>
      </section>
    </div>
  )
}

function PairwiseLearning({ indication, metadata }: { indication: Indication; metadata: DatasetMetadata | null }) {
  const current = selectDatasetMetadata(indication, metadata)
  const stages = [
    {
      name: 'Candidate Target Selection',
      detail: `Identify candidate antigen targets for ${current?.name ?? indication}.`,
    },
    {
      name: 'Target Pair Generation',
      detail: 'Form possible combinations of two candidate targets.',
    },
    {
      name: 'Pairwise Feature Construction',
      detail: 'Represent each target combination using relevant biological features.',
    },
    {
      name: 'Pairwise Label Preparation',
      detail: 'Prepare comparison labels required by the pairwise learning approach.',
    },
    {
      name: 'Model Training',
      detail: 'Prepare pairwise data for downstream machine-learning models.',
    },
  ]

  return (
    <div className="dataset-page">
      <section className="panel dataset-intro">
        <div className="panel-kicker">PAIRWISE LEARNING</div>
        <h2>Learning from target combinations</h2>
        <p>
          Explore how candidate bispecific antibody target pairs
          can be represented and prepared for machine learning.
        </p>
      </section>

      <section className="panel dataset-file-panel">
        <div className="panel-kicker">PAIRWISE WORKFLOW</div>
        <h3>Learning pipeline</h3>

        {stages.map((stage, index) => (
          <div className="pipeline-step" key={stage.name}>
            <div className="pipeline-marker pending">
              <GitBranch size={17} />
            </div>
            <div className="pipeline-copy">
              <strong>{index + 1}. {stage.name}</strong>
              <span>{stage.detail}</span>
            </div>
            <span className="step-status pending">Planned</span>
          </div>
        ))}
      </section>

      <section className="panel dataset-note">
        <ShieldCheck size={20} />
        <div>
          <strong>Research status</strong>
          <p>
            This page describes the planned pairwise-learning workflow.
            Pairwise learning and evaluation status is unverified for {current?.name ?? indication}; no training result is shown here.
          </p>
        </div>
      </section>
    </div>
  )
}

interface DatasetRequestState {
  indication: Indication
  metadata: DatasetMetadata | null
  error: ApiError | null
  loading: boolean
}

function DatasetExplorer({ indication, metadata, loading, error, sampleMetadata, sampleLoading, sampleError }: {
  indication: Indication
  metadata: DatasetMetadata | null
  loading: boolean
  error: ApiError | null
  sampleMetadata: DatasetSampleMetadata | null
  sampleLoading: boolean
  sampleError: ApiError | null
}) {
  const current = selectDatasetMetadata(indication, metadata)
  const metricDefinitions = [
    { key: 'cell_count', label: 'Total cells', icon: Database },
    { key: 'gene_count', label: 'Genes / HVGs', icon: Dna },
    { key: 'sample_count', label: 'Samples', icon: Layers3 },
    { key: 'cluster_count', label: 'Clusters', icon: Network },
    { key: 'pca_components', label: 'PCA components', icon: Activity },
    { key: 'matrix_format', label: 'Matrix format', icon: Database },
    { key: 'matrix_dtype', label: 'Matrix type', icon: Activity },
  ] as const
  const datasetDetails = current
    ? metricDefinitions.flatMap((definition) => {
      const value = current.metrics[definition.key]
      return value === undefined ? [] : [{ ...definition, value: String(value) }]
    })
    : []

  return (
    <div className="dataset-page">
      <section className="panel dataset-intro">
        <div className="panel-kicker">DATASET EXPLORER</div>
        <h2>{current ? `${current.name} Dataset` : `${indication} Dataset`}</h2>
        <p>{current?.description ?? 'Dataset metadata unavailable.'}</p>
        {current && <div className="status-row"><span>Dataset identifier</span><strong>{current.dataset_id}</strong></div>}
      </section>

      {loading ? <section className="panel"><p>Loading dataset metadata…</p></section>
        : error ? <section className="panel api-alert error" role="alert"><strong>{error.code}</strong><span>{error.message}</span></section>
          : !current || !current.metadata_available || datasetDetails.length === 0
            ? <section className="panel"><p>Dataset metadata unavailable.</p></section>
            : <section className="metrics-grid">
        {datasetDetails.map((item) => {
          const Icon = item.icon

          return (
            <div className="metric-card" key={item.label}>
              <div className="metric-top">
                <span>{item.label.toUpperCase()}</span>
                <div className="metric-icon cyan">
                  <Icon size={18} />
                </div>
              </div>
              <div className="metric-value">{item.value}</div>
            </div>
          )
        })}
      </section>}

      {(indication === 'NSCLC' || indication === 'HCC') && (
        <section className="panel dataset-file-panel" aria-label={`${indication} sample metadata`}>
          <div className="panel-kicker">VERIFIED SAMPLE METADATA</div>
          <h3>{indication === 'HCC' ? 'Specimens and patients' : 'Samples and origins'}</h3>
          {sampleLoading ? <p>Loading sample metadata…</p>
            : sampleError ? <div className="api-alert error" role="alert"><strong>{sampleError.code}</strong><span>{sampleError.message}</span></div>
              : !sampleMetadata ? <p>Sample metadata unavailable.</p>
                : <>
                  <div className="status-row"><span>{sampleMetadata.record_label === 'specimen' ? 'Unique specimens' : 'Unique samples'}</span><strong>{sampleMetadata.record_count}</strong></div>
                  {sampleMetadata.unique_patient_count !== null && <div className="status-row"><span>Unique patients</span><strong>{sampleMetadata.unique_patient_count}</strong></div>}
                  {(sampleMetadata.missing_identifier_rows > 0 || sampleMetadata.missing_metadata_count > 0) && (
                    <p role="status">Incomplete metadata: {sampleMetadata.missing_identifier_rows} rows have no identifier; {sampleMetadata.missing_metadata_count} identifiers have at least one missing {sampleMetadata.metadata_label.toLowerCase()} value.</p>
                  )}
                  <div className="sample-metadata-list">
                    {sampleMetadata.records.map((record) => (
                      <div className="status-row" key={record.identifier}>
                        <span>{record.identifier}</span>
                        <strong>{record.metadata ?? 'Metadata unavailable'}</strong>
                      </div>
                    ))}
                  </div>
                </>}
        </section>
      )}

      <section className="panel dataset-file-panel">
        <div className="panel-kicker">DATASET CHECKPOINT</div>
        <h3>Current dataset file</h3>

        {current?.dataset_available ? <div className="dataset-file">
          <Database size={20} />
          <div>
            <strong>{current.dataset_file.split('/').at(-1)}</strong>
            <span>{current.dataset_file}</span>
          </div>
        </div> : <p>Dataset file unavailable.</p>}

        <div className="status-row"><span>Dataset status</span><strong>{current ? statusLabel(current.status) : 'Unavailable'}</strong></div>
        <div className="status-row"><span>Feature store</span><strong>{current ? `${statusLabel(current.feature_store.status)} · ${current.feature_store.complete_rows}/${current.feature_store.row_count} complete rows` : 'Unavailable'}</strong></div>
        {current?.processing_stages.pca && <div className="status-row"><span>PCA</span><strong>{statusLabel(current.processing_stages.pca)}</strong></div>}
      </section>

      <section className="panel dataset-note">
        <ShieldCheck size={20} />
        <div>
          <strong>Dataset integrity</strong>
          <p>
            Only metadata recorded for {indication} is shown. No matrix is loaded in this view.
          </p>
        </div>
      </section>
    </div>
  )
}
function App() {
  const [activePage, setActivePage] = useState('Overview')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [selectedIndication, setSelectedIndication] = useState<Indication>('PDAC')
  const [featureStores, setFeatureStores] = useState<FeatureStoresResponse | null>(null)
  const [datasetRequest, setDatasetRequest] = useState<DatasetRequestState>({
    indication: 'PDAC', metadata: null, error: null, loading: true,
  })
  const [sampleRequest, setSampleRequest] = useState<{
    indication: 'NSCLC' | 'HCC' | null
    metadata: DatasetSampleMetadata | null
    error: ApiError | null
    loading: boolean
  }>({ indication: null, metadata: null, error: null, loading: false })
  const [storesLoading, setStoresLoading] = useState(true)
  const [storesError, setStoresError] = useState<ApiError | null>(null)
  const [storesReloadKey, setStoresReloadKey] = useState(0)

  const refreshStores = useCallback(() => {
    setStoresLoading(true)
    setStoresError(null)
    setStoresReloadKey((key) => key + 1)
  }, [])

  useEffect(() => {
    let active = true
    getFeatureStores()
      .then((stores) => {
        if (active) setFeatureStores(stores)
      })
      .catch((cause: unknown) => {
        if (active) {
          setStoresError(cause instanceof ApiError
            ? cause
            : new ApiError('Could not load feature-store availability.', 'request_failed', 0))
        }
      })
      .finally(() => {
        if (active) setStoresLoading(false)
      })
    return () => { active = false }
  }, [storesReloadKey])

  useEffect(() => {
    let active = true
    getDatasetMetadata(selectedIndication)
      .then((metadata) => {
        if (active) setDatasetRequest({ indication: selectedIndication, metadata, error: null, loading: false })
      })
      .catch((cause: unknown) => {
        if (active) {
          const error = cause instanceof ApiError
            ? cause
            : new ApiError('Could not load dataset metadata.', 'request_failed', 0)
          setDatasetRequest({ indication: selectedIndication, metadata: null, error, loading: false })
        }
      })
    return () => { active = false }
  }, [selectedIndication])

  useEffect(() => {
    let active = true
    if (selectedIndication !== 'NSCLC' && selectedIndication !== 'HCC') {
      return () => { active = false }
    }
    const indication = selectedIndication
    getDatasetSampleMetadata(indication)
      .then((metadata) => {
        if (active) setSampleRequest({ indication, metadata, error: null, loading: false })
      })
      .catch((cause: unknown) => {
        if (active) {
          const error = cause instanceof ApiError
            ? cause
            : new ApiError('Could not load sample metadata.', 'request_failed', 0)
          setSampleRequest({ indication, metadata: null, error, loading: false })
        }
      })
    return () => { active = false }
  }, [selectedIndication])

  const requestMatchesSelection = datasetRequest.indication === selectedIndication
  const datasetMetadata = requestMatchesSelection ? datasetRequest.metadata : null
  const datasetLoading = !requestMatchesSelection || datasetRequest.loading
  const datasetError = requestMatchesSelection ? datasetRequest.error : null
  const selectedDataset = selectDatasetMetadata(selectedIndication, datasetMetadata)
  const datasetMetric = (name: string): string => {
    if (datasetLoading && !selectedDataset) return 'Loading…'
    const value = selectedDataset?.metrics[name]
    return value === undefined ? 'Unavailable' : String(value)
  }

  const pageDescriptions: Record<string, string> = {
    Overview: 'A unified view of your research workflow and experiments.',
    'Dataset Explorer': selectedDataset?.description ?? `Dataset metadata unavailable for ${selectedIndication}.`,
    Preprocessing: 'Quality control, normalization, HVG selection and PCA.',
    'Feature Engineering': 'Biological features used for target-pair evaluation.',
    'Pairwise Learning': 'Pairwise label generation and model training.',
    'Model Evaluation': 'Rank target pairs using the selected indication and backend model.',
    'Target Analysis': 'Investigate candidate bispecific antibody target pairs.',
    'GPT + RAG Assistant': 'Evidence-grounded research interpretation.',
    'Research Reports': 'Review and export research findings.',
  }

  const selectPage = (page: string) => {
    setActivePage(page)
    setSidebarOpen(false)
  }

  const isOverview = activePage === 'Overview'

  return (
    <div className="app-shell">
      {sidebarOpen && <div className="mobile-overlay" onClick={() => setSidebarOpen(false)} />}

      <aside className={`sidebar ${sidebarOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-mark"><Dna size={25} /></div>
          <div>
            <div className="brand-name">BiSpec<span>AI</span></div>
            <div className="brand-caption">RESEARCH PLATFORM</div>
          </div>
          <button className="mobile-close" onClick={() => setSidebarOpen(false)}><ChevronLeft /></button>
        </div>

        <div className="workspace-select">
          <div className="workspace-icon"><Microscope size={18} /></div>
          <div className="workspace-text">
            <strong>{selectedIndication} Research</strong>
            <span>Selected indication</span>
          </div>
          <select
            className="workspace-indication-select"
            aria-label="Selected cancer indication"
            value={selectedIndication}
            onChange={(event) => setSelectedIndication(event.target.value as Indication)}
          >
            {INDICATIONS.map((indication) => <option key={indication} value={indication}>{indication}</option>)}
          </select>
        </div>

        <nav className="side-nav">
          {navigation.map((group) => (
            <div className="nav-group" key={group.title}>
              <div className="nav-label">{group.title}</div>
              {group.items.map((item) => {
                const Icon = item.icon
                return (
                  <button
                    key={item.name}
                    className={`nav-item ${activePage === item.name ? 'active' : ''}`}
                    onClick={() => selectPage(item.name)}
                  >
                    <Icon size={17} strokeWidth={1.8} />
                    <span>{item.name}</span>
                    {item.name === 'GPT + RAG Assistant' && <span className="nav-new">AI</span>}
                  </button>
                )
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="help-card">
            <div className="help-icon"><CircleHelp size={17} /></div>
            <div><strong>Research support</strong><span>Explore the project guide</span></div>
            <ArrowUpRight size={15} />
          </div>
          <button className="profile">
            <div className="avatar">BS</div>
            <div className="profile-info"><strong>Research Team</strong><span>Project workspace</span></div>
            <Settings size={17} />
          </button>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button className="menu-button" onClick={() => setSidebarOpen(true)}><Menu /></button>
            <div className="breadcrumb">Workspace <span>/</span> <strong>{activePage}</strong></div>
          </div>
          <div className="topbar-right">
            <div className={`system-status ${storesError ? 'backend-offline' : ''}`}>
              <span className="status-dot" /> {storesLoading ? 'Checking backend' : storesError ? 'Backend unavailable' : 'Backend connected'}
            </div>
            <button className="icon-button" aria-label="Notifications"><Bell size={18} /></button>
            <div className="top-avatar">BS</div>
          </div>
        </header>

        <div className="page-content">
          <div className="page-heading">
            <div>
              <div className="eyebrow"><span className="eyebrow-line" /> BISPEC PAIRWISE AI <span className="eyebrow-separator">/</span> RESEARCH WORKSPACE</div>
              <h1>{isOverview ? 'Research Overview' : activePage}</h1>
              <p>{pageDescriptions[activePage]}</p>
            </div>
            <div className="heading-actions">
              <button className="secondary-button" onClick={() => selectPage('Research Reports')}><FileText size={16} /> Reports</button>
              <button className="primary-button" onClick={() => selectPage('Dataset Explorer')}><Database size={16} /> Explore dataset</button>
            </div>
          </div>

          {isOverview ? (
            <>
              <section className="welcome-banner">
                <div className="banner-content">
                  <div className="banner-tag"><Sparkles size={13} /> RESEARCH PROJECT</div>
                  <h2>Discovering promising<br /><span>bispecific target combinations.</span></h2>
                  <p>{selectedDataset?.description ?? `Dataset metadata unavailable for ${selectedIndication}.`}</p>
                  <button className="banner-button" onClick={() => selectPage('Preprocessing')}>Explore research pipeline <ArrowUpRight size={16} /></button>
                </div>
                <div className="banner-art" aria-hidden="true">
                  <div className="orbit orbit-one" />
                  <div className="orbit orbit-two" />
                  <div className="orbit orbit-three" />
                  <div className="molecule molecule-one"><Dna size={32} /></div>
                  <div className="molecule molecule-two"><Network size={27} /></div>
                  <div className="molecule molecule-three"><Activity size={25} /></div>
                  <div className="art-core"><BrainCircuit size={42} /></div>
                </div>
                <div className="banner-decoration">BSPAI / 2024</div>
              </section>

              <section className="metrics-grid">
                <div className="metric-card">
                  <div className="metric-top"><span>SELECTED DATASET CELLS</span><div className="metric-icon cyan"><Database size={18} /></div></div>
                  <div className="metric-value">{datasetMetric('cell_count')}</div>
                  <div className="metric-foot">{selectedDataset?.dataset_id ?? 'Dataset metadata unavailable'}</div>
                </div>
                <div className="metric-card">
                  <div className="metric-top"><span>GENES / HVGs</span><div className="metric-icon purple"><Dna size={18} /></div></div>
                  <div className="metric-value">{datasetMetric('gene_count')}</div>
                  <div className="metric-foot">Reported for {selectedIndication}</div>
                </div>
                <div className="metric-card">
                  <div className="metric-top"><span>SAMPLES</span><div className="metric-icon blue"><Layers3 size={18} /></div></div>
                  <div className="metric-value">{datasetMetric('sample_count')}</div>
                  <div className="metric-foot">Not substituted from another dataset</div>
                </div>
                <div className="metric-card">
                  <div className="metric-top"><span>DATASET STATUS</span><div className="metric-icon amber"><Workflow size={18} /></div></div>
                  <div className="metric-value">{statusLabel(selectedDataset?.status ?? 'unavailable')}</div>
                  <div className="metric-foot">Feature store: {statusLabel(selectedDataset?.feature_store.status ?? 'unavailable')}</div>
                </div>
              </section>

              {datasetError && <div className="api-alert error" role="alert"><strong>{datasetError.code}</strong><span>{datasetError.message}</span></div>}

              <section className="dashboard-grid">
                <div className="panel pipeline-panel">
                  <div className="panel-heading">
                    <div><div className="panel-kicker">WORKFLOW</div><h3>{selectedIndication} research pipeline</h3><p>Statuses shown only when supported by selected dataset metadata</p></div>
                    <button className="text-button" onClick={() => selectPage('Preprocessing')}>View pipeline <ArrowUpRight size={14} /></button>
                  </div>
                  <div className="pipeline-list">
                    {overviewPipeline(selectedIndication, datasetMetadata).map((step) => (
                      <div className="pipeline-step" key={step.name}>
                        <div className={`pipeline-marker ${statusClass(step.status)}`}>
                          {step.status === 'completed' || step.status === 'complete' ? <CheckCircle2 size={17} /> : step.status === 'pending' ? <Clock3 size={16} /> : <CircleDashed size={16} />}
                        </div>
                        <div className="pipeline-copy"><strong>{step.name}</strong><span>{step.detail}</span></div>
                        <span className={`step-status ${statusClass(step.status)}`}>{statusLabel(step.status)}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="right-column">
                  <div className="panel chart-panel">
                    <div className="panel-heading">
                      <div><div className="panel-kicker">DATA EXPLORATION</div><h3>Expression profile</h3></div>
                      <span className="demo-label">DEMO DATA</span>
                    </div>
                    <p className="chart-description">Illustrative expression trend · not experimental results</p>
                    <div className="chart-area">
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={expressionData} margin={{ top: 12, right: 4, left: -22, bottom: 0 }}>
                          <defs><linearGradient id="expressionFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#48d6c0" stopOpacity={0.25} /><stop offset="95%" stopColor="#48d6c0" stopOpacity={0} /></linearGradient></defs>
                          <CartesianGrid stroke="#243342" strokeDasharray="3 5" vertical={false} />
                          <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#8293a5', fontSize: 11 }} />
                          <YAxis axisLine={false} tickLine={false} tick={{ fill: '#8293a5', fontSize: 11 }} />
                          <Tooltip contentStyle={{ background: '#142333', border: '1px solid #2c4255', borderRadius: 9, color: '#fff' }} />
                          <Area type="monotone" dataKey="expression" stroke="#48d6c0" strokeWidth={2.5} fill="url(#expressionFill)" />
                        </AreaChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  <div className="panel insight-panel">
                    <div className="insight-icon"><FlaskConical size={19} /></div>
                    <div className="insight-copy"><strong>Research methodology</strong><p>Single-cell RNA-seq, feature engineering, pairwise learning and GPT augmentation.</p><button onClick={() => selectPage('Research Reports')}>Explore research basis <ArrowUpRight size={13} /></button></div>
                  </div>
                </div>
              </section>

              <section className="bottom-grid">
                <div className="panel model-panel">
                  <div className="panel-heading">
                    <div><div className="panel-kicker">MODEL LANDSCAPE</div><h3>Model comparison</h3><p>Illustrative values — not project results</p></div>
                    <button className="text-button" onClick={() => selectPage('Model Evaluation')}>View evaluation <ArrowUpRight size={14} /></button>
                  </div>
                  <div className="model-chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={modelData} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                        <CartesianGrid stroke="#243342" strokeDasharray="3 5" vertical={false} />
                        <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#9aabba', fontSize: 11 }} />
                        <YAxis domain={[0, 100]} axisLine={false} tickLine={false} tick={{ fill: '#8293a5', fontSize: 11 }} />
                        <Tooltip contentStyle={{ background: '#142333', border: '1px solid #2c4255', borderRadius: 9, color: '#fff' }} />
                        <Bar dataKey="score" fill="#4bcdbb" radius={[5, 5, 0, 0]} barSize={27} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
                <div className="panel status-panel">
                  <div className="panel-heading"><div><div className="panel-kicker">PROJECT STATUS</div><h3>Current checkpoints</h3></div></div>
                  {overviewPipeline(selectedIndication, datasetMetadata).map((stage) => <div className="status-row" key={stage.name}><span>{stage.name}</span><span className={`step-status ${statusClass(stage.status)}`}>{statusLabel(stage.status)}</span></div>)}
                </div>
              </section>
            </>
            ) : activePage === 'Dataset Explorer' ? (
            <DatasetExplorer
              indication={selectedIndication}
              metadata={datasetMetadata}
              loading={datasetLoading}
              error={datasetError}
              sampleMetadata={sampleRequest.indication === selectedIndication ? sampleRequest.metadata : null}
              sampleLoading={sampleRequest.indication !== selectedIndication && (selectedIndication === 'NSCLC' || selectedIndication === 'HCC') || sampleRequest.loading}
              sampleError={sampleRequest.indication === selectedIndication ? sampleRequest.error : null}
            />
                    ) : activePage === 'Preprocessing' ? (
            <Preprocessing indication={selectedIndication} metadata={datasetMetadata} />
                    ) : activePage === 'Feature Engineering' ? (
            <FeatureEngineering indication={selectedIndication} metadata={datasetMetadata} />
          ) : activePage === 'Pairwise Learning' ? (
            <PairwiseLearning indication={selectedIndication} metadata={datasetMetadata} />
          ) : activePage === 'Target Analysis' ? (
            <TargetAnalysis
              indication={selectedIndication}
              onIndicationChange={setSelectedIndication}
              stores={featureStores}
              storesLoading={storesLoading}
              storesError={storesError}
              onRetry={() => void refreshStores()}
            />
          ) : activePage === 'Model Evaluation' ? (
            <ModelEvaluation
              key={selectedIndication}
              indication={selectedIndication}
              onIndicationChange={setSelectedIndication}
              stores={featureStores}
              storesLoading={storesLoading}
              storesError={storesError}
              onRetry={() => void refreshStores()}
            />
          ) : activePage === 'GPT + RAG Assistant' ? (
            <RAGAssistant indication={selectedIndication} />
          ) : activePage === 'Research Reports' ? (
            <ResearchReports />
          ) : (
            <section className="panel placeholder-panel">
              <div className="placeholder-icon"><Microscope size={30} /></div>
              <div className="panel-kicker">RESEARCH MODULE</div>
              <h2>{activePage}</h2>
              <p>{pageDescriptions[activePage]}</p>
              <div className="placeholder-note"><ShieldCheck size={17} /> This module is ready for integration with verified project data and backend APIs.</div>
              <button className="primary-button" onClick={() => selectPage('Overview')}>Back to overview</button>
            </section>
          )}

          <footer className="footer">
            <span><span className="footer-dot" /> BiSpec Pairwise AI <span className="footer-divider">·</span> Research workspace</span>
            <span>Based on the 2024 BiSpec Pairwise AI research paper</span>
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App
