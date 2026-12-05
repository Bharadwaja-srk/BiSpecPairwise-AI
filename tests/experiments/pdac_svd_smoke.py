"""Standalone PDAC SVD smoke experiment."""

from pathlib import Path

import anndata as ad
import numpy as np
from sklearn.decomposition import TruncatedSVD

# Input dataset
INPUT = Path("data/processed/experiments/pdac_200k.h5ad")

# Test configuration
N_CELLS = 5000
N_COMPONENTS = 20
RANDOM_STATE = 42

print("Opening PDAC dataset in backed mode...", flush=True)

adata = ad.read_h5ad(INPUT, backed="r")

try:
    print("Dataset shape:", adata.shape, flush=True)

    # Read only the first 5,000 cells.
    print(f"Loading {N_CELLS} cells...", flush=True)
    X = adata[:N_CELLS, :].X

    print("Subset shape:", X.shape, flush=True)
    print("Matrix type:", type(X), flush=True)
    print("Data type:", X.dtype, flush=True)
    print("Non-zero values:", X.nnz, flush=True)

    # Run sparse-compatible dimensionality reduction.
    print("Running TruncatedSVD...", flush=True)

    svd = TruncatedSVD(
        n_components=N_COMPONENTS,
        algorithm="randomized",
        random_state=RANDOM_STATE,
    )

    coordinates = svd.fit_transform(X)

    print("SVD completed!", flush=True)
    print("Coordinates shape:", coordinates.shape)
    print(
        "Explained variance ratio sum:",
        round(float(svd.explained_variance_ratio_.sum()), 6),
    )

    # Save only the test result, not the original dataset.
    output_dir = Path("outputs/pca_tests")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "pdac_5k_svd_coordinates.npy"
    np.save(output_file, coordinates)

    print("Saved:", output_file, flush=True)

finally:
    adata.file.close()

print("Smoke test finished.", flush=True)
