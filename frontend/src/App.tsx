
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
  INDICATIONS,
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

const pipeline = [
  { name: 'Single-cell RNA sequencing', detail: 'PDAC dataset selected', status: 'complete' },
  { name: 'Quality control & filtering', detail: 'QC and filtering checkpoints recorded', status: 'complete' },
  { name: 'Normalization & HVG selection', detail: '2,000 highly variable genes', status: 'complete' },
  { name: 'PCA & dimensionality reduction', detail: 'Teammate conducting PCA experiments', status: 'progress' },
  { name: 'Feature engineering', detail: 'Upcoming stage', status: 'pending' },
  { name: 'Pairwise learning & evaluation', detail: 'Upcoming stage', status: 'pending' },
  { name: 'GPT augmentation + RAG', detail: 'Upcoming stage', status: 'pending' },
]
function Preprocessing() {
  const stages = [
    { name: 'Quality Control', detail: 'QC checks recorded', status: 'complete' },
    { name: 'Data Filtering', detail: 'Filtering completed', status: 'complete' },
    { name: 'Normalization', detail: 'Normalization completed', status: 'complete' },
    { name: 'HVG Selection', detail: '2,000 highly variable genes selected', status: 'complete' },
    { name: 'PCA', detail: 'Teammate is testing PCA', status: 'progress' },
  ]

  return (
    <div className="dataset-page">
      <section className="panel dataset-intro">
        <div className="panel-kicker">DATA PREPROCESSING</div>
        <h2>Single-cell RNA-seq preprocessing</h2>
        <p>Track the preprocessing stages of the PDAC experimental dataset.</p>
      </section>

      <section className="panel dataset-file-panel">
        <div className="panel-kicker">PREPROCESSING PIPELINE</div>
        <h3>Processing stages</h3>

        {stages.map((stage, index) => (
          <div className="pipeline-step" key={stage.name}>
            <div className={`pipeline-marker ${stage.status}`}>
              {stage.status === 'complete'
                ? <CheckCircle2 size={17} />
                : <Clock3 size={16} />}
            </div>
            <div className="pipeline-copy">
              <strong>{index + 1}. {stage.name}</strong>
              <span>{stage.detail}</span>
            </div>
            <span className={`step-status ${stage.status}`}>
              {stage.status === 'complete' ? 'Completed' : 'In progress'}
            </span>
          </div>
        ))}
      </section>

      <section className="panel dataset-note">
        <ShieldCheck size={20} />
        <div>
          <strong>Experiment status</strong>
          <p>PCA is still under testing. Downstream stages will be updated after its results are verified.</p>
        </div>
      </section>
    </div>
  )
}

