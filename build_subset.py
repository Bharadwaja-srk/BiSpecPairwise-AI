"""Build sparse matrix from subset of raw matrix genes to verify pipeline."""
import gzip
import numpy as np
from scipy import sparse
import time

start = time.time()

# Step 1: Read canonical cell IDs
import anndata
a = anndata.read_h5ad('data/processed/nsclc.h5ad', backed='r')
canonical_obs_names = list(a.obs_names)
canonical_n_cells = len(canonical_obs_names)
print(f'Canonical cells: {canonical_n_cells}')

# Step 2: Read raw matrix header and create mappings
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    header = f.readline().strip().split('\t')
raw_cell_ids = header[1:]
raw_n_cells = len(raw_cell_ids)
print(f'Raw matrix cells: {raw_n_cells}')

canonical_set = set(canonical_obs_names)
raw_set = set(raw_cell_ids)

raw_indices_for_canonical = np.zeros(canonical_n_cells, dtype=np.int32)
for i, cid in enumerate(canonical_obs_names):
    if cid in raw_set:
        raw_indices_for_canonical[i] = raw_cell_ids.index(cid)

raw_to_canon_pos = np.full(raw_n_cells, -1, dtype=np.int32)
for canon_pos, raw_idx in enumerate(raw_indices_for_canonical):
    raw_to_canon_pos[raw_idx] = canon_pos

# Step 3: Read gene names (just first 100 genes for subset)
raw_genes = []
gene_count = 0
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    f.readline()  # skip header
    for line in f:
        if gene_count >= 100:
            break
        gene = line.strip().split('\t')[0]
        raw_genes.append(gene)
        gene_count += 1
print(f'Subset genes: {len(raw_genes)}')

# Step 4: Process subset genes and build sparse matrix
n_cells = canonical_n_cells  # 208505
n_genes_subset = len(raw_genes)  # 100

print(f'Building {n_cells} x {n_genes_subset} sparse matrix...')

nonzero_entries = []
gene_nnz = np.zeros(n_genes_subset, dtype=np.int32)

with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    f.readline()  # skip header
    for gene_idx, gene_line in enumerate(f):
        if gene_idx >= n_genes_subset:
            break
        gene_line = gene_line.strip()
        if not gene_line:
            continue
        parts = gene_line.split('\t')
        counts_arr = np.array([int(c) if c.strip() else 0 for c in parts[1:]], dtype=np.int32)
        canonical_counts = counts_arr[raw_indices_for_canonical]
        nonzero_mask = canonical_counts > 0
        n_nz = int(np.sum(nonzero_mask))
        gene_nnz[gene_idx] = n_nz
        if n_nz > 0:
            nonzero_cell_indices = np.where(nonzero_mask)[0]
            nonzero_count_values = canonical_counts[nonzero_mask]
            for cell_rel_idx, count_val in zip(nonzero_cell_indices, nonzero_count_values):
                nonzero_entries.append((int(cell_rel_idx), gene_idx, int(count_val)))

print(f'Collected {len(nonzero_entries)} non-zero entries from {gene_idx+1} genes')
print(f'Gene NNZ per gene: {np.bincount(gene_nnz[gene_nnz > 0] if np.any(gene_nnz > 0) else [0])}')

# Build CSR matrix
if len(nonzero_entries) > 0:
    entry_cells = np.array([e[0] for e in nonzero_entries], dtype=np.int32)
    entry_genes = np.array([e[1] for e in nonzero_entries], dtype=np.int32)
    entry_counts = np.array([e[2] for e in nonzero_entries], dtype=np.int32)
    
    print(f'Entry cells: {entry_cells.min()} - {entry_cells.max()}')
    print(f'Entry genes: {entry_genes.min()} - {entry_genes.max()}')
    print(f'Entry counts: {entry_counts.min()} - {entry_counts.max()}')
    
    X_subset = sparse.csr_matrix(
        (entry_counts, (entry_cells, entry_genes)),
        shape=(n_cells, n_genes_subset)
    )
    print(f'CSR matrix shape: {X_subset.shape}')
    print(f'CSR nnz: {X_subset.nnz}')
    print(f'CSR density: {X_subset.nnz / (n_cells * n_genes_subset) * 100:.4f}%')
else:
    print('No non-zero entries!')

elapsed = time.time() - start
print(f'\nElapsed: {elapsed:.1f}s')