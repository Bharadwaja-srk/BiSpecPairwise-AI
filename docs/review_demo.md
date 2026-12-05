# Project review walkthrough

## Before the review

- Use the local prototype settings in the [README](../README.md). Confirm that
  `docker compose ps` shows the expected services and that
  `http://localhost:3000` opens on the presentation laptop.
- Confirm that the RAG health response at `http://localhost:8002/health` lists
  the intended provider. The fallback walkthrough uses `mock`.
- From the repository root, run `python scripts/check_review_demo.py`. It checks
  the frontend and its API proxy, checks readiness, and saves one labeled test
  report. Open its printed ID in history.
- For the manual rehearsal, generate a second labeled test report. Open
  its detail in history and capture screenshots of readiness, the fixture label, and
  saved report detail as an offline fallback.

## Three-minute walkthrough

| Time | Show | Say |
|---|---|---|
| 0:00–0:30 | Dashboard and indication readiness | “BiSpecPairwise-AI is a research prototype for organizing evidence about cancer target pairs. Its readiness checks explain when a dataset or prediction is unavailable.” |
| 0:30–1:10 | Switch between two indications | “Each indication has its own data and readiness checks. We can surface incomplete data or unresolved provenance before a prediction is requested.” |
| 1:10–2:00 | GPT + RAG Assistant, then report history | “This is a labeled test fixture. It demonstrates how the application generates, saves, and retrieves a report. Here’s the same report ID in history.” |
| 2:00–3:00 | Validation and limits | “When a report contains retrieved passages, a reviewer can trace citations to those passages. The checks validate the quoted text and report the available support. Our clean checkout needs the separate expression artifacts, a populated evidence index, and a reachable provider for the corresponding live workflows.” |

A mock report may contain zero sources. In the RAG Assistant, open **Explore
a synthetic evidence report** to show three passages from two source IDs and the
missing direct pair coverage. Open a claim's linked passage to inspect it.
Then open **Try the citation validator**, check the original quote, change
`twelve` to `thirteen`, and check again. The real quote validator runs against a
fixed synthetic passage and needs no language model or corpus.

Live model ranking requires a validated model bundle and an indication that
passes the backend readiness checks.

## Questions to rehearse

- **What did you build?** Name your specific contribution, explain one decision
  you made, and point to a test or demonstrated result.
- **Why is the demo labeled mock?** “It lets us verify report persistence and
  the application workflow with a repeatable input. A live evidence demo has
  additional prerequisites.”
- **What would you improve next?** “Package the versioned analysis artifacts,
  reproduce the full workflow on a fresh machine, and review retrieval quality
  against human judgments.”

## External artifacts

Keep these files in the local data directory mounted by Compose. The mock
walkthrough runs without them. Use the matching versions from the team’s
processing and curation runs.

| Checks | Required local files |
|---|---|
| NSCLC expression | `data/processed/nsclc_feat.h5ad`, `data/processed/nsclc_v2/specimen_patient_crosswalk.csv`, `data/processed/nsclc_v2/processing_manifest.json`, and the versioned matrix named in the manifest |
| HCC expression | `data/processed/hcc_v2/artifact_manifest.json`, `preprocessing_config.json`, `patient_safety_values.csv`, and `sample_patient_crosswalk.csv` in the same directory |
| RAG evidence | The curated corpus and `data/rag_store/vector_store.json`, built with the configured embedding model |

Run `python -m pytest -q -m external_artifact` from the root with
`backend` on `PYTHONPATH` to check the supplied artifacts. A fresh checkout
can run the default checks separately.
