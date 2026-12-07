# Task 10D.115 — HCC Independent-Reference Recovery and Reproduction (GSE149614)

**Report date:** 2026-12-07  
**Primary HCC dataset:** `GSE156625` (Sharma et al., *Cell* 2020)  
**External reference comparator:** `GSE149614` (Lu et al., *Nature Communications* 2022, DOI `10.1038/s41467-022-32283-3`)  
**Authoritative biological validation decision (UNCHANGED):** **`PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING`**  
**Qualified human scientific review status (UNCHANGED):** **`HUMAN SCIENTIFIC REVIEW PENDING`**

> [!IMPORTANT]
> Completing computational reproduction of `GSE149614` closes the prior **missing-artifact and non-reproducibility gap** ([Task 10D.86](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_86_hcc_final_biological_validation_and_human_review.md), [Task 10D.108](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_108_hcc_remaining_validation_gaps.md) `GAP-IR-01`/`GAP-IR-02`), but it does **not** establish independent participants (`GAP-IR-03`), upgrade any cluster classification, or replace qualified human scientific review (`GAP-GV-01`).

---

## 1. Executive Summary

We recovered, verified, and end-to-end reproduced the public `GSE149614` reference analysis and 21-cluster `GSE156625` concordance evaluation using reproducible Python scripts ([hcc_validation_lib.py](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/scripts/task_10d_115/hcc_validation_lib.py), [reproduce_gse149614_reference.py](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/scripts/task_10d_115/reproduce_gse149614_reference.py), [reproduce_hcc_local_concordance.py](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/scripts/task_10d_115/reproduce_hcc_local_concordance.py)) and automated tests ([test_hcc_gse149614_reference_repro.py](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/tests/feature_engineering/test_hcc_gse149614_reference_repro.py)).

Key verified outcomes:
1. **Bit-exact reference integrity:** Recomputed SHA-256 digests for `GSE149614_HCC.metadata.updated.txt.gz` (`4c547861...`) and `GSE149614_HCC.scRNAseq.S71915.count.txt.gz` (`6010d634...`) match [Task 10D.71](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_71_hcc_independent_validation_report.md) and Task 10D.73 records byte-for-byte across all `71,915` cells × `25,712` gene rows (`0` invalid rows, `100%` barcode/sample crosswalk match, `54/54` unique panel genes).
2. **Exact 21-cluster reconciliation:** Running Task 10D.73 v1.1 operational criteria on local full-gene `GSE156625` raw counts (`73,589 × 33,694`, SHA-256 `f3c34033...`) reproduces **`5` Supported (broad-lineage only: clusters 7, 12, 13, 14, 15), `8` Partially supported (`0, 2, 5, 9, 17, 18, 19, 20`), `5` Ambiguous (`4, 6, 8, 10, 11`), `3` Not assessable (`1, 3, 16`), and `0` Unsupported**—matching Task 10D.73 v4 / 10D.86 / 10D.108 totals identically across all-sites, `Tumor+Normal`, and `Tumor`-only external reference sensitivity slices.
3. **Same-study vs cross-study distinction:** Same-study Sharma *et al.* `louvain` (29 clusters) vs BSPAI `leiden` (21 clusters) yields `ARI = 0.437`, confirming they are non-bijective same-cohort partitions rather than independent external validation.
4. **Cohort independence caveat:** `GSE149614` (`HCC01`–`HCC10`) and `GSE156625` (`P1`–`P15`, `HN1`) are accession- and publication-distinct with zero barcode or identifier overlap, **but participant non-overlap is NOT proven** because anonymized public metadata lack cross-study donor/SNP linkage (`GAP-IR-03` remains `UNKNOWN_NOT_EXCLUDED`).
5. **T/NK subcluster evidence:** Inspection of GSE149614's `14` anonymous `res.3` clusters (`>=50` cells within the `25,591`-cell pooled `T/NK` compartment) confirms internal transcriptional substructure (including Treg-enriched `res.3='9'` and NK-enriched `res.3='8'`), but no public subcluster annotation key exists to adjudicate BSPAI's 5 Ambiguous and 4 Partially supported T/NK clusters (`GAP-LR-01`/`LR-02`).

---

## 2. Source Integrity, Metadata, Barcode Mapping, and Checksums

### 2.1 Recovered GSE149614 Staged Reference Artifacts

