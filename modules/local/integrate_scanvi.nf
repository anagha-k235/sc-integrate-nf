process INTEGRATE_SCANVI {
  tag 'scanvi'
  publishDir "${params.outdir}/integrate", mode: 'copy'
  input:
    path norm
  output:
    tuple val('scanvi'), path('scanvi.h5ad')
  script:
  """
  integrate_scanvi.py --input ${norm} --batch-key ${params.batch_key} \\
    --label-key ${params.label_key} --n-latent ${params.n_latent} \\
    --output scanvi.h5ad
  """
}
