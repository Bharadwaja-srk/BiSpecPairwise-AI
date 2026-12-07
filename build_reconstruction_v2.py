"""Build NSCLC raw-count reconstruction H5AD from GSE131907 source."""
import gzip
import anndata
import numpy as np
import time
import os
from scipy import sparse

start = time.time()
print("=== Building NSCLC Raw-Count Reconstruction H5AD ===\n")

# ============================================================
# Step 1: Read canonical cell IDs and create mappings
# ============================================================
print("Step 1: Reading canonical cell IDs...")
a = anndata.read_h5ad('data/processed/nsclc.h5ad', backed='r')
canonical_obs_names = list(a.obs_names)
canonical_n_cells = len(canonical_obs_names)
print(f"  Canonical cells: {canonical_n_cells}")

# Read raw matrix header
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    header = f.readline().strip().split('\t')
raw_cell_ids = header[1:]  # skip gene column
raw_n_cells = len(raw_cell_ids)
print(f"  Raw matrix cells: {raw_n_cells}")

canonical_set = set(canonical_obs_names)
raw_set = set(raw_cell_ids)
extra_cells = raw_set - canonical_set
print(f"  Extra cells in raw: {len(extra_cells)} -> {list(extra_cells)[:5]}")

# Create mapping: canonical position i -> raw column index
raw_indices_for_canonical = np.zeros(canonical_n_cells, dtype=np.int32)
for i, cid in enumerate(canonical_obs_names):
    if cid in raw_set:
        raw_indices_for_canonical[i] = raw_cell_ids.index(cid)

# Create reverse mapping: raw column -> canonical position
raw_to_canon_pos = np.full(raw_n_cells, -1, dtype=np.int32)
for canon_pos, raw_idx in enumerate(raw_indices_for_canonical):
    raw_to_canon_pos[raw_idx] = canon_pos

# ============================================================
# Step 2: Read raw matrix gene names
# ============================================================
print("\nStep 2: Reading raw matrix gene names...")
raw_genes = []
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    f.readline()  # skip header
    for line in f:
        gene = line.strip().split('\t')[0]
        raw_genes.append(gene)
raw_n_genes = len(raw_genes)
raw_gene_set = set(raw_genes)
print(f"  Raw genes: {raw_n_genes} unique")

# Map canonical var_names to raw gene indices
a_var_names = set(a.var_names)
canon_to_raw_gene_idx = {}
for g in a_var_names:
    if g in raw_gene_set:
        canon_to_raw_gene_idx[g] = raw_genes.index(g)

missing = a_var_names - raw_gene_set
print(f"  Canonical genes in raw: {len(canon_to_raw_gene_idx)}/{len(a_var_names)}")
print(f"  Missing canonical genes: {len(missing)}")

# ============================================================
# Step 3: Build sparse matrix by collecting non-zero entries
# ============================================================
print("\nStep 3: Building sparse matrix (collecting non-zero entries)...")

n_cells = canonical_n_cells  # 208505
n_genes = raw_n_genes  # 29634

# We'll collect (cell_idx, gene_col_idx, count) for all non-zero entries
# Then build CSR at the end.

# Data structures
nonzero_entries = []  # list of (cell_idx, gene_col_idx, count)
# Tracking per gene for nnz counting
gene_nnz = np.zeros(n_genes, dtype=np.int32)

print("  Processing raw matrix genes (gzip decompression + parsing)...")

# Process the gzipped file gene by gene
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    f.readline()  # skip header
    
    gene_idx = 0
    stats_zeros = 0
    stats_nonzeros = 0
    
    while True:
        gene_line = f.readline()
        if not gene_line:
            break
        
        gene_line = gene_line.strip()
        if not gene_line:
            gene_idx += 1
            continue
        
        parts = gene_line.split('\t')
        # gene_symbol = parts[0]
        counts_str = parts[1:]
        
        # Convert counts to int32 numpy array
        # Using list comprehension then numpy for speed
        counts_arr = np.array([int(c) if c.strip() else 0 for c in counts_str], dtype=np.int32)
        
        # Get counts for canonical cells using precomputed mapping
        # raw_indices_for_canonical[i] gives the raw column index for canonical cell i
        # So counts_arr[raw_indices_for_canonical] gives count for each canonical cell
        canonical_counts = counts_arr[raw_indices_for_canonical]  # shape (208505,)
        
        # Find non-zero entries
        nonzero_mask = canonical_counts > 0
        n_nz_this_gene = int(np.sum(nonzero_mask))
        gene_nnz[gene_idx] = n_nz_this_gene
        
        if n_nz_this_gene > 0:
            stats_nonzeros += n_nz_this_gene
            # Get canonical cell indices and count values for non-zero entries
            nonzero_cell_indices = np.where(nonzero_mask)[0]  # canonical cell indices 0..208504
            nonzero_count_values = canonical_counts[nonzero_mask]
            
            # Append each (cell_idx, gene_col_idx, count) entry
            for cell_rel_idx, count_val in zip(nonzero_cell_indices, nonzero_count_values):
                nonzero_entries.append((int(cell_rel_idx), gene_idx, int(count_val)))
        else:
            stats_zeros += 1
        
        gene_idx += 1
        if gene_idx % 10000 == 0:
            print(f"    Processed {gene_idx}/{n_genes} genes ({100*gene_idx/n_genes:.1f}%)")
            print(f"      Total non-zero entries so far: {len(nonzero_entries)}")
            print(f"      Zeros: {stats_zeros}, Non-zeros: {stats_nonzeros}")

