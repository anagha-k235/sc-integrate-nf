#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

include { QC }          from './modules/local/qc'
include { NORMALIZE }   from './modules/local/normalize'
include { INTEGRATION } from './subworkflows/local/integration'
include { BENCHMARK }   from './modules/local/benchmark'
include { REPORT }      from './modules/local/report'

workflow {
  if( !params.input ) error "Provide --input <samplesheet.csv> (columns: sample,h5ad)"

  samples = Channel
    .fromPath(params.input, checkIfExists: true)
    .splitCsv(header: true)
    .map { row -> tuple(row.sample, file(row.h5ad, checkIfExists: true)) }

  QC(samples)
  NORMALIZE( QC.out.h5ad.map { s, f -> f }.collect() )
  INTEGRATION( NORMALIZE.out.h5ad )

  integrated = INTEGRATION.out.integrated.map { m, f -> f }.collect()
  BENCHMARK( NORMALIZE.out.h5ad, integrated )
  REPORT( BENCHMARK.out.metrics, integrated )
}
