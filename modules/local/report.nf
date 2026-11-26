process REPORT {
  publishDir "${params.outdir}", mode: 'copy'
  input:
    path metrics
    path mode
    path umaps
  output:
    path 'report.html'
    path 'summary.md'
    path '*.png'
  script:
  """
  scint_report.py --metrics ${metrics} --mode ${mode} --umaps ${umaps} \\
    --output report.html
  """
}
