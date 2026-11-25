process CLUSTER {
  tag "$method"
  publishDir "${params.outdir}/cluster", mode: 'copy'
  input:
    tuple val(method), path(h5ad)
  output:
    tuple val(method), path("${method}.clustered.h5ad"), emit: h5ad
  script:
  """
  cluster.py --input ${h5ad} --method ${method} \\
    --output ${method}.clustered.h5ad
  """
}