Stored under `.gitignore`-covered `data/processed/experiments/hcc_reference_gse149614_v1/`:

| File | Bytes | Verified Content | Recomputed SHA-256 | Matches Documented Hash |
|---|---:|---|---|---|
| `GSE149614_HCC.metadata.updated.txt.gz` | `489,882` | `71,915` unique `Cell` IDs × `8` columns (`Cell`, `sample`, `res.3`, `site`, `patient`, `stage`, `virus`, `celltype`); `21` samples; `10` patients (`HCC01`–`HCC10`); `4` sites (`Tumor`: `34,414`, `Normal`: `28,687`, `PVTT`: `5,971`, `Lymph`: `2,843`); `6` broad `celltype` labels (`T/NK`: `25,591`, `Hepatocyte`: `20,782`, `Myeloid`: `15,947`, `B`: `3,685`, `Endothelial`: `3,644`, `Fibroblast`: `2,266`); `53` `res.3` clusters | `4c547861aec44be917ed2340645d6b30009fff4c77853e878fd61c037bc6e8c8` | **Yes** (`Task 10D.71/73`) |
| `GSE149614_HCC.scRNAseq.S71915.count.txt.gz` | `165,349,783` | `25,712` unique gene rows × `71,915` cell columns matching `metadata.Cell` in exact sequence; `0` invalid/negative/non-integer rows; `54/54` unique panel symbols present once; min/median/max UMI per cell `723` / `4,581.0` / `153,832` | `6010d634ad9a22f30b3331d2dfbbdd7934b52aae54e25182d93c69c451ab46bf` | **Yes** (`Task 10D.71/73`) |
| `gse149614_sample_crosswalk_v1.tsv` | `1,245` | `21` sample rows (`stage`, `virus`, `n_cells`, per-lineage counts); `100%` exact count and patient/site reconciliation across all `71,915` cells and `6` celltypes | `6686834e2b124ff0631237d5cce79b3504a12b853166f1bd608c6958d98a9859` | **Verified** |
| `ensembl_symbol_mapping_v1.json` | `14,955` | Ensembl REST GRCh38 lookup (`2026-12-06`): `54/54` unique panel symbols status `MAPPED` | `2be37249af983d91ee354c725afb3c59b328d9dc7e12127b02f0b9d5f8b17b63` | **Verified** |

### 2.2 Local GSE156625 Inputs and Generated Machine-Readable Outputs

| Artifact | Bytes | Recomputed SHA-256 | Notes / Alignment |
|---|---:|---|---|
| [task_10d_73_hcc_validation_criteria.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_73_hcc_validation_criteria.md) | `7,208` | `980164b3192136b61a75f083370c7eda7ef75a4a363b3176a74b37a13f901989` | Frozen v1.1 operational criteria; matches Task 10D.73/10D.108 |
| `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` | `1,206,307,251` | `8bdc4a67af1fa6eb9875fc33c82345bfbd472fab2d941a0aff1196ea4215e56a` | `73,589 × 2,000` scaled HVGs; matches Task 10D.73/86 |
| `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad` | `121,907,574` | `f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50` | `73,589 × 33,694` `int32` CSR; `54/54` panel symbols unique; matches Task 10D.73/86 |
| `data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz` | `400,690` | `6d1bc2e3d88b96d901d28db6c035a24765c076fe42c5842774ed4246b650f646` | Exact `73,589/73,589` cell ID & `patient_tumorsection` order match |
| `data/processed/hcc_logcounts.h5ad` | `405,610,707` | `45e3b0e85d8c77e77344a50678b8c373c24be271dd1fb0854daaecb9212b7062` | Exact `obs_names` match; used read-only for same-study `louvain` (`0..28`) |
| [cluster_lineage_map.csv](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/processed/hcc_v2/cluster_lineage_map.csv) | `2,651` | `a91b762c273d33b627669a43d52423f705fa829aa58f9da64429fd87c9040eab` | Legacy Sharma 29-cluster lineage table (non-independent) |
| [sample_patient_crosswalk.csv](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/processed/hcc_v2/sample_patient_crosswalk.csv) | `1,987` | `c59bb60e4a30d97feef9dcc11cbb98cea2deb96ec310e7e93a6a71980d444227` | `58` library rows (`14` HCC + `HN1`) |
| `gse149614_reproduced_summary.json` *(generated)* | `79,001` | `3b78f41d318f0f29f07b1e25691aad74572fd9491169c69000cc3351d2d3fd9a` | Reproduced GSE149614 overall, patient, site, and `res.3` output |
| `hcc_local_reproduced_validation.json` *(generated)* | `93,265` | `6c0b7beb566647984713903ccf5f7a375d49f462520862fe7e2b4ebc854daf4e` | Full 21-cluster local+external metrics, site slices, overlap & T/NK audits |
| `hcc_local_reproduced_clusters.csv` *(generated)* | `2,896` | `c1e94153208ba809d2debd81a1d839454c87d6d8b7ba5d3671dad6b87ffa25dd` | 21-row cluster summary table |

