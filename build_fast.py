"""Build sparse matrix from raw matrix - optimized with dict lookups."""
import gzip
import numpy as np
from scipy import sparse
import time

start = time.time()

print("=== Optimized NSCLC Raw-Count Reconstruction ===\n")

# Step 1: Read canonical cell IDs
import anndata
a = anndata.read_h5ad('data/processed/nsclc.h5ad', backed='r')
canonical_obs_names = list(a.obs_names)
canonical_n_cells = len(canonical_obs_names)
print(f'Canonical cells: {canonical_n_cells}')

# Step 2: Read raw matrix header - BUILD DICTIONARY FOR O(1) LOOKUP
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    header = f.readline().strip().split('\t')
raw_cell_ids = header[1:]  # list of 208506 cell IDs
raw_n_cells = len(raw_cell_ids)
print(f'Raw matrix cells: {raw_n_cells}')

# CREATE DICTIONARY: cell_id -> column index (O(1) lookup)
raw_id_to_idx = {}
for i, cid in enumerate(raw_cell_ids):
    raw_id_to_idx[cid] = i

canonical_set = set(canonical_obs_names)
raw_set = set(raw_cell_ids)
extra_cells = raw_set - canonical_set
print(f'Extra cells in raw: {len(extra_cells)} -> {list(extra_cells)[:5]}')

# CREATE mapping: canonical position i -> raw column index (O(1) per lookup)
raw_indices_for_canonical = np.zeros(canonical_n_cells, dtype=np.int32)
for i, cid in enumerate(canonical_obs_names):
    if cid in raw_id_to_idx:
        raw_indices_for_canonical[i] = raw_id_to_idx[cid]
    else:
        raw_indices_for_canonical[i] = -1  # shouldn't happen

# CREATE reverse mapping: raw column -> canonical position
raw_to_canon_pos = np.full(raw_n_cells, -1, dtype=np.int32)
for canon_pos, raw_idx in enumerate(raw_indices_for_canonical):
    if raw_idx >= 0:
        raw_to_canon_pos[raw_idx] = canon_pos

print(f'raw_to_canon_pos mapping: {np.sum(raw_to_canon_pos >= 0)} valid entries')

# Step 3: Read gene names (first 100 for subset test)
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
        # Convert counts to int32 numpy array
        # Use list comprehension then numpy
        counts_list = [int(c) if c.strip() else 0 for c in parts[1:]]
        counts_arr = np.array(counts_list, dtype=np.int32)
        
        # Get counts for canonical cells using precomputed mapping
        canonical_counts = counts_arr[raw_indices_for_canonical]
        
        # Find non-zero entries
        nonzero_mask = canonical_counts > 0
        n_nz = int(np.sum(nonzero_mask))
        gene_nnz[gene_idx] = n_nz
        
        if n_nz > 0:
            nonzero_cell_indices = np.where(nonzero_mask)[0]
            nonzero_count_values = canonical_counts[nonzero_mask]
            for cell_rel_idx, count_val in zip(nonzero_cell_indices, nonzero_count_values):
                nonzero_entries.append((int(cell_rel_idx), gene_idx, int(count_val)))

print(f'Collected {len(nonzero_entries)} non-zero entries from {gene_idx+1} genes')
print(f'Genes with non-zeros: {np.sum(gene_nnz > 0)}/{len(gene_nnz)}')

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
    print(f'CSR density: {X_subset.nnz / (n_cells * n_genes_subset) * 100:.6f}%')
else:
    print('No non-zero entries!')

elapsed = time.time() - start
print(f'\nElapsed: {elapsed:.1f}s')