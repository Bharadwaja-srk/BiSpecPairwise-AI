import os
fpath = 'data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz'
size = os.path.getsize(fpath)
print(f'File size: {size:,} bytes = {size/(1024**3):.2f} GB')