# BiSpecPairwise AI

> **Machine Learning & RAG Framework for Bispecific Antibody Target Pair Discovery and Prioritization**

BiSpecPairwise AI is an end-to-end computational and artificial intelligence platform designed to prioritize synergistic, tumor-specific antibody target pairs (e.g., Bispecific T-cell Engagers / BiTEs, dual CAR-T targets) from single-cell RNA sequencing (scRNA-seq) data, protein interactomes, and clinical knowledge graphs.

---

## Status (updated 2026-11-30; base findings 2026-10-17)

- **Scientific data coverage: three tumor types.** Feature stores + QC exist for
  **HNSCC, HCC, NSCLC** (9 rows × 11 features each). The **pancreatic** pipeline is
  **not complete**: the active checkpoint is the verified **200,000-cell PDAC
  subset** at canonical path `data/processed/experiments/pdac_200k.h5ad` (2,000
  HVGs, 27 biological samples, CSR float32; markers through HVG only). The old
  `data/processed/pancreatic_f32.stage_hvg.h5ad` path is retained as a
  byte-identical compatibility copy; the full 282,767-cell source is preserved at
  `data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad`.
  **PCA and clustering have NOT been run on the 200k subset**, no PDAC feature
  store exists, and the 63-gene coverage check is pending (see
  `docs/pca_investigation.md`). The platform is **not** four-tumor complete.
- **Raw data:** all four GEO archives were integrity-verified in place on
  2026-11-30 (SHA-256 + gzip CRC / TAR payload read; see
  `docs/dataset_integrity.json`). No raw file was copied, extracted, or modified.
- **ML evaluation is exploratory.** Same-space, leakage-controlled LOPO pilot
  (`docs/pilot_v3_lopo.json`): pairwise-XGBoost 0.823, pointwise-XGBoost 0.813, dummy
  0.500 — 8 scored folds, 40 held-out comparisons, EGFR–LGR5 fold not estimable.
  This is **not** a clinical-generalization claim.
- **RAG:** 9/9 corpus sources ingested (pinned `NeuML/pubmedbert-base-embeddings`,
  dim 768, fingerprint `2b4d832b80c991fa`) with a persistent store. Relevance
  judgments for corpus v2 are **pending human review** (`docs/rag_judgment_sheet.json`);
  corpus v1 had owner-approved labels (mean Recall@5 1.000, MRR 0.875, Q1 not estimable
  — see `docs/rag_judgment_sheet_corpus6.json`).
- **LLM:** `mock` provider is the active path; **real LLM integration is BLOCKED**
  pending credentials + cost authorization.
- **Application data path:** the backend/ML services consume per-tumor precomputed
  feature stores (HNSCC/HCC/NSCLC JSON). PDAC has no feature store yet, so the
  application cannot serve PDAC features; no application or config file references
  the old full-size PDAC checkpoint.
- **Not production-ready** while the PDAC PCA/clustering + feature store, live LLM
  integration, and final validation remain outstanding.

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
   - Vector-indexed literature and clinical trial evidence retrieval.
   - LLM-powered clinical report generation (supporting OpenAI, OpenRouter, and offline fallback).

5. **Production Microservices Backend (`backend/`)**
   - **FastAPI** REST API exposing endpoints for analysis orchestration, target querying, pairwise ranking, and report generation.
   - **PostgreSQL** relational schema with SQLAlchemy ORM and Alembic migrations.
   - **Docker Compose** containerization connecting API, ML, RAG, and Postgres services.

---

## 🚦 Project Status (as of 2026-10-11, commit `36b2407`)

The project sits at a **pre-fitting feasibility gate**: implementation and test scaffolding are in place, **no model has been fitted**, and the recorded verdict is **NOT READY FOR FITTING** (`docs/pilot_readiness.md`).

- **Training labels:** `docs/target_universe/clinical_four_indication_draft_v2.csv` holds 28 rows, of which **16 are eligible (8 unique pairs)** across NSCLC, PDAC, HNSCC, and HCC. Stage ranks are 0:3, 1:7, 2:5, 4:1 — there is no rank-3 row.
- **Feature availability** (policy: *indication-matched only*): the 2 HNSCC rows can reach 8/11 real features once the Leiden label mapping is built; the other 14 rows have only 2/11 (Gene2Vec). `safety_score` is missing for every row and `pathway_*` is `0.0` by policy.
- **Blockers, in order:** (1) process the NSCLC/PDAC/HCC expression matrices and join HNSCC Leiden labels — Docker-gated, see `docs/docker_data_runbook.md`; (2) apply the approved indication-matched sourcing policy; (3) acquire KEGG/GO GMT files or formally accept `0.0` pathway features; (4) accept that 8 pairs and a rank gap keep the pilot exploratory (leave-one-pair-out, no generalization or AUC target).
- **Per-row evidence:** `docs/feature_availability_matrix.csv` — 16 rows × 11 features, every row marked `INCOMPLETE` (2/11–8/11).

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
| **Day 4 (Phase 5)** | **2026-10-11 23:02** | **Pilot Readiness & Feasibility Gate (review only)** | `docs/pilot_readiness.md` and `docs/feature_availability_matrix.csv` (16 rows); verdict **NOT READY FOR FITTING**. No training performed. |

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
│   ├── embeddings/           # Vector embeddings generator
│   ├── retrieval/            # Vector store and semantic retriever
│   ├── llm/                  # OpenAI & OpenRouter LLM clients
│   └── reports/              # Automated clinical report synthesis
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

### Running with Docker Compose
```bash
docker compose build ml rag backend
docker compose up -d postgres ml rag backend
```
Services will be available at:
- **Backend API:** `http://localhost:8000/docs` (Swagger UI)
- **ML Service:** `http://localhost:8001`
- **RAG Service:** `http://localhost:8002`

### Running Tests
```bash
pytest tests/                    # ML suite (MTX adapter, pipeline, pairwise metrics)
pytest backend/tests/ rag/tests/ # backend routes/clients + RAG contracts
```
The documented environment is Python 3.11 inside the service container (`docker compose exec backend python -m pytest tests -q`). No test requires the processed matrices; the end-to-end pipeline does.

---

## 📄 License
MIT License
