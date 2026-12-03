# BSPAI — ML Service Interface (for backend / RAG agents)

Backend calls the ML container as `http://ml:8001` (never `localhost` from
inside compose). Alternatively import `ml.prediction` directly (same schema).

## POST /predict
Request: `{"target1": "CD274", "target2": "CTLA4", "indication": "HCC", "features": {...}}`
`features` keys follow `feature_engineering/feature_schema.py`
(`target_activity_1/2, single_ratio_max/min, double_positive, safety_score,
pathway_similarity, pathway_shared_count, gene_embedding_similarity,
gene_embedding_distance, pearson_correlation`) in that exact order. All eleven
values must be numeric and finite. `indication` is required and must be one of
`HCC`, `HNSCC`, `NSCLC`, or `PDAC`.

The current API blocks real HNSCC predictions (`503 features_incomplete`,
missing safety feature) and PDAC predictions (`503 feature_store_unavailable`,
no store). HCC and NSCLC may proceed only with all eleven finite features.

Response:
```json
{"target1":"CD274","target2":"CTLA4","prediction_score":0.93,"rank":0,
 "features":{...},"feature_importance":{"gene_embedding_similarity":0.4,...},
 "model":"xgboost_pairwise"}
```

## POST /rank
Request: `{"candidates":[{"target1":..,"target2":..,"indication":"HCC","features":{...}}],"top_k":10}`
Response: `{"results":[{...predict payload + rank 1..N...}]}` sorted desc.

## GET /health
`{"status":"ok","model_loaded":true,"model_status":"ready"}`;
`model_status` is `unavailable` when `MODEL_PATH` is missing.

## Model loading
`MODEL_PATH` env (default `models/xgb_pairwise_v1.pkl`), joblib bundle
`{model, features, kind, reference?}`. Pairwise scoring: `P(x − reference)`.

## Errors
- `422` — malformed, missing, non-finite, unknown, or incorrectly ordered features.
- `503 model_unavailable` — artifact missing/unloadable; `503 model_incompatible` — artifact feature order/count mismatch.
- `503 features_incomplete` / `feature_store_unavailable` — HNSCC / PDAC are blocked until their indication-specific data are ready.
- `503 <message>` — incomplete backend feature data or unsupported indication.
- Pairwise ties skipped; missing genes → NaN similarity; `dx+dy==0` → safety 0.0.

## RAG handoff
`feature_importance` (normalized, desc) + raw features + Table-5 bins via
`ml/explainability/feature_importance.py::discretize`.