print(f"\n  Finished processing all {gene_idx} genes.")
print(f"  Total non-zero entries collected: {len(nonzero_entries)}")
print(f"  Genes with all zeros: {np.sum(gene_nnz == 0)} out of {len(gene_nnz)}")

# ============================================================
# Step 4: Build CSR matrix from collected entries
# ============================================================
print("\nStep 4: Building CSR matrix...")

if len(nonzero_entries) > 0:
    # Convert to numpy arrays
    entry_cells = np.array([e[0] for e in nonzero_entries], dtype=np.int32)
    entry_genes = np.array([e[1] for e in nonzero_entries], dtype=np.int32)
    entry_counts = np.array([e[2] for e in nonzero_entries], dtype=np.int32)
    
    print(f"  Entry cells: {entry_cells.min()} - {entry_cells.max()}")
    print(f"  Entry genes: {entry_genes.min()} - {entry_genes.max()}")
    print(f"  Entry counts: {entry_counts.min()} - {entry_counts.max()}")
    print(f"  Matrix shape: ({n_cells}, {n_genes})")
    
    # Build CSR matrix
    # scipy.sparse.csr_matrix((data, (row, col)), shape=(n_rows, n_cols))
    reconstruction_X = sparse.csr_matrix(
        (entry_counts, (entry_cells, entry_genes)),
        shape=(n_cells, n_genes)
    )
    
    print(f"  Created CSR matrix:")
    print(f"    Shape: {reconstruction_X.shape}")
    print(f"    nnz: {reconstruction_X.nnz}")
    print(f"  Density: {reconstruction_X.nnz / (n_cells * n_genes) * 100:.6f}%")
    print(f"  dtype: {reconstruction_X.dtype}")
else:
    print("  No non-zero entries collected!")
    reconstruction_X = sparse.csr_matrix((n_cells, n_genes), dtype=np.int32)

# ============================================================
# Step 5: Create AnnData reconstruction object
# ============================================================
print("\nStep 5: Creating AnnData object...")

# Copy observation metadata from canonical nsclc.h5ad
obs_data = {}
for col in a.obs.columns:
    obs_data[col] = a.obs[col].values.copy()

# Create AnnData object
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
recon.var['dispersions_norm'] = npzeros(n_genes, dtype=np.float64)
recon.var['mean'] = np.zeros(n_genes, dtype=np.float64)
recon.var['std'] = np.zeros(n_genes, dtype=np.float64)

print(f"  Reconstruction shape: {recon.shape}")
print(f"  obs columns: {list(recon.obs.columns)}")
print(f"  var names sample: {list(recon.var_names[:5])}")
print(f"  X dtype: {recon.X.dtype}")
print(f"  X nnz: {recon.X.nnz}")

# ============================================================
# Step 6: Save the reconstruction H5AD
# ============================================================
print("\nStep 6: Saving reconstruction H5AD...")

output_dir = 'data/processed/experiments/NSCLC_raw_reconstruction'
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, 'NSCLC_raw_counts_208505x29634.h5ad')

print(f"  Saving to: {output_path}")
recon.write(output_path)
print(f"  Saved successfully!")

elapsed = time.time() - start
hours, remainder = divmod(elapsed, 3600)
minutes, seconds = divmod(remainder, 60)
print(f"\n=== Total time: {int(hours)}h {int(minutes)}m {seconds:.1f}s ===")
print("=== Reconstruction complete! ===")

# ============================================================
# Step 7: Verify the reconstruction
# ============================================================
print("\nStep 7: Verifying reconstruction...")

# Reload and check
recon_loaded = anndata.read_h5ad(output_path, backed='r')
print(f"  Loaded shape: {recon_loaded.shape}")
print(f"  X dtype: {recon_loaded.X.dtype}")
print(f"  X nnz: {recon_loaded.X.nnz}")
print(f"  obs_names count: {len(recon_loaded.obs_names)}")
print(f"  var_names count: {len(recon_loaded.var_names)}")
leiden_counts = recon_loaded.obs['leiden'].value_counts().sort_index()
print(f"  Leiden clusters: {dict(leiden_counts)}")
print(f"  Sample_Origin values: {recon_loaded.obs['Sample_Origin'].value_counts().to_dict()}")

# Check a few values
first_val = recon_loaded.X[0, 0]
print(f"  X[0, 0] (first cell, first gene): {first_val} (type: {type(first_val)})")
print(f"  Is integer: {isinstance(first_val, (np.integer, int))}")

# Check that all values are non-negative
all_data = recon_loaded.X.data if hasattr(recon_loaded.X, 'data') else np.asarray(recon_loaded.X).flatten()
min_val = all_data.min()
max_val = all_data.max()
print(f"  Min value in X: {min_val}")
print(f"  Max value in X: {max_val}")
print(f"  All counts non-negative: {min_val >= 0}")

# Check cell counts per cluster
if 'leiden' in recon_loaded.obs.columns:
    for cluster_id in sorted(recon_loaded.obs['leiden'].unique().tolist()):
        count = int((recon_loaded.obs['leiden'] == cluster_id).sum())
        print(f"  Cluster {cluster_id}: {count} cells")

recon_loaded.file.close()

elapsed = time.time() - start
hours, remainder = divmod(elapsed, 3600)
minutes, seconds = divmod(remainder, 60)
print(f"\n=== Total elapsed: {int(hours)}h {int(minutes)}m {seconds:.1f}s ===")