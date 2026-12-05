# Local Docker Compose

## First-time setup

1. Copy the root `.env.example` to `.env` and replace the placeholder `POSTGRES_PASSWORD` and `SECRET_KEY` values. Keep the credentials in `DATABASE_URL` synchronized with `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB`. Use a URL-safe database password or percent-encode special characters in the URL.
2. If using Ollama on the host, keep `OLLAMA_BASE_URL=http://host.docker.internal:11434`, start Ollama, and configure the model named by `LLM_MODEL`. For OpenAI or OpenRouter, set the provider and its API key in the local `.env`; do not put keys in Compose files.
3. Validate the rendered configuration, then build and start the services:

   ```powershell
   docker compose config -q
   docker compose up --build -d
   ```

The frontend is available at <http://localhost:3000>. Nginx serves the built React app and proxies `/api/*` to `http://backend:8000` on the Compose network. The frontend image builds with `VITE_API_BASE_URL=/api` by default.

## Services and readiness

The default Compose ports bind to localhost for local development.

`docker compose ps` reports service state and health. Check service logs with:

```powershell
docker compose logs -f frontend backend ml rag postgres
```

The ML health endpoint remains available without a model artifact and reports `model_loaded: false`; ranking and prediction requests report the applicable indication or model readiness error. The model directory is mounted read-only. The backend waits for PostgreSQL, ML API liveness, and RAG API health before starting. The frontend can start once the backend process starts so the UI can report temporary backend unavailability.

The backend mounts `./data` read-only at `/app/data/`. To restore the tracked PDAC expression checkpoint, run `git lfs pull --include="data/processed/experiments/pdac_200k.h5ad"` from the repository root. Dataset and ranking readiness are independent. PDAC ranking requires a validated feature store. RAG uses the existing persistent `./data/rag_store/vector_store.json` through `/app/data/vector_store/vector_store.json`; Hugging Face model cache stays in `./data/hf_cache`. PostgreSQL data remains in the named `pgdata` volume.

If you are upgrading a stack that ran before the `pgdata` mount was added, back up PostgreSQL before recreating its container. The new named volume starts empty unless you restore the backup into it.

Quick connectivity checks after startup:

```powershell
Invoke-RestMethod http://localhost:3000/api/health
Invoke-RestMethod http://localhost:3000/api/features/stores
Invoke-RestMethod http://localhost:8001/health
Invoke-RestMethod http://localhost:8002/health
docker compose exec backend python -c "from pathlib import Path; paths=['/app/data/precomputed_features_hcc.json','/app/data/precomputed_features_hnscc.json','/app/data/precomputed_features_nsclc.json']; print({p: Path(p).is_file() for p in paths})"
```

## Shutdown

Stop the containers with:

```powershell
docker compose down
```

This leaves the `pgdata` volume and host-mounted RAG index and embedding cache in place. Do not add `--volumes` when stopping if those data must be preserved.
