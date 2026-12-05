# BiSpecPairwise AI

> **Machine Learning & RAG Framework for Bispecific Antibody Target Pair Discovery and Prioritization**

BiSpecPairwise AI is an end-to-end computational and artificial intelligence platform designed to prioritize synergistic, tumor-specific antibody target pairs (e.g., Bispecific T-cell Engagers / BiTEs, dual CAR-T targets) from single-cell RNA sequencing (scRNA-seq) data, protein interactomes, and clinical knowledge graphs.

---

## Current submission scope

The local prototype shows dataset and feature-store readiness, research report
generation with an explicitly labeled mock provider, and PostgreSQL report
history. A fresh checkout has no trained ranking bundle or populated RAG index.

- **Feature stores:** NSCLC has nine complete rows. HCC has nine numerically
  complete rows with provenance review required. HNSCC has nine incomplete rows.
  PDAC has no feature store. Some matrices used by sample-level endpoints are
  local research artifacts. See [dataset inventory](docs/dataset_inventory.md)
  and [feature provenance](docs/feature_store_integrity.md).
- **PDAC:** the canonical 200,000-cell checkpoint ends at HVG selection. A separate
  [PCA experiment](data/processed/experiments/pdac_200k_pca_report.json) recorded
  50 components. Clustering and feature-store readiness remain pending.
- **Model evaluation:** current assembly has 18 eligible labels, 10 complete
  attachments, and 14 valid comparisons, all NSCLC. It performs no fitting or
  scoring. Historical concordance values of 0.823, 0.813, and 0.500 come from an
  older exploratory run with documented methodological limitations. See
  [evaluation reconciliation](docs/pilot_v3_reconciliation.md).
- **RAG:** real provider adapters are available. Evidence-backed use requires a
  populated index and a reachable provider. Earlier Ollama and corpus checks
  are historical. See the [five-query public corpus review](docs/rag_retrieval_review.md) for current development results. The curated index still needs a separate evaluation.

---

## 🔬 Core Capabilities

1. **Single-Cell Preprocessing & Quality Control (`feature_engineering/preprocessing/`)**
   - High-throughput streaming **10x Genomics MTX sparse matrix parser** with float32 in-memory accumulation.
   - Low-footprint, chunked sparse parsing that handles multi-gigabyte genomic matrices with memory caps and Stage-1/Stage-2 RSS tracking.
   - Atomic checkpointing and resumable batch runs (`run_10x_dataset.py`).

2. **Biological Feature Engineering (`feature_engineering/biological_features/`)**
   - **Co-expression & Specificity:** Spearman correlation, differential expression, double-positive cell frequency across cell types.
   - **Protein-Protein Interaction (PPI):** STRING-DB network shortest path, shared neighborhood connectivity.
   - **Pathway Co-membership:** KEGG and GO shared-pathway enrichment (Jaccard similarity + shared count). No GMT files are staged yet, so these features are `0.0` by policy.
   - **Target Activity Scoring:** Quantified cell-type target activation indices.
   - **Off-Target Safety Scoring:** Per-target tumor vs adjacent-normal expression difference combined as `dx*dy/(dx+dy)` for on-target/off-tumor risk.
   - **Gene Embeddings:** 200-dimensional Gene2Vec vector space representation.

3. **Pairwise Ranking Machine Learning (`ml/`)**
   - Pairwise ranking and gradient-boosted trees (**XGBoost Ranking**, Logistic / Random Forest baselines).
   - Cross-validation and group-aware train/test splits.
   - Model interpretability and feature attribution via **SHAP**.

4. **Clinical Evidence RAG Service (`rag/`)**
   - Discretizes quantitative ML pair scores into biological semantics.
   - Vector-indexed literature and clinical trial evidence retrieval (PubMedBERT in production; hashing is dev-only).
   - Evidence-grounded LLM reports with **deterministic citation validation**: every cited source must exist in the retrieved set, quotes must match verbatim, and claim/chunk support is checked separately.
   - Providers: OpenAI, OpenRouter, and local **Ollama**; mock mode must be requested explicitly and is rejected in production. No silent provider fallback.
   - Retrieved papers are treated as untrusted data (prompt-injection fencing + flagging); ML scores/ranks are never altered by the LLM.

5. **Production Microservices Backend (`backend/`)**
   - **FastAPI** REST API exposing analysis, research, target querying, pairwise ranking, and report retrieval.
   - **PostgreSQL** relational schema with SQLAlchemy ORM and versioned SQL migrations (`001`, `002`).
   - **Docker Compose** containerization connecting API, ML, RAG, and Postgres services.

