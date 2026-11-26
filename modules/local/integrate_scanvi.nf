process INTEGRATE_SCANVI {
  tag 'scanvi'
  publishDir "${params.outdir}/integrate", mode: 'copy'
  input:
    path norm
  output:
    tuple val('scanvi'), path('scanvi.h5ad')
  script:
  """
  scint_integrate_scanvi.py --input ${norm} --batch-key ${params.batch_key} \\
    --label-key ${params.label_key} --n-latent ${params.n_latent} \\
    --label-frac ${params.scanvi_label_frac} --seed ${params.seed} \\
    --output scanvi.h5ad
  """
}
