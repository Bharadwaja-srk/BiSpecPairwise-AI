# Five-query retrieval review

This review used the public development corpus built from nine fetched sources and 18 passages, with 128-dimensional hashing embeddings. Source judgments were checked against the fetched documents. Passage ranks below count duplicate sources as separate retrieval results.

| Query | Source judgment | Observed top-five passages |
| --- | --- | --- |
| CD274/CTLA4 HCC trial | PMID:39920148 directly documents a Phase II HCC study. NCT05984277 covers metastatic NSCLC and was removed from the expected set. | The HCC source was absent. |
| EGFR/MET NSCLC approval | The archived FDA overview lists amivantamab. The NCI zenocutuzumab article concerns a different drug and was removed from the expected set. | The FDA passage at rank 2 did not contain the approval entry. Rank 4 contained the amivantamab listing and indication. The excerpt does not establish the target pair. |
| Volrustomig HNSCC trial status | NCT06129864 is the HNSCC trial. Status refers to the retrieved registry snapshot. | The registry passage appeared at rank 2. The rank 1 passage concerned a separate lung trial. |
| NSCLC trial stopped for futility | The AstraZeneca and Merck sponsor announcements support separate trial-specific stoppages. | Rank 1 returned a Merck passage without the stopping decision. Rank 3 returned the AstraZeneca passage covering the recommendation to stop. |
| KN046 pancreatic cancer Phase III | NCT05149326 directly identifies the drug, disease, and phase. | The trial appeared at rank 1. The snapshot has status UNKNOWN. |

Source-level Recall@5 was **0.80** and source-level MRR was **0.60**. MRR uses the first relevant result among distinct sources. These metrics give credit for retrieving any passage from a relevant source, so they can mask a missing evidence passage. This run covers the public development corpus only. Independent review, evaluation against the curated index, and answer validation remain pending.

Reproduce after fetching and ingesting the same corpus with hashing embeddings enabled:

```sh
EMBEDDING_PROVIDER=hashing EMBEDDING_DIM=128 ALLOW_DEV_EMBEDDINGS=true \
  python scripts/evaluate_rag.py --store-path /path/to/index.json --top-k 5
```