---

## 🚦 Project Status (as of 2026-10-11, commit `36b2407`)

The project sits at a **pre-fitting feasibility gate**: implementation and test scaffolding are in place, **no model has been fitted**, and the recorded verdict is **NOT READY FOR FITTING** (`docs/pilot_readiness.md`).

- **Training labels:** `docs/target_universe/clinical_four_indication_draft_v2.csv` holds 28 rows, of which **16 are eligible (8 unique pairs)** across NSCLC, PDAC, HNSCC, and HCC. Stage ranks are 0:3, 1:7, 2:5, 4:1 — there is no rank-3 row.
- **Feature availability** (policy: *indication-matched only*): the 2 HNSCC rows can reach 8/11 real features once the Leiden label mapping is built; the other 14 rows have only 2/11 (Gene2Vec). `safety_score` is missing for every row and `pathway_*` is `0.0` by policy.
- **Blockers, in order:** (1) process the NSCLC/PDAC/HCC expression matrices and join HNSCC Leiden labels — Docker-gated, see `docs/docker_data_runbook.md`; (2) apply the approved indication-matched sourcing policy; (3) acquire KEGG/GO GMT files or formally accept `0.0` pathway features; (4) accept that 8 pairs and a rank gap keep the pilot exploratory (leave-one-pair-out, no generalization or AUC target).
- **Per-row evidence:** `docs/feature_availability_matrix.csv` — 16 rows × 11 features, every row marked `INCOMPLETE` (2/11–8/11).

### RAG + real-LLM subsystem (implemented; separate from training)

- `POST /api/research` answers free-text questions without a trained model; `POST /api/analyze` adds an evidence-grounded report to the existing ML response.
- Citation checks are deterministic: source existence, verbatim quote match, and claim/chunk embedding cosine are reported separately. Unknown PMIDs/DOIs/NCTs are rejected, never invented.
- Real provider verified in this workspace: **Ollama `qwen3:8b`** produced a 2-claim report (both `verified`) over `PMID:39920148` in 304 s. OpenAI/OpenRouter are implemented but **credential-blocked** (no live call claimed). Details: `docs/rag_llm.md`.
- Corpus scripts fetched **6/9** public sources (3 blocked by 404/403) and indexed **7 chunks**. Retrieval evaluation with `pending-manual` labels: hashing **Recall@5 0.70 / MRR 0.5333**; PubMedBERT in the RAG container **Recall@5 0.70 / MRR 0.70**. Both are smoke signals, not proof of quality.
- The default suite uses test fixtures. Live-provider tests are opt-in (`RUN_REAL_LLM=1`).

---

## 📅 Development Timeline & Git Milestones

| Day | Date & Time (+05:30) | Milestone | Key Components & Files |
|---|---|---|---|
| **Day 1** | **2026-10-06 11:57** | **Core ML Pipeline & Feature Engineering** | `ml/` (training, prediction, evaluation, explainability), `notebooks/` (01–06), biological feature modules (correlation, double positive, pathway, target activity, schema). |
| **Day 2** | **2026-10-08 22:37** | **Backend API & Microservices Infrastructure** | `backend/` (FastAPI 5 routes, 5 SQLAlchemy ORM models + status enum, DB migrations, persistence, ML/RAG clients), Docker compose & multi-service setup. |
| **Day 3** | **2026-10-09 11:10** | **RAG Clinical Evidence Service & Safety Scoring** | `rag/` (loader, chunking, embeddings, vector store, retriever, LLM client, report generator, app), biological `safety.py` module, and first live scRNA-seq run. |
| **Day 4** | **2026-10-11 15:57** | **Gene2Vec & Clinical Target Universe Curation** | `gene_embedding.py` (Gene2Vec 200d, `dim_200_iter_9`, SHA-pinned manifest), `docs/target_universe/` (indication-level target inventory), 63-gene draft universe with HGNC/UniProt annotations (`target_universe_draft_v2.csv`), and 28-row clinical training file across NSCLC, PDAC, HNSCC, HCC (16 eligible rows / 8 unique pairs). |
| **Day 4 (Phase 2)** | **2026-10-11 21:52** | **10x MTX Streaming Adapter & Checkpoints** | `mtx10x.py` (memory-controlled 10x MTX parser), atomic checkpoints, `run_10x_dataset.py`, `docs/dataset_inventory.md`, and test suite. |
| **Day 4 (Phase 3)** | **2026-10-11 22:37–22:50** | **Feature Manifest, Pinned Embeddings & Contract Tests** | `docs/feature_manifest.md` (11-feature schema), offline feature-store builder, pinned PubMedBERT provider with fingerprints (`rag/embeddings/model_manifest.json`), backend–RAG payload contract tests, pairwise ranking/evaluation metric tests. |
| **Day 4 (Phase 4)** | **2026-10-11 22:52** | **RAG Corpus, Retrieval Eval Set & Data Runbook** | `docs/rag_corpus_manifest.json`, `docs/rag_retrieval_evalset.json`, `docs/docker_data_runbook.md`, and the accompanying documentation pass. |
| **Day 4 (Phase 5)** | **2026-12-02** | **Pilot Readiness & Feasibility Gate (review only)** | `docs/pilot_readiness.md` and `docs/feature_availability_matrix.csv` (16 rows); verdict **NOT READY FOR FITTING**. No model has been fitted. Training labels exist (16 eligible rows / 8 unique pairs across NSCLC, PDAC, HNSCC, HCC) but feature coverage is insufficient: best case 8/11 real features for 2 HNSCC rows; all other rows have only 2/11 = Gene2Vec. Safety scores missing everywhere; pathways 0.0 by policy. Blockers: (1) processed matrices for NSCLC/PDAC/HCC (+HNSCC leiden mapping) — Docker-gated; (2) apply indication-matched sourcing policy; (3) acquire KEGG/GO GMT files or formally accept 0.0 pathway features; (4) 8 pairs and rank gap keep pilot exploratory (leave-one-pair-out, no generalization or AUC target). |

