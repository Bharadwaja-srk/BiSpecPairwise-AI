# Task 10D.13 — NSCLC Scientific Expression Methodology Review

**Audit scope:** read-only review of GSE131907 sample provenance, expression
representation, NSCLC feature-store source and construction, and scientific
limits relevant to a future NSCLC pilot. This report is the only file created
for this task. No model was trained and no data, feature store, dataset,
checkpoint, clinical label, database, or application source file was changed.

## Executive summary

GSE131907 is a public single-cell LUAD cohort with 208,506 cells from 58
specimens and 44 patients. It combines primary tumors, distant normal lung,
normal and metastatic lymph nodes, brain metastases, bronchoscopic/EBUS
specimens, and pleural effusions; the observations are not 58 independent
patients. The deposited sample records include patient IDs and tissue origin,
but the local annotation/AnnData observations contain sample aliases and
origin only. A direct official record check confirms that `LUNG_T09` and
`LUNG_N09` are both from patient P0009; this cannot be generalized to every
same-suffix pair without verifying the corresponding records.

The NSCLC feature source is `data/processed/nsclc_feat.h5ad`. It contains
88,144 raw UMI-count cells from 22 specimens: 11 `tLung` and 11 `nLung`.
Feature-store rows select broad cell labels based on the top-expression
populations and calculate activity, single/double-positive proportions, and
Pearson correlation from those selected cells **without filtering out either
origin**. Across the nine rows, the selected populations contain both
origins. Safety is calculated separately from tumor and normal masks in the
feature-building code, but the legacy store does not preserve the selected
reference selectors. This is a major interpretation issue: a single mixed
expression vector is not an explicitly tumor-only feature or a documented
tumor-versus-normal contrast.

There is also an expression-scale mismatch in project documentation. The
feature manifest describes log-normalized expression as the expected input;
the NSCLC feature-source metadata declares raw UMI counts. The separate
`data/processed/nsclc.h5ad` is not a substitute source: it is a 2,000-gene
normalized/log-transformed object that is scaled for PCA, lacks a raw/layer
copy in the inspected file, and contains one fewer cell than the full source.
The official deposited normalized matrix is described as log2(TPM+1)-scale,
but it was not the source declared by this feature store. These quantities
must not be mixed as if interchangeable.

**Decision:** expression methodology and feature provenance are **NOT READY**
for an exploratory pilot until the intended tissue selector and expression
scale are scientifically chosen, recorded, and independently validated.
This audit does not choose or implement those choices.

## Source cohort and sample-level provenance

The GEO series record reports 208,506 cells, 58 samples, and 44 LUAD patients.
It describes 11 primary tumor lung samples (`tLung`), 11 distant normal lung
samples (`nLung`), 10 normal lymph-node samples, 10 metastatic-brain samples,
7 metastatic lymph-node samples, 4 advanced lung tumor specimens collected
through EBUS/bronchoscopy, and 5 malignant pleural-effusion specimens. The
cohort was collected under multiple specimen procedures and has repeated
specimens per patient. See the [official GSE131907 record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907).

The table reconciles public GEO sample accessions with the aliases/origin and
cell counts observed in the local `data/processed/nsclc_raw.h5ad`. “Feature
source” means that the specimen belongs to the 22-sample `tLung` + `nLung`
source subset. It does not mean that its cells were all used for every pair:
each pair has its own selected broad cell populations. GEO provides the
GSM-to-alias list; the cell counts and origin column below come from the local
read-only AnnData observation metadata.

