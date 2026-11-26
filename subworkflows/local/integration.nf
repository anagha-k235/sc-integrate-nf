include { INTEGRATE_SCVI }    from '../../modules/local/integrate_scvi'
include { INTEGRATE_HARMONY } from '../../modules/local/integrate_harmony'
include { INTEGRATE_SCANVI }  from '../../modules/local/integrate_scanvi'
include { CLUSTER }           from '../../modules/local/cluster'

workflow INTEGRATION {
  take:
    norm_h5ad     // single path channel

  main:
    def valid = ['scvi', 'harmony', 'scanvi']
    want = params.methods.tokenize(',')*.trim()*.toLowerCase()
    def bad = want - valid
    if( bad || !want ) error "Invalid --methods '${params.methods}': unknown ${bad}. Valid: ${valid.join(',')}"
    ch   = Channel.empty()

    if( 'scvi'    in want ) ch = ch.mix( INTEGRATE_SCVI(norm_h5ad) )
    if( 'harmony' in want ) ch = ch.mix( INTEGRATE_HARMONY(norm_h5ad) )
    if( 'scanvi'  in want ) ch = ch.mix( INTEGRATE_SCANVI(norm_h5ad) )

    CLUSTER( ch )

  emit:
    integrated = CLUSTER.out.h5ad    // tuple(method, h5ad)
    umap       = CLUSTER.out.umap    // tuple(method, csv) - small table for the report
}
