process INTEGRATE_SCVI {
  tag 'scvi'
  publishDir "${params.outdir}/integrate", mode: 'copy'
  input:
    path norm
  output:
    tuple val('scvi'), path('scvi.h5ad')
  script:
  """
  scint_integrate_scvi.py --input ${norm} --batch-key ${params.batch_key} \\
    --n-latent ${params.n_latent} --seed ${params.seed} --output scvi.h5ad
  """
}
