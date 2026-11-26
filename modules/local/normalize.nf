process NORMALIZE {
  publishDir "${params.outdir}/normalize", mode: 'copy'
  input:
    path qc_h5ads
  output:
    path 'norm.h5ad', emit: h5ad
  script:
  """
  scint_normalize.py --inputs ${qc_h5ads} \\
    --batch-key ${params.batch_key} --n-hvg ${params.n_hvg} \\
    --min-cells ${params.min_cells} \\
    --output norm.h5ad
  """
}