---

## 🗂️ Project Directory Structure

```text
BiSpecPairwise AI/
├── backend/                  # FastAPI web application & persistence
│   ├── app/
│   │   ├── api/routes/       # REST API endpoints (analysis, targets, ranking, reports, features)
│   │   ├── models/           # SQLAlchemy ORM models (database.py)
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   └── services/         # Analysis orchestration, ML client, RAG client
│   └── database/migrations/  # SQL schema migrations
├── rag/                      # Clinical Evidence RAG microservice
│   ├── ingestion/            # Target pair document loader & chunking
│   ├── embeddings/           # PubMedBERT (production) / hashing (dev) embeddings
│   ├── retrieval/            # Vector store and semantic retriever
│   ├── llm/                  # OpenAI, OpenRouter, Ollama, explicit mock clients
│   ├── prompts/              # Scientific prompt v2 + JSON schema
│   ├── validation/           # Citation/support validation + injection screening
│   └── reports/              # Automated clinical report synthesis
├── scripts/                  # Corpus fetch, ingestion, retrieval evaluation
├── ml/                       # Machine learning model pipeline
│   ├── training/             # XGBoost pairwise ranker, baselines, trainer
│   ├── prediction/           # Inference and scoring engine
│   ├── evaluation/           # Metrics and cross-validation
│   └── explainability/       # SHAP feature importance
├── feature_engineering/      # Biological features & preprocessing
│   ├── biological_features/  # Co-expression, PPI, pathway, safety, gene2vec
│   └── preprocessing/        # 10x MTX streaming adapter, pipeline, QC
├── docs/                     # Documentation, data inventory & feasibility gate
│   ├── target_universe/      # 63-gene draft universe + 28-row clinical training file
│   ├── api/                  # REST API & ML interface specifications
│   ├── rag_llm.md            # RAG/LLM contract, providers, validation, measured results
│   ├── dataset_inventory.md  # GEO single-cell scRNA-seq inventory
│   ├── feature_manifest.md   # 11-feature schema & missing-value policy
│   ├── feature_availability_matrix.csv  # per-row feature completeness (16 rows)
│   ├── pilot_readiness.md    # feasibility gate (verdict: NOT READY FOR FITTING)
│   └── docker_data_runbook.md # prepared, not executed
├── tests/                    # ML suite (MTX adapter, pipeline, pairwise metrics)
├── notebooks/                # Exploratory data analysis & validation (01–06)
└── docker-compose.yml        # Orchestration for backend, ml, rag, and postgres
```

---

## 🎯 Target Universe & Indications

The project maintains two distinct target-universe artifacts:

**Indication-level candidate target inventory**

The indication inventory in `docs/target_universe/clinical_four_indication_draft_v2.csv` records candidate targets across four tumor indications:

1. **Non-Small Cell Lung Cancer (NSCLC)**: EGFR, MET, ERBB2, ERBB3, PDCD1, VEGFA, CD274, CTLA4, TIGIT, TNFRSF9
2. **Liver Cancer (Hepatocellular Carcinoma / HCC)**: CD274, CTLA4, PDCD1, TIGIT, TNFRSF9
3. **Head and Neck Squamous Cell Carcinoma (HNSCC)**: EGFR, MET, PDCD1, CTLA4, LGR5
4. **Pancreatic Ductal Adenocarcinoma (PDAC)**: ERBB2, ERBB3, CD274, CTLA4, PDCD1