function FeatureEngineering() {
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
          Explore the feature categories planned for evaluating
          bispecific antibody target combinations in PDAC.
        </p>
      </section>

      <section className="panel dataset-file-panel">
        <div className="panel-kicker">FEATURE PIPELINE</div>
        <h3>Feature construction stages</h3>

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

function PairwiseLearning() {
  const stages = [
    {
      name: 'Candidate Target Selection',
      detail: 'Identify candidate antigen targets for PDAC research.',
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
            Actual target pairs, labels, and training results will appear
            after the pipeline is implemented and validated.
          </p>
        </div>
      </section>
    </div>
  )
}

function DatasetExplorer() {
  const datasetDetails = [
    { label: 'Total cells', value: '200,000', icon: Database },
    { label: 'Highly variable genes', value: '2,000', icon: Dna },
    { label: 'Sample groups', value: '27', icon: Layers3 },
    { label: 'Data format', value: 'CSR · float32', icon: Activity },
  ]

  return (
    <div className="dataset-page">
      <section className="panel dataset-intro">
        <div className="panel-kicker">DATASET EXPLORER</div>
        <h2>PDAC Single-cell Dataset</h2>
        <p>
          Explore the pancreatic cancer single-cell gene-expression dataset
          used in this research project.
        </p>
      </section>

      <section className="metrics-grid">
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
      </section>

      <section className="panel dataset-file-panel">
        <div className="panel-kicker">DATASET CHECKPOINT</div>
        <h3>Current dataset file</h3>

        <div className="dataset-file">
          <Database size={20} />
          <div>
            <strong>pdac_200k.h5ad</strong>
            <span>data/processed/experiments/</span>
          </div>
        </div>

        <div className="status-row">
          <span>Storage format</span>
          <strong>Sparse CSR · float32</strong>
        </div>

        <div className="status-row">
          <span>PCA experiment</span>
          <span className="status-progress">In progress</span>
        </div>

        <div className="status-row">
          <span>Feature engineering</span>
          <span className="status-pending">Pending</span>
        </div>
      </section>

      <section className="panel dataset-note">
        <ShieldCheck size={20} />
        <div>
          <strong>Dataset integrity</strong>
          <p>
            Dataset metadata is displayed from the current project
            checkpoints. Full matrix exploration will be connected
            through the backend API later.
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

  const pageDescriptions: Record<string, string> = {
    Overview: 'A unified view of your research workflow and experiments.',
    'Dataset Explorer': 'Explore the PDAC single-cell gene-expression dataset.',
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
                  <p>Pairwise learning and GPT-augmented analysis of single-cell gene-expression data in pancreatic cancer.</p>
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
                  <div className="metric-top"><span>PDAC CELLS</span><div className="metric-icon cyan"><Database size={18} /></div></div>
                  <div className="metric-value">200,000</div>
                  <div className="metric-foot"><span className="metric-indicator" /> Current experimental dataset</div>
                </div>
                <div className="metric-card">
                  <div className="metric-top"><span>HIGHLY VARIABLE GENES</span><div className="metric-icon purple"><Dna size={18} /></div></div>
                  <div className="metric-value">2,000</div>
                  <div className="metric-foot">Selected gene features</div>
                </div>
                <div className="metric-card">
                  <div className="metric-top"><span>SAMPLE GROUPS</span><div className="metric-icon blue"><Layers3 size={18} /></div></div>
                  <div className="metric-value">27</div>
                  <div className="metric-foot">Biological sample categories</div>
                </div>
                <div className="metric-card">
                  <div className="metric-top"><span>PIPELINE STAGES</span><div className="metric-icon amber"><Workflow size={18} /></div></div>
                  <div className="metric-value">3<span className="metric-total"> / 7</span></div>
                  <div className="metric-foot">Preprocessing checkpoints recorded</div>
                </div>
              </section>

              <section className="dashboard-grid">
                <div className="panel pipeline-panel">
                  <div className="panel-heading">
                    <div><div className="panel-kicker">WORKFLOW</div><h3>Research pipeline</h3><p>Progress across the paper's methodology</p></div>
                    <button className="text-button" onClick={() => selectPage('Preprocessing')}>View pipeline <ArrowUpRight size={14} /></button>
                  </div>
                  <div className="pipeline-list">
                    {pipeline.map((step) => (
                      <div className="pipeline-step" key={step.name}>
                        <div className={`pipeline-marker ${step.status}`}>
                          {step.status === 'complete' ? <CheckCircle2 size={17} /> : step.status === 'progress' ? <Clock3 size={16} /> : <CircleDashed size={16} />}
                        </div>
                        <div className="pipeline-copy"><strong>{step.name}</strong><span>{step.detail}</span></div>
                        <span className={`step-status ${step.status}`}>{step.status === 'complete' ? 'Completed' : step.status === 'progress' ? 'In progress' : 'Pending'}</span>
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
                  <div className="status-row"><span><CheckCircle2 size={16} /> QC & filtering</span><span className="status-complete">Recorded</span></div>
                  <div className="status-row"><span><CheckCircle2 size={16} /> Normalization</span><span className="status-complete">Recorded</span></div>
                  <div className="status-row"><span><CheckCircle2 size={16} /> HVG selection</span><span className="status-complete">Recorded</span></div>
                  <div className="status-row"><span><Clock3 size={16} /> PCA experiment</span><span className="status-progress">Testing</span></div>
                  <div className="status-row"><span><CircleDashed size={16} /> Model training</span><span className="status-pending">Pending</span></div>
                </div>
              </section>
            </>
                             ) : activePage === 'Dataset Explorer' ? (
            <DatasetExplorer />
                    ) : activePage === 'Preprocessing' ? (
            <Preprocessing />
                    ) : activePage === 'Feature Engineering' ? (
            <FeatureEngineering />
          ) : activePage === 'Pairwise Learning' ? (
            <PairwiseLearning />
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
