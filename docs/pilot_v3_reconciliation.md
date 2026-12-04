# Pilot v3 Evaluation Record Reconciliation

**Reviewed 2026-12-04. No model was fitted for this reconciliation.**

## Historical record and source

`docs/pilot_v3_lopo.json` was added in commit `bf64b67` (2026-10-16 21:17
+05:30), together with the v3 clinical label file and the HCC, HNSCC, and
NSCLC feature stores used for that snapshot. The pilot implementation that
contains its evaluator was added immediately beforehand in commit `44a5c56`.
The original source is recoverable with Git history; its main entry point
assembled rows and then called `run_lopo` when it found comparisons.

The saved JSON records 18 eligible rows, 14 representative rows, 12 attached
rows, 20 comparisons, 8 scored folds, 40 held-out comparisons, and mean
concordance 0.8229167 (pairwise XGB), 0.8125 (pointwise XGB), and 0.5
(constant dummy). These values remain unchanged in the historical JSON.

## Historical methodology and limitations

The historical evaluator used leave-one-canonical-pair-out folds with
pairwise-XGB, pointwise-XGB, and a constant dummy baseline. The historical
assembly attached a matching row whenever a store pair existed; it did not
reject store rows with `missing_features` or validate all values as finite.
The historical HNSCC store at `bf64b67` had 9/9 rows with non-finite
`safety_score`, so the two HNSCC representative rows could still be counted
among the 12 attached rows.

The evaluator then applied `numpy.nan_to_num(..., nan=0.0)` to training and
scoring data. Its pairwise training call passed all attached rows to
`build_pairwise` without indication groups, even though its held-out scoring
compared only rows within the same feature-space tag. Thus its training
comparisons could mix indication-specific feature spaces. These are confirmed
from the original evaluator source in commit `44a5c56`; they make the recorded
scores unsuitable as current results.

## Reconciliation with current inputs

The current [pilot assembly](../ml/evaluation/pilot.py) uses current v3 labels
and current stores, rejects incomplete/non-finite feature rows, scopes pairwise
comparisons by indication, and stops after reporting fold feasibility. Its
read-only output is:

| Current assembly item | Count / status |
|---|---:|
| Eligible clinical label rows | 18 |
| Representative target pairs | 14 |
| Complete feature attachments | 10 |
| Incomplete feature attachments | 4 |
| Valid unequal-rank comparisons | 20, all NSCLC |
| Current model fitting | Not performed |
| Current evaluation metrics | Not calculated |

The four incomplete attachments are two HNSCC rows missing `safety_score` and
two PDAC rows without an indication-matched store. Current fold planning has
four NSCLC folds (8 complete pair groups); HCC's 2 complete groups cannot
support the configured 4-fold plan. HNSCC and PDAC have no complete attached
rows.

The mismatch from 12 to 10 attachments is explained by the historical
assembler accepting incomplete HNSCC rows. The `20` comparison count is the
same because those two HNSCC representative labels have equal ranks under the
current best-stage representative rule and add no unequal-rank comparison.

## Reproducibility status

The original evaluator source, saved output, and label/store snapshot are
traceable in Git history, so the historical computation is reproducible in
principle with that snapshot and its software environment. It was **not**
re-executed here: doing so would fit models, which was not authorized for this
task. The recorded metrics are therefore historical and not independently
reproduced. Current assembly output exposes them only under an explicitly
historical status and marks `metrics_are_current: false`.
