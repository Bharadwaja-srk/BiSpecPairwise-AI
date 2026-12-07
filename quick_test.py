"""Quick test: read raw matrix and measure speed."""
import gzip
import numpy as np
import time

start = time.time()

# Quick test: read just the first gene line and measure speed
with gzip.open('data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz', 'rt') as f:
    header = f.readline()
    line = f.readline()
    parts = line.strip().split('\t')
    gene = parts[0]
    counts = parts[1:]
    print(f'Gene: {gene}')
    print(f'Number of count values: {len(counts)}')
    print(f'First 5 counts: {counts[:5]}')
    
    # Try converting first 10 counts to int
    for i in range(10):
        try:
            c = int(counts[i])
            print(f'  Count {i}: {c}')
        except:
            print(f'  Count {i}: Cannot convert')

elapsed = time.time() - start
print(f'Time for first gene: {elapsed:.2f}s')