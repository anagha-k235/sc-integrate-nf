#!/usr/bin/env nextflow
nextflow.enable.dsl = 2

include { QC }          from './modules/local/qc'
include { NORMALIZE }   from './modules/local/normalize'
include { INTEGRATION } from './subworkflows/local/integration'
include { BENCHMARK }   from './modules/local/benchmark'
include { REPORT }      from './modules/local/report'

workflow {
  if( !params.input ) error "Provide --input <samplesheet.csv> (columns: sample,h5ad)"

  // relative h5ad paths are resolved against the samplesheet's directory, not the launch dir
  def sheet = file(params.input, checkIfExists: true)
  def rows  = sheet.splitCsv(header: true)
  def dupes = rows*.sample.countBy { it }.findAll { it.value > 1 }*.key
  if( dupes ) error "Duplicate sample ids in ${params.input}: ${dupes}"

  samples = Channel
    .fromList(rows)
    .map { row ->
      def p = row.h5ad.toString()
      def f = (p.startsWith('/') || p =~ /^[a-z0-9]+:\/\//) ? file(p, checkIfExists: true)
                                                             : file(sheet.parent.resolve(p).toString(), checkIfExists: true)
      tuple(row.sample, f)
    }

  // sort by file name: plain sort compares full paths, whose work-dir hash prefix is random
  def byName = { a, b -> a.name <=> b.name }

  QC(samples)
  // task completion order is random; a fixed order keeps cell order, results and -resume hashes stable
  NORMALIZE( QC.out.h5ad.map { s, f -> f }.collect(sort: byName) )
  INTEGRATION( NORMALIZE.out.h5ad )

  integrated = INTEGRATION.out.integrated.map { m, f -> f }.collect(sort: byName)
  BENCHMARK( NORMALIZE.out.h5ad, integrated )
  REPORT( BENCHMARK.out.metrics, BENCHMARK.out.mode, INTEGRATION.out.umap.map { m, f -> f }.collect(sort: byName) )
}
