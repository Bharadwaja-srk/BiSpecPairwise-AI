# Clinical outcome training decision, 6 December 2026

Base main d68e79c. The evidence branch at 1feebb4 includes main, the 28-record label proposal and a screen of 600 registry studies. These are overlapping evidence sources with different units, so their counts cannot be added.

## Prediction and population

Zhang et al. ranked target combinations by development progression from preclinical through approval. Replicating that objective would measure development maturity. This clinical extension asks a different question: in treatment-naive patients aged 18–75 with resectable locally advanced HNSCC, which of two bispecific regimens on the same neoadjuvant chemotherapy backbone yields a higher probability of pathological complete response at surgery around week 9–10? The proposed effect is the between-arm difference in pCR probabilities in the randomized population, with prespecified handling of patients who do not undergo surgery. Endpoint protocol and scientific approval are pending. [Research paper](https://doi.org/10.1007/s00432-024-05740-3)

A randomized comparison estimates the effect of assigning the **regimens** in that setting. Mapping that effect to the component target pairs requires reviewed drug-to-target mapping and evidence or a justified assumption about molecule, dose, schedule and backbone effects. Keep ties or imprecise directions unresolved. A claim about a new molecule targeting the same pair needs independent validation. Analyze resectable NSCLC pCR and metastatic NSCLC response separately. HCC first-line ORR from different cohorts and PDAC biomarker-selected response remain outside these populations.

## Arm-level review

The registry passages below are located in Arms and Interventions and Primary or Secondary Outcome Measures. Blank analyzed denominators, effects and confidence intervals in evidence.csv mean the required arm-specific values were not verified. Planned enrollment is never used as an analyzed denominator.

| Trial and population | Required contrast and exact source locator | Decision |
|---|---|---|
| NCT06444009, untreated resectable locally advanced HNSCC | Ivonescimab vs cadonilimab, both with nab-paclitaxel and cisplatin. The third arm uses penpulimab. Primary measure “pCR”, assessed after surgery around weeks 9–10. | Direct design lead. Registry last updated 2024-12-02 had no posted results. No verified arm-specific pCR numerators, denominators or comparative uncertainty. [Registry](https://clinicaltrials.gov/study/NCT06444009) |
| NCT05061550, newly diagnosed resectable stage IIA–IIIB NSCLC | Volrustomig (arm 3, dose exploration) vs rilvegostomig (arm 6), each with chemotherapy. Primary measure “Number of participants with pathological complete response (pCR)” around 15 weeks. | Registry last updated 2026-10-21 had no results. The primary publication's abstract reports modified intention-to-treat pCR for arms 1, 2 and 4: 15/74, 18/70 and 19/54. Supplementary Table 1 reports adverse events in those same arms. Neither supplies arms 3 and 6. Concurrent comparable randomization and backbone equivalence also need verification. [Registry](https://clinicaltrials.gov/study/NCT05061550) · [Publication and supplementary information](https://doi.org/10.1038/s41591-025-03746-z) |
| NCT04686305, unresectable advanced or metastatic nonsquamous NSCLC, with part-specific eligibility | Volrustomig vs rilvegostomig with T-DXd in arms 3A/4A and with T-DXd plus carboplatin in 3B/4B. Secondary measure “Confirmed Objective Response Rate (ORR)” around 12 months. Primary outcome is safety. | Registry last updated 2026-04-13 had no posted results. The Part 1 publication concerns a different part. Conference records 132TiP and 216eTiP describe trial designs. No confirmed arm-matched ORR denominators, comparative estimates or intervals extracted. Allocation between parts is unverified. [Registry](https://clinicaltrials.gov/study/NCT04686305) · [Part 1](https://pubmed.ncbi.nlm.nih.gov/41448488/) · [132TiP](https://doi.org/10.1016/S1556-0864(25)00327-2) · [216eTiP](https://doi.org/10.1016/j.esmoop.2026.106523) |

Europe PMC searches combined AK112/ivonescimab with AK104/cadonilimab and HNSCC/head and neck (81 hits), and MEDI5752/volrustomig or AZD2936/rilvegostomig with NeoCOAST-2/NCT05061550 (35) and DESTINY-Lung03/NCT04686305 (11). Crossref searches combined the same trial names with ASCO, ESMO, WCLC or conference-abstract terms. This targeted review does not establish that all unpublished or unindexed results are absent.

## Training and application decision

- Prior curation: 28 program records, 0 accepted labels. Prior registry screen: 600 studies, 20 listing multiple candidate drugs, 0 of those 20 with posted results.
- This follow-up: 3 named trials, 4 candidate contrasts. Four distinct indication/pair feature keys were looked up through the application's resolver. Both rows exist for all four contrasts. Both are numerically complete in 3/4 contrasts (NSCLC); both HNSCC rows lack safety_score. The stricter NSCLC v2 store marks both NSCLC pair rows training_ready=false.
- Verified eligible effects: 0/4. Outcome plus eligible feature joins: 0. Approved comparisons: 0. Independent groups allocated to train/test: 0/0. Clinical accuracy and confidence intervals are undefined.
- Multiple reports of a registry trial share its NCT ID. The two DESTINY backbones share a study; the two NSCLC studies repeat the same pair identities. Reversing a pair or republishing a cohort adds no independent example. Patient-level overlap across studies cannot be certified from the retrieved summaries. No split was constructed.
- The smallest actionable HNSCC evidence package is a source table giving pCR events, randomized denominators, missing-surgery handling and comparative uncertainty for the ivonescimab and cadonilimab arms. Both HNSCC feature rows also require a verified reference for safety_score and review of the cell populations. That package could support adjudication of one regimen comparison. Fitting and independently assessing a generalizable ranker require additional comparable studies and pair groups with adequate precision. One comparison cannot estimate held-out performance.
- No clinical model or clinical ranking was generated. The header-only eligible_training.csv is the result of the dated exclusions. Application route tests confirm the readiness behavior; they do not measure clinical performance.

From repository root, with project dependencies installed:

```sh
PYTHONPATH=.:backend python docs/clinical_endpoint_audit/build_tables.py
PYTHONPATH=.:backend python -m pytest -q tests/ml/labels tests/ml/test_ml.py::test_training_prediction_ranking_eval backend/tests/test_feature_store_integration.py backend/tests/test_analysis.py
```

All 37 selected tests passed, including synthetic training/prediction and the application’s indication-specific analysis/ranking gates.
