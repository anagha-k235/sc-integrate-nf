process INTEGRATE_HARMONY {
  tag 'harmony'
  publishDir "${params.outdir}/integrate", mode: 'copy'
  input:
    path norm
  output:
    tuple val('harmony'), path('harmony.h5ad')
  script:
  """
  integrate_harmony.py --input ${norm} --batch-key ${params.batch_key} \\
    --output harmony.h5ad
  """
}
