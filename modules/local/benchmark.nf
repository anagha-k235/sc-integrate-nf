process BENCHMARK {
  publishDir "${params.outdir}/benchmark", mode: 'copy'
  input:
    path norm
    path integrated
  output:
    path 'metrics.csv', emit: metrics
    path 'benchmark_mode.txt', emit: mode
  script:
  """
  benchmark.py --baseline ${norm} --integrated ${integrated} \\
    --batch-key ${params.batch_key} --label-key ${params.label_key} \\
    --output metrics.csv
  """
}