| GEO sample | Local sample alias | Local origin | Cells | In feature-source subset |
|---|---|---:|---:|:---:|
| GSM3827114 | LUNG_N01 | nLung | 3,194 | Yes |
| GSM3827115 | LUNG_N06 | nLung | 2,839 | Yes |
| GSM3827116 | LUNG_N08 | nLung | 3,380 | Yes |
| GSM3827117 | LUNG_N09 | nLung | 2,528 | Yes |
| GSM3827118 | LUNG_N18 | nLung | 4,628 | Yes |
| GSM3827119 | LUNG_N19 | nLung | 3,870 | Yes |
| GSM3827120 | LUNG_N20 | nLung | 5,798 | Yes |
| GSM3827121 | LUNG_N28 | nLung | 3,411 | Yes |
| GSM3827122 | LUNG_N30 | nLung | 3,884 | Yes |
| GSM3827123 | LUNG_N31 | nLung | 4,241 | Yes |
| GSM3827124 | LUNG_N34 | nLung | 5,222 | Yes |
| GSM3827125 | LUNG_T06 | tLung | 3,426 | Yes |
| GSM3827126 | LUNG_T08 | tLung | 3,765 | Yes |
| GSM3827127 | LUNG_T09 | tLung | 3,840 | Yes |
| GSM3827128 | LUNG_T18 | tLung | 3,705 | Yes |
| GSM3827129 | LUNG_T19 | tLung | 4,361 | Yes |
| GSM3827130 | LUNG_T20 | tLung | 4,021 | Yes |
| GSM3827131 | LUNG_T25 | tLung | 4,374 | Yes |
| GSM3827132 | LUNG_T28 | tLung | 4,705 | Yes |
| GSM3827133 | LUNG_T30 | tLung | 4,094 | Yes |
| GSM3827134 | LUNG_T31 | tLung | 5,578 | Yes |
| GSM3827135 | LUNG_T34 | tLung | 3,280 | Yes |
| GSM3827136 | EBUS_06 | tL/B | 2,303 | No |
| GSM3827137 | EBUS_28 | tL/B | 5,182 | No |
| GSM3827138 | EBUS_49 | tL/B | 1,775 | No |
| GSM3827139 | BRONCHO_58 | tL/B | 2,813 | No |
| GSM3827140 | EBUS_10 | mLN | 5,144 | No |
| GSM3827141 | BRONCHO_11 | mLN | 3,178 | No |
| GSM3827142 | EBUS_12 | mLN | 3,115 | No |
| GSM3827143 | EBUS_13 | mLN | 3,550 | No |
| GSM3827144 | EBUS_15 | mLN | 1,105 | No |
| GSM3827145 | EBUS_19 | mLN | 2,112 | No |
| GSM3827146 | EBUS_51 | mLN | 3,275 | No |
| GSM3827147 | LN_01 | nLN | 3,626 | No |
| GSM3827148 | LN_02 | nLN | 3,178 | No |
| GSM3827149 | LN_03 | nLN | 3,013 | No |
| GSM3827150 | LN_04 | nLN | 3,092 | No |
| GSM3827151 | LN_05 | nLN | 3,087 | No |
| GSM3827152 | LN_06 | nLN | 2,936 | No |
| GSM3827153 | LN_07 | nLN | 5,713 | No |
| GSM3827154 | LN_08 | nLN | 4,395 | No |
| GSM3827155 | LN_11 | nLN | 3,788 | No |
| GSM3827156 | LN_12 | nLN | 4,618 | No |
| GSM3827157 | EFFUSION_06 | PE | 4,884 | No |
| GSM3827158 | EFFUSION_11 | PE | 2,943 | No |
| GSM3827159 | EFFUSION_12 | PE | 4,224 | No |
| GSM3827160 | EFFUSION_13 | PE | 4,441 | No |
| GSM3827161 | EFFUSION_64 | PE | 3,812 | No |
| GSM3827162 | NS_02 | mBrain | 2,313 | No |
| GSM3827163 | NS_03 | mBrain | 2,990 | No |
| GSM3827164 | NS_04 | mBrain | 1,904 | No |
| GSM3827165 | NS_06 | mBrain | 1,070 | No |
| GSM3827166 | NS_07 | mBrain | 5,730 | No |
| GSM3827167 | NS_12 | mBrain | 3,182 | No |
| GSM3827168 | NS_13 | mBrain | 4,845 | No |
| GSM3827169 | NS_16 | mBrain | 1,317 | No |
| GSM3827170 | NS_17 | mBrain | 2,409 | No |
| GSM3827171 | NS_19 | mBrain | 3,300 | No |