**Clinical training labels**

The clinical training labels are documented in `docs/target_universe/clinical_four_indication_draft_v2.csv` (28 rows; **16 eligible for training, 8 unique pairs**):

1. **NSCLC**: EGFR/MET, ERBB2/ERBB3, PDCD1/VEGFA, CD274/CTLA4, PDCD1/TIGIT, PDCD1/CTLA4, CD274/TNFRSF9, PDCD1/LAG3
2. **PDAC**: ERBB2/ERBB3, CD274/CTLA4
3. **HNSCC**: PDCD1/CTLA4
4. **HCC**: CD274/CTLA4, PDCD1/CTLA4

The broader **63-gene draft universe** (`target_universe_draft_v2.csv`, HGNC/UniProt-annotated) is a candidate pool for universe expansion, **not an approved training set**.

Both files are curation artifacts. `docs/target_universe/coverage_report.md` and `clinical_quality_report.md` document insufficient coverage for a generalization claim. `docs/pilot_readiness.md` also records the verdict **NOT READY FOR FITTING**.

---

## 🚀 Quickstart

### Prerequisites
- Python 3.11 (matches the service images; 3.12+ is not validated)
- PostgreSQL 16 (or Docker)
- Processed expression matrices under `data/processed/` for end-to-end runs — **not committed**; see `docs/dataset_inventory.md` and `docs/docker_data_runbook.md`

### Local prototype demo

For a fresh setup, copy `.env.example` to `.env` and set local credentials,
keeping `POSTGRES_PASSWORD` and `DATABASE_URL` in sync. Add these settings
or override the corresponding defaults before building:

```dotenv
LLM_PROVIDER=mock
LLM_MODEL=mock-llm
INSTALL_EMBEDDINGS=false
EMBEDDING_PROVIDER=hashing
EMBEDDING_DIM=128
ALLOW_DEV_EMBEDDINGS=true
```

```bash
docker compose config -q
docker compose up --build -d
```

Open the frontend at `http://localhost:3000`. View feature-store readiness,
submit a research question, and open the saved report in history. The report
is marked as a fixture. This mode requires no provider credentials, trained
model, or populated corpus. Keep the prototype local and use test queries.
Existing installations should follow the [volume upgrade note](docs/docker_compose.md)
before recreating PostgreSQL. Use the [three-minute review walkthrough](docs/review_demo.md)
for the demo check and rehearsal.

### Evidence-backed research

Configure a reachable provider in `.env`. For host Ollama, set
`LLM_PROVIDER=ollama`, install the configured model, and keep the Compose
host-gateway URL. Restore the embedding defaults from `.env.example` and
build the RAG image with `INSTALL_EMBEDDINGS=true`. Index the corpus through
the running service so ingestion and evaluation use the mounted index:

```bash
python scripts/fetch_corpus.py
python scripts/ingest_corpus.py --rag-url http://localhost:8002
python scripts/evaluate_rag.py --rag-url http://localhost:8002 --top-k 5
```

See the [RAG runbook](docs/rag_llm.md) for provider and index prerequisites.
Real ranking separately requires a compatible, validated model bundle in
`models/`. Current retrieval judgments and historical pilot metrics should be
identified as such in submission materials.

### Running Tests

Use Python 3.11 with the ML and backend dependencies installed. From the
repository root, run the default suite in Bash:

```bash
PYTHONPATH=backend python -m pytest -q
```

Or from PowerShell:

```powershell
$env:PYTHONPATH = "backend"
python -m pytest -q
```

The default run deselects checks marked `external_artifact`. After installing
the files listed in the [review walkthrough](docs/review_demo.md#external-artifacts),
run `python -m pytest -q -m external_artifact` with the same Python path. Those
checks fail explicitly when a required artifact is missing. Set
`RUN_REAL_LLM=1` and select `-m real_llm` for a live-provider check.

From `frontend/`, run `npm ci`, `npm run test:api`, `npm run test:ui`,
`npm run lint`, and `npm run build`.

Run the standalone PDAC SVD experiment from the repository root after installing the ML dependencies and downloading its Git LFS checkpoint. It writes coordinates under `outputs/pca_tests/`.

```bash
git lfs pull --include="data/processed/experiments/pdac_200k.h5ad"
python tests/experiments/pdac_svd_smoke.py
```

---

## 📄 License
MIT License
