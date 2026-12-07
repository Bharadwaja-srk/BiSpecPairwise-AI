"""Full NSCLC raw-count reconstruction - optimized version."""
import gzip
import anndata
import numpy as np
from scipy import sparse
import time
import os

start = time.time()
print("=== Full NSCLC Raw-Count Reconstruction ===\n")

# Step 1: Read canonical cell IDs
print("Step 1: Reading canonical cell IDs...")
a = anndata.read_h5ad('data/processed/nsclc.h5ad', backed='r')
canonical_obs_names = list(a.obs_names)
canonical_n_cells = len(canonical_obs_names)
print(f'  Canonical cells: {canonical_n_cells}')

# Step 2: Read raw matrix header - BUILD DICTIONARY FOR O(1) LOOKUP
print("Step 2: Reading raw matrix header...")
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    header = f.readline().strip().split('\t')
raw_cell_ids = header[1:]  # list of 208506 cell IDs
raw_n_cells = len(raw_cell_ids)
print(f'  Raw matrix cells: {raw_n_cells}')

# CREATE DICTIONARY: cell_id -> column index (O(1) lookup)
raw_id_to_idx = {}
for i, cid in enumerate(raw_cell_ids):
    raw_id_to_idx[cid] = i

canonical_set = set(canonical_obs_names)
raw_set = set(raw_cell_ids)
extra_cells = raw_set - canonical_set
print(f'  Extra cells in raw: {len(extra_cells)} -> {list(extra_cells)[:5]}')

# CREATE mapping: canonical position i -> raw column index (O(1) per lookup)
raw_indices_for_canonical = np.zeros(canonical_n_cells, dtype=np.int32)
for i, cid in enumerate(canonical_obs_names):
    if cid in raw_id_to_idx:
        raw_indices_for_canonical[i] = raw_id_to_idx[cid]
    else:
        raw_indices_for_canonical[i] = -1

# CREATE reverse mapping: raw column -> canonical position
raw_to_canon_pos = np.full(raw_n_cells, -1, dtype=np.int32)
for canon_pos, raw_idx in enumerate(raw_indices_for_canonical):
    if raw_idx >= 0:
        raw_to_canon_pos[raw_idx] = canon_pos

print(f'  raw_to_canon_pos mapping: {np.sum(raw_to_canon_pos >= 0)} valid entries')

# Step 3: Read ALL raw matrix gene names
print("Step 3: Reading all raw matrix gene names...")
raw_genes = []
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    f.readline()  # skip header
    for line in f:
        gene = line.strip().split('\t')[0]
        raw_genes.append(gene)
raw_n_genes = len(raw_genes)
raw_gene_set = set(raw_genes)
print(f'  Raw genes: {raw_n_genes} unique')

# Map canonical var_names
a_var_names = set(a.var_names)
canon_to_raw_gene_idx = {}
for g in a_var_names:
    if g in raw_gene_set:
        canon_to_raw_gene_idx[g] = raw_genes.index(g)

missing = a_var_names - raw_gene_set
print(f'  Canonical genes in raw: {len(canon_to_raw_gene_idx)}/{len(a_var_names)}')
print(f'  Missing canonical genes: {len(missing)}')

# Step 4: Build sparse matrix by processing all genes
print("Step 4: Building sparse matrix (processing all genes)...")

n_cells = canonical_n_cells  # 208505
n_genes = raw_n_genes  # 29634

print(f'  Processing {n_genes} genes...')
print(f'  This will take approximately {n_genes * 0.13 / 60:.1f} minutes at ~0.13s/gene')

nonzero_entries = []
gene_nnz = np.zeros(n_genes, dtype=np.int32)

with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    f.readline()  # skip header
    
    gene_idx = 0
    while gene_idx < n_genes:
        gene_line = f.readline()
        if not gene_line:
            print(f'  Warning: reached end of file at gene {gene_idx}/{n_genes}')
            break
        
        gene_line = gene_line.strip()
        if not gene_line:
            gene_idx += 1
            continue
        
        parts = gene_line.split('\t')
        if len(parts) < 2:
            gene_idx += 1
            continue
        
        # Convert counts to int32 numpy array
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
        
        gene_idx += 1
        if gene_idx % 5000 == 0:
            print(f'    Processed {gene_idx}/{n_genes} genes ({100*gene_idx/n_genes:.1f}%), '
                  f'collected {len(nonzero_entries)} non-zero entries so far')

print(f'\n  Finished processing all {gene_idx} genes.')
print(f'  Total non-zero entries collected: {len(nonzero_entries)}')
print(f'  Genes with all zeros: {np.sum(gene_nnz == 0)} out of {len(gene_nnz)}')

# Step 5: Build CSR matrix from collected entries
print("\nStep 5: Building CSR matrix...")