**Inherited `obs.n_counts` provenance check:** Reproduced identically—full-gene (`33,694`-gene) raw UMI sums differ from legacy `obs.n_counts` (`19,852`-gene legacy sum) in **`21,435`** cells with max absolute difference **`2,139.0`**. Normalized CP10k/`log1p` summaries therefore use verified full-gene library totals.

---

## 3. Reproduced Reference Marker Concordance & Site/Patient Separation

### 3.1 GSE149614 Pooled, Patient-Level, and Site-Level Breakdown (`71,915` cells)

| Marker Panel | GSE149614 Label (`n`) | All Sites Exp vs Other (`Ratio`) | All Patients `≥20` (`Pos/Tot`, Median [IQR]) | Tumor Only (`Ratio`, `Pat`) | Normal Only (`Ratio`, `Pat`) | `PVTT` (`Ratio`, `Pat`) | `Lymph` (`Ratio`, `Pat`) | Tumor+Normal (`Ratio`, `Pat`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Hepatocyte` | `Hepatocyte` (`20,782`) | `69.68%` vs `27.23%` (`2.56×`) | `10/10`, `68.64%` [`57.16–81.12`] | `73.40%` vs `37.32%` (`1.97×`, `10/10`) | `70.72%` vs `19.91%` (`3.55×`, `8/8`) | `55.20%` vs `25.62%` (`2.15×`, `2/2`) | `65.23%` vs `25.17%` (`2.59×`, `1/1`) | `73.10%` vs `27.38%` (`2.67×`, `10/10`) |
| `Endothelial` | `Endothelial` (`3,644`) | `54.34%` vs `5.91%` (`9.20×`) | `9/9`, `50.17%` [`47.46–55.68`] | `60.79%` vs `5.63%` (`10.81×`, `7/7`) | `48.49%` vs `7.42%` (`6.53×`, `8/8`) | `56.54%` vs `2.88%` (`19.62×`, `2/2`) | `50.60%` vs `1.09%` (`46.44×`, `1/1`) | `54.33%` vs `6.44%` (`8.44×`, `9/9`) |
| `Fibroblast_HSC` | `Fibroblast` (`2,266`) | `67.45%` vs `6.97%` (`9.68×`) | `9/9`, `65.01%` [`60.30–66.03`] | `70.55%` vs `8.62%` (`8.19×`, `7/7`) | `48.52%` vs `2.90%` (`16.74×`, `8/8`) | `79.65%` vs `18.84%` (`4.23×`, `2/2`) | `77.02%` vs `4.19%` (`18.39×`, `1/1`) | `65.98%` vs `5.97%` (`11.05×`, `9/9`) |
| `Myeloid` | `Myeloid` (`15,947`) | `68.12%` vs `26.49%` (`2.57×`) | `10/10`, `66.29%` [`63.95–71.72`] | `66.84%` vs `30.50%` (`2.19×`, `10/10`) | `67.41%` vs `21.88%` (`3.08×`, `8/8`) | `78.64%` vs `33.57%` (`2.34×`, `2/2`) | `63.52%` vs `13.71%` (`4.63×`, `1/1`) | `67.07%` vs `26.46%` (`2.53×`, `10/10`) |
| `T_cell` | `T/NK` (`25,591`) | `52.97%` vs `9.15%` (`5.79×`) | `10/10`, `51.59%` [`46.86–56.51`] | `54.11%` vs `8.70%` (`6.22×`, `10/10`) | `52.55%` vs `12.36%` (`4.25×`, `8/8`) | `48.05%` vs `6.93%` (`6.94×`, `2/2`) | `58.27%` vs `4.55%` (`12.82×`, `1/1`) | `52.98%` vs `9.74%` (`5.44×`, `10/10`) |
| `NK` | `T/NK` (`25,591`) | `24.37%` vs `7.34%` (`3.32×`) | `10/10`, `22.29%` [`18.85–27.45`] | `15.10%` vs `6.05%` (`2.50×`, `10/10`) | `28.70%` vs `12.54%` (`2.29×`, `8/8`) | `14.35%` vs `5.66%` (`2.53×`, `2/2`) | `9.15%` vs `2.05%` (`4.46×`, `1/1`) | `24.91%` vs `7.90%` (`3.15×`, `10/10`) |
| `B_plasma` | `B` (`3,685`) | `60.81%` vs `18.28%` (`3.33×`) | `9/9`, `53.85%` [`49.34–65.43`] | `63.57%` vs `16.86%` (`3.77×`, `9/9`) | `59.28%` vs `19.17%` (`3.09×`, `8/8`) | `56.97%` vs `21.21%` (`2.69×`, `2/2`) | `50.92%` vs `20.22%` (`2.52×`, `1/1`) | `61.78%` vs `17.91%` (`3.45×`, `9/9`) |
| `Treg` | `T/NK` *(pooled)* | `10.06%` vs `2.53%` (`3.97×`) | `10/10`, `8.84%` [`7.02–12.28`] | `17.04%` vs `2.74%` (`6.22×`, `10/10`) | `6.68%` vs `2.11%` (`3.17×`, `8/8`) | `17.38%` vs `2.89%` (`6.01×`, `2/2`) | `26.39%` vs `1.30%` (`20.24×`, `1/1`) | `9.56%` vs `2.56%` (`3.73×`, `10/10`) |

*Note on precision:* Exact 4-decimal mean for `Endothelial` across all `3,644` cells is `54.3450%` (rounded to two decimals in Python banker's rounding as `54.34%` vs Task 10D.71 string `54.35%`).

### 3.2 Local GSE156625 Site-Level & Patient-Level Concordance Summary (Excluding Healthy Donor `HN1`)

- **Classification invariance across reference site slices:** All-sites GSE149614, `Tumor+Normal` GSE149614, and `Tumor`-only GSE149614 each yield identical cluster classification totals: **`Supported: 5`, `Partially supported: 8`, `Ambiguous: 5`, `Not assessable: 3`, `Unsupported: 0`**.
- **Notable site-specific behaviors inside GSE156625 (`Tumor` `57,254`, `Adjacent_normal` `15,947`, `HN1` `388`):**
  - **Cluster `7` (`Myeloid`, `5,641` cells):** Strong in both `Tumor` (`47.56%` vs `2.79%`, `14/14` patients) and `Adjacent_normal` (`40.37%` vs `4.92%`, `11/11` patients), concordant with GSE149614 Tumor (`2.19×`, `10/10`) and Normal (`3.08×`, `8/8`).
  - **Cluster `12` (`B_plasma`, `1,398` cells):** Concordant locally in `Tumor` (`59.07%` vs `8.30%`, `6/6`) and `Adjacent_normal` (`46.83%` vs `8.69%`, `8/8`), matching GSE149614 Tumor (`3.77×`, `9/9`) and Normal (`3.09×`, `8/8`).
  - **Clusters `13` & `14` (`Endothelial`):** Cluster `13` (`7,473` cells, `82.2%` Tumor) passes Tumor (`14/14`) and Adjacent_normal (`7/7`), whereas Cluster `14` (`3,736` cells) is **`53.0%` Adjacent_normal** and shows lower patient consistency in Tumor (`6/8` Tumor patients positive vs `9/9` Adjacent_normal patients positive).
  - **Cluster `15` (`Fibroblast_HSC`, `1,908` cells):** Markedly stronger locally in `Tumor` (`55.42%` vs `1.10%`, `7/7`) than `Adjacent_normal` (`17.47%` vs `1.04%`, `4/4`), mirroring the Tumor vs Normal contrast observed in GSE149614 (`70.55%` vs `48.52%`), **while remaining threshold-sensitive locally due to `P2` contributing `59.895%` (`1,141 / 1,905` HCC cells, `59.801%` if HN1 included)**.
  - **Cluster `16` (`Cholangiocyte_epithelial`, `343` cells):** `89.5%` `Adjacent_normal` (`5/5` AdjN patients vs `0/0` eligible Tumor patients); lacks external comparator in GSE149614 (`Not assessable`).
  - **Clusters `17`–`20` (`Hepatocyte`):** `99.5%–100.0%` Tumor-section locally (`6/6` in C17, `1/1` in C18–C20), yet dominated by single patients (**C17:** `P7` `67.53%`; **C18:** `P15` `99.51%`; **C19:** `P8` `99.50%`; **C20:** `P9` `97.69%`). External hepatocyte markers agree broadly (`1.97×` Tumor, `3.55×` Normal), but cross-patient reproducibility and malignant identity are **not** established.

---

## 4. Cross-Study Cohort & Participant Overlap Audit (`GSE156625` vs `GSE149614`)

Machine-readable audit (`cohort_overlap_audit` in `hcc_local_reproduced_validation.json`):

| Dimension | Local Cohort (`GSE156625`, Sharma *et al.* 2020) | Reference Cohort (`GSE149614`, Lu *et al.* 2022) | Overlap / Comparability Finding |
|---|---|---|---|
| **Cells** | `73,589` | `71,915` | `0` shared cell barcode strings |
| **Patients** | `14` HCC (`P1–P11`, `P13–P15`) + `1` healthy donor (`HN1`) | `10` HCC (`HCC01`–`HCC10`), `0` healthy donors | `0` shared patient identifier strings |
| **Specimens / Libraries** | `58` (`patient_tumorsection`; multi-sector `T1..T5`, `PNC`/`PIC`, paired `N`) | `21` (`sample`: `Tumor`, `Normal`, `PVTT`, `Lymph`) | `0` shared sample identifier strings |
| **Sites Sampled** | Primary Tumor (`57,254`), Adjacent-normal (`15,947`), `HN1` (`388`) | Tumor (`34,414`), Normal (`28,687`), `PVTT` (`5,971`), `Lymph` (`2,843`) | GSE149614 includes metastatic/vascular invasion sites absent locally |
| **Viral Status Breakdown** | `6` Viral-positive HCC, `8` Viral-negative HCC (+ negative `HN1`) | `5` HBV, `2` HCV, `3` non-viral/unspecified | Both multi-etiology HCC cohorts |
| **Donor Linkage / Genotypes** | Anonymized public matrix | Anonymized public matrix; raw FASTQ/BAM controlled at EGA (`EGAC00001001616`) | **No cross-study donor key or SNP fingerprint available locally** |

**Explicit classification:** **`ACCESSION_AND_STUDY_DISTINCT_PARTICIPANT_OVERLAP_UNKNOWN`**.
While accession numbers, publications, sample architectures, and barcode/patient namespaces are completely disjoint, **true participant independence (`participant_non_overlap_proven = False`) is NOT demonstrated** without protected donor identifiers or genotype matching (`GAP-IR-03`).

---

## 5. T/NK Subcluster Evidence and Limitations

### 5.1 Local GSE156625 T / NK / Treg Compartments (`10` clusters)

| Cluster | Status (Panel) | Cells (`T% / AdjN% / HN1%`) | `T_cell` / `NK` / `Treg` Panel Mean | Co-det. `Δ` `T` / `NK` (pp) | Key Gene Detection (`CD3D / TRAC / CD8A / NKG7 / GNLY / KLRF1 / FOXP3`) | Same-Study `louvain` Majority |
|---:|---|---:|---:|---:|---|---|
| **0** | `Partially supported` (`T_cell`) | `12,982` (`84.7/14.3/1.0`) | `46.68% / 7.67% / 6.37%` | `+45.44 / -14.70` | `65.8 / 56.0 / 17.9 / 34.3 / 1.8 / 1.8 / 1.3%` | `CD4 T-helper` (`53.6%`), `CD8 cytotoxic T` (`32.2%`) |
| **2** | `Partially supported` (`T_cell`) | `5,653` (`96.2/3.7/0.1`) | `44.37% / 19.10% / 6.32%` | `+35.76 / +14.48` | `61.1 / 56.5 / 14.8 / 55.2 / 27.3 / 9.7 / 1.4%` | `CD4 T-helper` (`61.3%`), `NK/NKT` (`28.4%`) |
| **5** | `Partially supported` (`T_cell`) | `369` (`82.1/17.9/0.0`) | `50.03% / 19.51% / 13.82%` | `+41.85 / -5.98` | `74.3 / 64.2 / 51.5 / 85.9 / 6.5 / 2.7 / 2.7%` | `CD8 cytotoxic T` (`75.6%`) |
| **9** | `Partially supported` (`T_cell`) | `449` (`83.1/16.7/0.2`) | `53.67% / 8.29% / 6.96%` | `+47.33 / -9.11` | `72.8 / 60.4 / 19.2 / 33.4 / 6.2 / 1.3 / 2.5%` | `CD4 T-helper` (`55.9%`), `CD8 cytotoxic T` (`32.1%`) |
| **4** | `Ambiguous` (`NK`) | `6,361` (`54.2/43.9/1.9`) | `27.40% / 35.09% / 3.64%` | `+4.15 / +51.25` | `44.4 / 27.4 / 16.2 / 84.2 / 61.6 / 24.9 / 0.3%` | `NK/NKT` (`67.4%`), `CD8 cytotoxic T` (`22.6%`) |
| **6** | `Ambiguous` (`NK`) | `2,248` (`31.5/68.4/0.0`) | `27.91% / 29.38% / 3.96%` | `+4.95 / +34.94` | `43.2 / 28.9 / 13.5 / 64.2 / 52.8 / 24.3 / 0.5%` | `NK/NKT` (`88.5%`) |
| **8** | `Ambiguous` (`T_cell`) | `4,784` (`56.0/42.6/1.4`) | `33.76% / 25.14% / 6.19%` | `+15.34 / +24.34` | `46.9 / 39.0 / 20.7 / 71.1 / 24.0 / 24.7 / 0.3%` | `NK/NKT` (`54.3%`), `CD8 cytotoxic T` (`32.3%`) |
| **10** | `Ambiguous` (`T_cell`) | `3,674` (`72.0/27.9/0.1`) | `33.95% / 19.21% / 6.10%` | `+16.46 / +16.61` | `51.6 / 39.0 / 13.1 / 52.9 / 30.7 / 10.4 / 1.5%` | `NK/NKT` (`33.8%`), `CD8 cytotoxic T` (`25.0%`) |
| **11** | `Ambiguous` (`T_cell`) | `796` (`83.0/16.8/0.1`) | `48.52% / 21.06% / 13.07%` | `+34.89 / +11.13` | `66.8 / 61.7 / 28.1 / 66.8 / 22.1 / 11.3 / 3.3%` | `NK/NKT` (`57.2%`), `CD8 cytotoxic T` (`23.6%`) |
| **1** | `Not assessable` (`Treg`) | `3,018` (`87.8/11.9/0.3`) | `56.33% / 4.31% / 20.76%` | `+52.93 / -12.00` | `78.0 / 75.9 / 5.7 / 14.3 / 5.2 / 1.7 / 12.9%` | `Treg` (`47.8%`), `CD4 T-helper` (`40.6%`) |

### 5.2 GSE149614 Anonymous `res.3` T/NK Subclusters (`14` subclusters `≥50` cells within `25,591` T/NK cells)

All `14` `res.3` subclusters with `≥50` T/NK cells belong 100% to `celltype = "T/NK"`:
- **Treg-enriched subcluster (`res.3 = '9'`, `2,120` cells, `10` patients `≥20`):** `Treg 42.98%` (`FOXP3 24.34%`), `T_cell 62.19%` (`CD3D 88.54%`, `TRAC 88.77%`, `CD8A 6.56%`), `NK 9.02%` (`KLRF1 2.08%`).
- **NK-enriched subcluster (`res.3 = '8'`, `2,139` cells, `9` patients):** `NK 44.18%` (`NKG7 97.62%`, `KLRF1 76.53%`), `T_cell 14.46%` (`CD3D 17.02%`, `TRAC 13.93%`).
- **T-enriched subclusters (`res.3 = '2'`, `'11'`, `'20'`, `'35'`, `1,070–3,305` cells):** `T_cell 60.09%–69.72%`, `KLRF1 2.06%–6.35%`, separating `CD8A`-low (`'35'`: `7.48%`, `'20'`: `13.23%`) vs `CD8A`-higher (`'2'`: `35.25%`, `'11'`: `42.86%`).
- **Mixed cytotoxic/NKT-like (`res.3 = '1'`, `'13'`, `'14'`, `'18'`, `'25'`, `'28'`, `'32'`):** intermediate co-expression of `CD3D`/`TRAC` (`34%–81%`) alongside `NKG7` (`54%–97%`) and `KLRF1` (`13%–48%`).
- **Patient-specific subcluster (`res.3 = '51'`, `133` cells, `1` patient `≥20`):** `T_cell 80.75%`, `CD8A 91.73%`, `NKG7 98.50%`, `Treg 43.98%` (`FOXP3 0.75%`).

**Limitation:** Public GSE149614 metadata export only anonymous integers (`res.3`) and one pooled `"T/NK"` label. Without an authoritative subcluster mapping or orthogonal reference (e.g., separate FACS-sorted/annotated `CD4`, `CD8`, `Treg`, `NK`, `NKT`, MAIT panels), `GSE149614` cannot validate BSPAI T-cell subtypes, `C1` Treg identity, or `C4/C6/C8/C10/C11` T-vs-NK conflicts.

---

## 6. Reconciliation, Remaining Gaps, and Verification

### 6.1 Reconciliation Against Previous Assessments

- **Closed gaps:** Task 10D.108 `GAP-IR-01` (missing GSE149614 inputs) and `GAP-IR-02` (missing analysis code and machine-readable outputs) are **resolved**.
- **Unchanged biological validation status:** Preserved identically as **`PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING`** (`5` Supported broad-lineage, `8` Partially supported, `5` Ambiguous, `3` Not assessable, `0` Unsupported).
- **Unresolved remaining gaps:** `GAP-IR-03` (participant overlap unknown), `GAP-LR-01..04` (pooled T/NK; absent Treg, mast, cholangiocyte comparators), `GAP-PR-01..04` (C17–C20 single-patient concentration, C15 `59.895%` cutoff sensitivity), `GAP-OV-01..04` (no CNV/malignancy, protein/CITE-seq, spatial, or clinical outcome validation), `GAP-CT-01..02` (unexplained `obs.n_counts` mismatch provenance & unvalidated thresholds), `GAP-PP-01..02` (unretrieved normalized GSE149614 expression file; missing Task 10D.70 manifest), and `GAP-GV-01..02` (qualified human review & owner sign-off pending).
- **Next scientific requirements:**
  1. Complete qualified human review using the [Task 10D.112 HCC Handoff Package](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_112_hcc_human_reviewer_handoff.md).
  2. Benchmark `C0, C1, C2, C4, C5, C6, C8, C9, C10, C11, C3, C16` against external atlases with explicit resolved `T`/`NK`/`NKT`/`Treg`/`Mast`/`Cholangiocyte` labels (e.g., `GSE115469`, `GSE124395`, or CITE-seq HCC references).
  3. Run CNV inference (`inferCNV`/`copyKAT` style) + patient-matched controls before making any malignant claim on `C17`–`C20`.

### 6.2 Execution & Test Verification Results

- `python scripts\task_10d_115\reproduce_gse149614_reference.py`: exited `0` in `364.09s`, verified exact SHA-256 hashes, `71,915` × `25,712` integrity, crosswalk alignment, site/patient metrics, and `14` `res.3` T/NK subclusters (`>=50` cells).
- `python scripts\task_10d_115\reproduce_hcc_local_concordance.py`: exited `0` in `40.07s`, reproduced `5/8/5/3/0` cluster totals (identical across All, Tumor+Normal, and Tumor-only external slices), `obs.n_counts` mismatch (`21,435` cells, max diff `2,139.0`), same-study `ARI = 0.437`, overlap audit, and T/NK gene profiles.
- `python -m pytest -v -o addopts="" tests/feature_engineering/test_hcc_gse149614_reference_repro.py`: **`5 passed in 4.78s`** (covers both pure unit helpers and `external_artifact` verification of the reproduced JSON outputs).
- `python -m pytest -q tests/feature_engineering/test_hcc_gse149614_reference_repro.py`: **`4 passed, 1 deselected in 2.80s`** (`1 deselected` = `external_artifact` test skipped under default [pytest.ini](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/pytest.ini)).
- `git diff --check`: exited `0`; source data and unrelated worktree changes preserved without commits or pushes.
