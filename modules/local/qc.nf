process QC {
  tag "$sample"
  publishDir "${params.outdir}/qc", mode: 'copy'
  input:
    tuple val(sample), path(h5ad)
  output:
    tuple val(sample), path("${sample}.qc.h5ad"), emit: h5ad
  script:
  """
  qc.py --input ${h5ad} --sample ${sample} \\
    --batch-key ${params.batch_key} \\
    --min-genes ${params.min_genes} --min-cells ${params.min_cells} \\
    --max-pct-mt ${params.max_pct_mt} \\
    --output ${sample}.qc.h5ad
  """
}