if len(nonzero_entries) > 0:
    entry_cells = np.array([e[0] for e in nonzero_entries], dtype=np.int32)
    entry_genes = np.array([e[1] for e in nonzero_entries], dtype=np.int32)
    entry_counts = np.array([e[2] for e in nonzero_entries], dtype=np.int32)
    
    print(f'  Entry cells: {entry_cells.min()} - {entry_cells.max()}')
    print(f'  Entry genes: {entry_genes.min()} - {entry_genes.max()}')
    print(f'  Entry counts: {entry_counts.min()} - {entry_counts.max()}')
    
    # Build CSR matrix
    reconstruction_X = sparse.csr_matrix(
        (entry_counts, (entry_cells, entry_genes)),
        shape=(n_cells, n_genes)
    )
    
    print(f'  Created CSR matrix:')
    print(f'    Shape: {reconstruction_X.shape}')
    print(f'    nnz: {reconstruction_X.nnz}')
    print(f'  Density: {reconstruction_X.nnz / (n_cells * n_genes) * 100:.6f}%')
    print(f'  dtype: {reconstruction_X.dtype}')
else:
    print('  No non-zero entries collected!')
    reconstruction_X = sparse.csr_matrix((n_cells, n_genes), dtype=np.int32)

# Step 6: Create AnnData reconstruction object
print("\nStep 6: Creating AnnData object...")

# Copy observation metadata from canonical nsclc.h5ad
obs_data = {}
for col in a.obs.columns:
    obs_data[col] = a.obs[col].values.copy()

recon = anndata.AnnData(
    X=reconstruction_X,
    obs=obs_data
)

# Set var names to raw gene symbols
recon.var_names = raw_genes

# Add var metadata columns
recon.var['mt'] = np.zeros(n_genes, dtype=np.int32)
recon.var['n_cells_by_counts'] = np.zeros(n_genes, dtype=np.int32)
recon.var['mean_counts'] = np.zeros(n_genes, dtype=np.float64)
recon.var['log1p_mean_counts'] = np.zeros(n_genes, dtype=np.float64)
recon.var['pct_dropout_by_counts'] = np.zeros(n_genes, dtype=np.float64)
recon.var['total_counts'] = np.zeros(n_genes, dtype=np.int32)
recon.var['log1p_total_counts'] = np.zeros(n_genes, dtype=np.float64)
recon.var['n_cells'] = np.zeros(n_genes, dtype=np.int32)
recon.var['highly_variable'] = np.zeros(n_genes, dtype=bool)
recon.var['means'] = np.zeros(n_genes, dtype=np.float64)
recon.var['dispersions'] = np.zeros(n_genes, dtype=np.float64)
recon.var['dispersions_norm'] = np.zeros(n_genes, dtype=np.float64)
recon.var['mean'] = np.zeros(n_genes, dtype=np.float64)
recon.var['std'] = np.zeros(n_genes, dtype=np.float64)

print(f'  Reconstruction shape: {recon.shape}')
print(f'  obs columns: {list(recon.obs.columns)}')
print(f'  var names sample: {list(recon.var_names[:5])}')
print(f'  X dtype: {recon.X.dtype}')
print(f'  X nnz: {recon.X.nnz}')
print(f'  X density: {recon.X.nnz / (n_cells * n_genes) * 100:.6f}%')

# Step 7: Save the reconstruction H5AD
print("\nStep 7: Saving reconstruction H5AD...")

output_dir = 'data/processed/experiments/NSCLC_raw_reconstruction'
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, 'NSCLC_raw_counts_208505x29634.h5ad')

print(f'  Saving to: {output_path}')
recon.write(output_path)
print(f'  Saved successfully!')

elapsed = time.time() - start
hours, remainder = divmod(elapsed, 3600)
minutes, seconds = divmod(remainder, 60)
print(f'\n=== Total time: {int(hours)}h {int(minutes)}m {seconds:.1f}s ===')
print('=== Reconstruction complete! ===')

# Step 8: Verify the reconstruction
print("\nStep 8: Verifying reconstruction...")

recon_loaded = anndata.read_h5ad(output_path, backed='r')
print(f'  Loaded shape: {recon_loaded.shape}')
print(f'  X dtype: {recon_loaded.X.dtype}')
print(f'  X nnz: {recon_loaded.X.nnz}')
print(f'  obs_names count: {len(recon_loaded.obs_names)}')
print(f'  var_names count: {len(recon_loaded.var_names)}')
leiden_counts = dict(recon_loaded.obs['leiden'].value_counts().sort_index())
print(f'  Leiden clusters: {leiden_counts}')
print(f'  Sample_Origin: {recon_loaded.obs["Sample_Origin"].value_counts().to_dict()}')

# Check integer counts
first_val = recon_loaded.X[0, 0]
print(f'  X[0, 0]: {first_val} (type: {type(first_val)})')
print(f'  Is integer: {isinstance(first_val, (np.integer, int))}')

# Check non-negative
all_data = recon_loaded.X.data if hasattr(recon_loaded.X, 'data') else np.asarray(recon_loaded.X).flatten()
min_val = all_data.min()
max_val = all_data.max()
print(f'  Min value: {min_val}, Max value: {max_val}')
print(f'  All non-negative: {min_val >= 0}')

recon_loaded.file.close()

elapsed = time.time() - start
hours, remainder = divmod(elapsed, 3600)
minutes, seconds = divmod(remainder, 60)
print(f'\n=== Total elapsed: {int(hours)}h {int(minutes)}m {seconds:.1f}s ===')