Local total: 208,506 cells in 58 sample aliases. Origins are `nLung` 42,995
cells/11 samples, `tLung` 45,149/11, `nLN` 37,446/10, `mBrain` 29,060/10,
`mLN` 21,479/7, `PE` 20,304/5, and `tL/B` 12,073/4. The feature source uses
the first two origins only (88,144 cells). Local obs does not contain a patient
identifier. Official GEO/BioSample metadata confirms at least one matched
patient example: `LUNG_N09` is P0009 and the corresponding `LUNG_T09` record is
also P0009. This validates that example only; it is not evidence that all
suffix-matched N/T pairs are patient-matched. [GEO LUNG_T09](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM3827127),
[BioSample LUNG_N09](https://www.ncbi.nlm.nih.gov/biosample/SAMN11882897).

The official GSE record lists a sample feature-summary workbook and both raw
UMI and normalized matrix supplementary files. The workbook is not present in
the inspected local `data/raw/` directory. The local annotation file is
`data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz`; its fields include
`Sample`, `Sample_Origin`, `Cell_type`, `Cell_type.refined`, and
`Cell_subtype`, but no patient ID or treatment/clinical covariates. The
deposited annotation is therefore usable as an input label, but this audit did
not independently re-annotate or validate individual cell labels.

## Local expression datasets and processing lineage

| File | Read-only observed content | Method/provenance interpretation |
|---|---|---|
| `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` | Deposited raw UMI matrix source | The raw AnnData records this as its source. |
| `data/raw/GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz` | Deposited normalized matrix is present locally | GEO describes this representation as log-normalized TPM-like values on log2(TPM+1) scale. It is not declared as the NSCLC feature-store source. The RDS was not converted or processed in this audit. |
| `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz` | 208,506 annotation rows; index joins sample-prefixed barcodes; broad/refined labels | Supplied annotation metadata; local file does not include patient IDs. |
| `data/processed/nsclc_raw.h5ad` | 208,506 × 29,634; integer `X`; gene symbols; full sample/origin and annotation columns | Parse metadata records raw UMI input and the annotation-file join. No matrix layer or `.raw` copy was present in the inspected AnnData. |
| `data/processed/nsclc_feat.h5ad` | 88,144 × 29,634; integer `X`; only 22 `nLung`/`tLung` samples | `uns['bspai_nsclc_feat']` records raw UMI counts, source `data/processed/nsclc_raw.h5ad`, generator `nsclc-feat/1.0`, scope `tLung+nLung`; lymph-node, brain, and pleural-effusion origins excluded. No named H5 layers or `.raw` copy. |
| `data/processed/nsclc.h5ad` | 208,505 × 2,000; 58 sample IDs; QC/HVG/PCA markers true | The project pipeline uses `scanpy.pp.normalize_total(target_sum=1e4)`, `scanpy.pp.log1p`, selects 2,000 HVGs, then scales (`max_value=10`) before PCA. Its X is therefore not raw counts and is altered again by scaling. No layer/raw copy was present. One raw cell (`GGGTCTGTCATAGCAC_NS_03`, `NS_03`, `mBrain`) is not present here. This object is not the declared feature-store source. |

The code path for the latter object is `feature_engineering/preprocessing/pipeline.py`.
The full raw and feature source have exactly matching cell IDs for the 88,144
selected observations. The processed 2,000-gene object has 208,505 cells; all
88,144 cells in the feature-source subset are represented there, but that
overlap does not make its scaled 2,000-gene matrix the source of the existing
11-feature store.

The official `LUNG_T09` GEO page explicitly documents Cell Ranger 2.1.0 UMI
quantification and a per-cell TPM-like log normalization to log2(TPM+1).
That documents the deposited normalized matrix, not the values used in
`nsclc_feat.h5ad`, which is explicitly raw UMI. [Official GEO sample record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM3827127).

## Feature store and per-row tissue composition

The store `data/precomputed_features_nsclc.json` contains 9 rows, schema
version `build_feature_store/1.0`, created `2026-10-16T11:56:08.647081+00:00`,
with canonical order:

1. `target_activity_1`
2. `target_activity_2`
3. `single_ratio_max`
4. `single_ratio_min`
5. `double_positive`
6. `safety_score`
7. `pathway_similarity`
8. `pathway_shared_count`
9. `gene_embedding_similarity`
10. `gene_embedding_distance`
11. `pearson_correlation`

All nine rows have finite numeric values for all 11 keys in the inspected
store. That confirms numerical completeness only. It does not establish an
appropriate biological reference, normalized expression scale, independent
sample-level feature estimate, or clinical validity.

The per-row cell totals and origin counts were recomputed from the backed,
read-only `nsclc_feat.h5ad` observations by selecting each row’s recorded
population labels. These counts show the actual current tissue mixture used by
the builder’s population mask. The current `build_feature_store.py` does not
add an origin filter to that mask.

| Target pair as stored | Selected broad `Cell_type` labels | Selected cells: tLung | Selected cells: nLung | Total |
|---|---|---:|---:|---:|
| EGFR–MET | Endothelial, Epithelial, Fibroblasts | 9,643 | 6,714 | 16,357 |
| ERBB2–ERBB3 | Epithelial, Fibroblasts | 8,988 | 5,373 | 14,361 |
| PDCD1–VEGFA | B, Epithelial, Fibroblasts, T | 32,887 | 17,079 | 49,966 |
| CD274–CTLA4 | Epithelial, Myeloid, T | 34,651 | 31,447 | 66,098 |
| PDCD1–TIGIT | B, NK, T | 24,903 | 18,530 | 43,433 |
| CTLA4–PDCD1 | B, Myeloid, T | 32,693 | 28,378 | 61,071 |
| CD274–TNFRSF9 | Epithelial, Mast, Myeloid, T | 36,460 | 32,526 | 68,986 |
| EGFR–LGR5 | Epithelial, Fibroblasts | 8,988 | 5,373 | 14,361 |
| LAG3–PDCD1 | B, NK, T | 24,903 | 18,530 | 43,433 |

All pairs therefore combine `tLung` and `nLung` cells for features calculated
from the selected pairwise expression vectors: target activities, positive
fractions, double-positive fraction, and Pearson correlation. The feature
builder receives a concatenated selected-cell vector; it does not calculate
these as separate tumor and normal values. The row’s `safety_score` is
different: the intended formula is derived from separate tumor and normal
means. Pathway and embedding features are based on their reference resources,
not tissue composition.

The current store’s row provenance records matrix path, generator, selected
populations, population column, `cells_used`, threshold, embedding path and
pathway path. It does not record a source hash, matrix layer or expression
scale, per-origin selected-cell counts, a patient-level selection, the actual
normal/tumor selectors used for the legacy safety score, safety-reference
type/source, or annotation/pathway/embedding resource versions and hashes.
Top-level provenance is also incomplete. The current CLI builder has newer
provenance checks, but that does not retroactively establish what settings
produced this v1.0 store.

## Feature calculation and data-source review

| Feature group | Implementation and source | Audit finding |
|---|---|---|
| Target activity | `feature_engineering/biological_features/target_activity.py`; mean of caller-provided target vector | The existing store uses raw UMI values from mixed-origin selected cells, despite `docs/feature_manifest.md` describing log-normalized counts. Means can reflect sequencing depth/cell size as well as expression. |
| Single-positive and double-positive | `feature_engineering/biological_features/double_positive.py`; threshold defaults to `0.0` and uses `expr > T` | At threshold zero with raw UMI, this counts nonzero UMI detections in broad populations. The threshold is a project setting, not documented as a validated NSCLC threshold in the primary dataset metadata. |
| Safety | `feature_engineering/biological_features/safety.py`; `dx*dy/(dx+dy)` from tumor minus normal expression differences | Formula requires a defined and comparable expression scale and a biologically justified normal comparator. The legacy row records `safety_reference: null`; `nLung` is described by GEO as distant normal lung, not a verified healthy-donor reference. A retrospective numeric match using tLung/nLung selectors is documented in Task 10D.12, but selectors were not captured in the legacy store. |
| Pathway similarity/shared count | `feature_engineering/biological_features/pathway.py`; local `data/pathways/kegg_hsa_universe.gmt` | Store records KEGG GMT path. No resource release or hash is preserved per legacy row. Project manifest states current store uses KEGG only; pathway overlap is not independent evidence of efficacy. |
| Gene embedding similarity/distance | `feature_engineering/biological_features/gene_embedding.py`; `data/embeddings/gene2vec_dim_200_iter_9.txt` | The store records a path but not the version/hash in the row. Gene2Vec proximity is a computational relationship measure, not biological or clinical evidence of target-pair compatibility. |
| Pearson correlation | `feature_engineering/biological_features/correlation.py`; calculated on the expression vectors passed by the builder | Existing input is raw count data and mixed `tLung`/`nLung` cells. A pooled correlation can reflect origin mixture and sample/cell composition; no patient-stratified correlation is calculated. |
| Population selection | `top_expressing_populations()` in `target_activity.py`, called from `feature_engineering/build_feature_store.py` using `Cell_type` | Broad deposited cell categories are selected from the source object; labels were not revalidated in this audit. The stored calculation pools every matching label and does not preserve per-sample/patient estimates. |

The source metadata identifies `Cell_type` and refined/subtype columns, but
the builder uses broad `Cell_type`. There are nulls in refined labels in the
source; because broad `Cell_type` is used, those nulls do not explain the
present feature-store row completeness. Nevertheless, annotations are
provided categorical labels and have not been independently checked against
marker expression or a second annotation set here. “Cell type” is not
equivalent to a validated cell state, patient-level abundance, or target
activity in malignant cells.

### Reproducibility versus biological validity

`docs/nsclc_task_10d_12_pipeline_corrections.md` records a read-only
retrospective calculation that reproduced the legacy store’s 99 of 99 numeric
feature values using `Sample_Origin=tLung` and `Sample_Origin=nLung` safety
selectors. This supports numerical lineage under those reconstructed
settings; it does not show that those settings were captured when the store
was made, that the old code/source hashes match exactly, or that the resulting
mixed-origin features are biologically appropriate.

The existing store is **not reproducible from its own declared provenance
alone**: the expression scale/layer and safety selectors/reference are
missing. It is retrospectively reproducible only after supplying assumptions
documented later. A successful numerical match is not evidence that the
scientific feature definition is valid or that `nLung` represents healthy or
adjacent normal lung.

## Normalization, sample composition, and inference limits

1. **Raw UMI versus log-normalized values:** raw counts are affected by library
   size and detection depth. A threshold at zero captures detected/nonzero
   counts, while means and correlations remain count-scale quantities. The
   manifest’s log-count description does not match the declared raw-count
   source.
2. **Mixed origin:** selected broad populations contain tumor and distant
   normal cells. The proportions differ by pair (as shown above). This can
   make feature values depend on the mix of samples/origins and the population
   composition, not solely on the target pair.
3. **Patient dependence:** 22 specimens come from 44 total cohort patients,
   with repeated specimens across the full cohort. Local feature-source obs
   lacks patient IDs. The builder pools cells without giving each patient or
   specimen equal weight. Cell-level row counts must not be interpreted as
   independent biological replicates.
4. **Normal comparator:** official GEO calls `nLung` distant normal lung.
   It is not automatically a healthy-donor, matched-normal, or adjacent
   normal cohort. `nLN` is lymph node and cannot be substituted for normal
   lung in a tissue safety calculation.
5. **Primary versus advanced/metastatic material:** the feature source
   explicitly excludes `tL/B`, metastatic sites, normal lymph nodes, and
   pleural effusion. This is a restricted early/distant-normal lung comparison,
   not a representation of the full 58-sample LUAD cohort.
6. **Annotation uncertainty:** use of author-deposited broad labels is
   traceable, but the project has not established patient-level or
   malignant-cell-specific validity for each selected population.
7. **Feature independence:** pathway and embedding values are pair-level
   reference-resource features; they do not provide independent clinical
   evidence. The 9 target pairs remain a small, curated set and all were
   measured on the same pooled dataset.

## Findings: confirmed, inferred, unresolved

### Confirmed from local files or official study metadata

- GSE131907 covers 208,506 cells, 58 samples, and 44 patients across diverse
  tissue origins (official GEO record).
- Local full AnnData has 58 sample IDs and 208,506 cells; the feature source
  has 88,144 raw-count cells from 22 `nLung`/`tLung` samples.
- The current precomputed store has 9 complete rows in canonical 11-feature
  order, all with finite numeric values.
- The recorded selected-population masks include both tumor and normal-origin
  cells for every pair. The computed counts are shown above.
- The primary feature pipeline reads each gene from `adata.X`; the source
  metadata declares that X as raw UMI counts.
- The preprocessing pipeline normalizes, log-transforms, selects HVGs, then
  scales the separate 2,000-gene `nsclc.h5ad` object for PCA.
- The GEO sample record describes the distributed normalized matrix as
  log2(TPM+1); it is distinct from the local feature source.
- The legacy store provenance omits enough settings to prevent reproduction
  from recorded metadata alone.
- Official sample records confirm `LUNG_N09` and `LUNG_T09` map to patient
  P0009.

### Inferred, and requiring scientific review

- Raw-count mean/correlation features can be influenced by library size,
  sample composition, and the mixed tumor/normal pool. This follows from the
  calculation and input design; the size and direction of bias have not been
  quantified here.
- Mixing `tLung` and distant `nLung` may blur tumor-associated expression
  contrasts in activity/positive/correlation features. Whether this is
  acceptable depends on the intended feature definition; no preferred
  alternative is asserted.
- The 2,000-gene scaled PCA object is not a scientifically equivalent
  replacement for the feature source simply because it shares most source
  cells.

### Unresolved from available evidence

- Patient IDs for every local sample alias and whether each same-suffix N/T
  pair is patient-matched; local AnnData does not contain the IDs. The GEO
  feature-summary workbook is not present locally and was not downloaded.
- The historical normalization/feature configuration used to produce the
  legacy store, beyond the retrospective numeric reproduction documented in
  Task 10D.12.
- Whether feature definitions should use tumor-only, separate tumor/normal,
  matched patient-level comparisons, or another scientifically justified
  design.
- Whether the deposited broad cell annotations are sufficiently accurate for
  the intended biological interpretation and which population column is
  appropriate.
- Whether the selected normal reference is clinically and biologically
  suitable for a safety score.
- Whether raw count or normalized expression is the justified scale for each
  of the expression features under the intended methodology.

## Required resolution before NSCLC pilot work

1. Obtain and review official per-sample metadata (including patient IDs,
   specimen/site, stage and treatment status) and create a documented,
   verified local mapping. Keep missing metadata missing; do not infer IDs
   solely from alias suffixes.
2. Scientific owners must specify the feature estimand for each calculation:
   intended cell populations, tumor/normal role, sample/patient weighting,
   expression scale, and positive-expression threshold. This review must
   explicitly decide how distant normal lung is used and must not call it
   healthy or adjacent without evidence.
3. Reconcile `docs/feature_manifest.md` with the actual intended data scale
   and implementation. Record the chosen matrix/layer, normalization method,
   QC decisions, threshold, selectors, counts by specimen/origin, and source
   hashes in new provenance. Do not retroactively invent metadata for the
   legacy store.
4. Validate broad/refined cell annotations for the populations that the
   selected target pairs actually use; record evidence and annotation source.
5. Assess feature stability at the specimen/patient level rather than treating
   cells as independent replicates. If a patient-level comparison is chosen,
   verify matching from source metadata before grouping tumor and normal.
6. Only after the methodology is agreed and authorized should a separately
   approved implementation create a new versioned feature output. Preserve
   the current store and original datasets. Then rerun integrity and
   provenance checks before revisiting model readiness.

## Recommendation

The cohort is valuable source material, but the current NSCLC feature store
is not ready to support scientific claims or an exploratory ranking pilot.
Nine complete numeric rows are not enough to resolve the central scale,
reference, population-mixing, and patient-dependence issues. Keep model
training and any new feature-store generation paused until the unresolved
methodology decisions and provenance requirements above are reviewed and
explicitly authorized.

## Files inspected

- `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz`
- `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz`
- `data/raw/GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz`
- `data/processed/nsclc_raw.h5ad`
- `data/processed/nsclc_feat.h5ad`
- `data/processed/nsclc.h5ad`
- `data/precomputed_features_nsclc.json`
- `feature_engineering/build_feature_store.py`
- `feature_engineering/feature_builder.py`
- `feature_engineering/feature_schema.py`
- `feature_engineering/preprocessing/pipeline.py`
- `feature_engineering/biological_features/target_activity.py`
- `feature_engineering/biological_features/double_positive.py`
- `feature_engineering/biological_features/correlation.py`
- `feature_engineering/biological_features/safety.py`
- `feature_engineering/biological_features/pathway.py`
- `feature_engineering/biological_features/gene_embedding.py`
- `docs/feature_manifest.md`
- `docs/dataset_inventory.md`
- `docs/nsclc_task_10d_12_pipeline_corrections.md`
- `docs/dataset_integrity.json`
- `data/pathways/kegg_manifest.json`
- `feature_engineering/biological_features/gene2vec_manifest.json`

## Safety confirmation

No model training, feature generation, preprocessing, source-code modification,
dataset modification, feature-store modification, checkpoint modification,
database change, or Docker change was performed. The AnnData files were opened
read-only in backed mode for metadata inspection and closed without writes.
