process REPORT {
  publishDir "${params.outdir}", mode: 'copy'
  input:
    path metrics
    path integrated
  output:
    path 'report.html'
  script:
  """
  report.py --metrics ${metrics} --integrated ${integrated} \\
    --output report.html
  """
}
