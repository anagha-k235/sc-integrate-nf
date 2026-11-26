process CLUSTER {
  tag "$method"
  publishDir "${params.outdir}/cluster", mode: 'copy'
  input:
    tuple val(method), path(h5ad)
  output:
    tuple val(method), path("${method}.clustered.h5ad"), emit: h5ad
    tuple val(method), path("${method}.umap.csv"),       emit: umap
  script:
  """
  scint_cluster.py --input ${h5ad} --method ${method} \\
    --batch-key ${params.batch_key} --label-key ${params.label_key} --seed ${params.seed} \\
    --output ${method}.clustered.h5ad --umap-output ${method}.umap.csv
  """
}
