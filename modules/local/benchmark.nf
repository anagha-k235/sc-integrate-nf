process BENCHMARK {
  publishDir "${params.outdir}/benchmark", mode: 'copy'
  input:
    path norm
    path integrated
  output:
    path 'metrics.csv', emit: metrics
    path 'benchmark_mode.txt', emit: mode
    path 'metrics_heldout.csv', emit: heldout, optional: true
  script:
  """
  scint_benchmark.py --baseline ${norm} --integrated ${integrated} \\
    --batch-key ${params.batch_key} --label-key ${params.label_key} \\
    --n-jobs ${task.cpus} \\
    --output metrics.csv --mode-output benchmark_mode.txt \\
    --heldout-output metrics_heldout.csv \\
    --scanvi-label-frac ${params.scanvi_label_frac} --seed ${params.seed}
  """
}
