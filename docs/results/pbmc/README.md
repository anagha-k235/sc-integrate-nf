# PBMC, two 10x batches

10x Genomics PBMC 4k + 8k with cell-type labels from the scVI paper (Lopez et al. 2018), via `scvi.data.pbmc_dataset`. Prepared with `python assets/prepare_real_data.py pbmc`.

**11,944 cells** after QC · **2 batches** (`batch`) · 2,000 HVGs · benchmark: scib-metrics (full suite)

Scores below are from a **single seed (0)**. On OSCC, three seeds moved scVI's Total by up to 0.048, so gaps smaller than that are not meaningful (see [docs/benchmark.md](../../benchmark.md#seed-spread-oscc)).

## Ranking

Benchmark mode: **scib-metrics (full suite)**. Methods ranked by **Total** (higher is better).

| Embedding | Batch correction | Bio conservation | Total |
|---|---:|---:|---:|
| harmony | 0.890 | 0.717 | 0.786 |
| scanvi | 0.787 | 0.670 | 0.717 |
| scvi | 0.793 | 0.644 | 0.704 |
| Unintegrated | 0.666 | 0.715 | 0.695 |

<details><summary>All metrics</summary>

|  | harmony | scanvi | scvi | Unintegrated |
|---|---:|---:|---:|---:|
| Isolated labels | 0.568 | 0.561 | 0.533 | 0.566 |
| KMeans NMI | 0.738 | 0.714 | 0.672 | 0.736 |
| KMeans ARI | 0.675 | 0.498 | 0.481 | 0.669 |
| Silhouette label | 0.605 | 0.580 | 0.541 | 0.605 |
| cLISI | 0.999 | 0.999 | 0.994 | 0.999 |
| BRAS | 0.958 | 0.972 | 0.975 | 0.950 |
| iLISI | 0.821 | 0.768 | 0.772 | 0.778 |
| KBET | 0.954 | 0.903 | 0.924 | 0.821 |
| Graph connectivity | 0.774 | 0.847 | 0.792 | 0.781 |
| PCR comparison | 0.944 | 0.443 | 0.501 | 0.000 |
| Batch correction | 0.890 | 0.787 | 0.793 | 0.666 |
| Bio conservation | 0.717 | 0.670 | 0.644 | 0.715 |
| Total | 0.786 | 0.717 | 0.704 | 0.695 |

</details>

![Total score per method](../../../figures/pbmc_scores.png)

## UMAP per method (left: batch, right: cell type)

![UMAP per method](../../../figures/pbmc_umap.png)

## Files

- [`metrics.csv`](metrics.csv) — full scib-metrics table (one row per method + metric type)
- [`runtime.tsv`](runtime.tsv) — wall time per pipeline step
- [`metrics_heldout.csv`](metrics_heldout.csv) — scores on cells whose labels scANVI did not see

## Runtime (local executor, CPU only)

| Step | Wall time |
|---|---:|
| QC (pbmc4k) | 30.6s |
| QC (pbmc8k) | 38.1s |
| NORMALIZE | 11.6s |
| INTEGRATION:INTEGRATE_HARMONY (harmony) | 7.9s |
| INTEGRATION:CLUSTER (harmony) | 25.8s |
| INTEGRATION:INTEGRATE_SCVI (scvi) | 16m 9s |
| INTEGRATION:INTEGRATE_SCANVI (scanvi) | 16m 56s |
| INTEGRATION:CLUSTER (scvi) | 51.8s |
| INTEGRATION:CLUSTER (scanvi) | 21.1s |
| BENCHMARK | 1m 25s |
| REPORT | 2.7s |

## Held-out scoring

scANVI trains with the labels of a random 30% of cells. Here every method is scored only on the other 70% (the same cells for all methods), so scANVI gets no credit for labels it saw. From [`metrics_heldout.csv`](metrics_heldout.csv).

| Embedding | Batch correction | Bio conservation | Total |
|---|---:|---:|---:|
| harmony | 0.884 | 0.706 | 0.778 |
| scanvi | 0.802 | 0.693 | 0.736 |
| scvi | 0.821 | 0.650 | 0.718 |
| Unintegrated | 0.648 | 0.715 | 0.688 |

## Batch mixing per cell type

Normalized entropy of batch labels among each cell's 30 nearest neighbours, averaged per cell type (0 = neighbours all from the same batch, 1 = perfectly mixed). From [`mixing_by_cell_type.csv`](mixing_by_cell_type.csv) (`assets/mixing_by_cell_type.py`).

| cell_type | n_cells | Unintegrated | harmony | scanvi | scvi |
|---|---:|---:|---:|---:|---:|
| CD4 T cells | 4993 | 0.894 | 0.917 | 0.887 | 0.884 |
| CD14+ Monocytes | 2227 | 0.875 | 0.892 | 0.901 | 0.906 |
| B cells | 1619 | 0.934 | 0.951 | 0.93 | 0.927 |
| CD8 T cells | 1445 | 0.913 | 0.936 | 0.904 | 0.897 |
| NK cells | 455 | 0.931 | 0.949 | 0.927 | 0.92 |
| Other | 427 | 0.779 | 0.852 | 0.837 | 0.881 |
| FCGR3A+ Monocytes | 351 | 0.928 | 0.942 | 0.923 | 0.922 |
| Dendritic Cells | 339 | 0.92 | 0.933 | 0.941 | 0.942 |
| Megakaryocytes | 88 | 0.847 | 0.834 | 0.881 | 0.883 |
