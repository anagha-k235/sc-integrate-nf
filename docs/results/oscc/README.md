# Oral squamous cell carcinoma, 12 donors

Gingivo-buccal OSCC tumor microenvironment, all cells (Cancer Science 2023, [doi:10.1111/cas.15979](https://doi.org/10.1111/cas.15979)), from CELLxGENE Discover. Prepared with `python assets/prepare_real_data.py oscc`.

**28,164 cells** after QC · **12 batches** (`donor_id`) · 2,000 HVGs · benchmark: scib-metrics (full suite)

Scores below are from **seed 0**; spread across 3 seeds is under [Seed spread](#seed-spread).

## Ranking

Benchmark mode: **scib-metrics (full suite)**. Methods ranked by **Total** (higher is better).

| Embedding | Batch correction | Bio conservation | Total |
|---|---:|---:|---:|
| harmony | 0.576 | 0.795 | 0.707 |
| scanvi | 0.454 | 0.735 | 0.623 |
| scvi | 0.486 | 0.713 | 0.622 |
| Unintegrated | 0.383 | 0.769 | 0.614 |

<details><summary>All metrics</summary>

|  | harmony | scanvi | scvi | Unintegrated |
|---|---:|---:|---:|---:|
| Isolated labels | 0.635 | 0.576 | 0.550 | 0.614 |
| KMeans NMI | 0.823 | 0.810 | 0.785 | 0.791 |
| KMeans ARI | 0.883 | 0.713 | 0.685 | 0.830 |
| Silhouette label | 0.631 | 0.577 | 0.543 | 0.608 |
| cLISI | 1.000 | 1.000 | 1.000 | 1.000 |
| BRAS | 0.870 | 0.848 | 0.854 | 0.755 |
| iLISI | 0.230 | 0.129 | 0.129 | 0.083 |
| KBET | 0.368 | 0.132 | 0.135 | 0.120 |
| Graph connectivity | 0.940 | 0.893 | 0.965 | 0.957 |
| PCR comparison | 0.472 | 0.267 | 0.345 | 0.000 |
| Batch correction | 0.576 | 0.454 | 0.486 | 0.383 |
| Bio conservation | 0.795 | 0.735 | 0.713 | 0.769 |
| Total | 0.707 | 0.623 | 0.622 | 0.614 |

</details>

![Total score per method](../../../figures/oscc_scores.png)

## UMAP per method (left: batch, right: cell type)

![UMAP per method](../../../figures/oscc_umap.png)

## Files

- [`metrics.csv`](metrics.csv) — full scib-metrics table (one row per method + metric type)
- [`runtime.tsv`](runtime.tsv) — wall time per pipeline step
- [`metrics_heldout.csv`](metrics_heldout.csv) — scores on cells whose labels scANVI did not see

## Runtime (local executor, CPU only)

| Step | Wall time |
|---|---:|
| QC (P14) | 5.7s |
| QC (P13) | 5.6s |
| QC (P12) | 5.6s |
| QC (P5) | 6.4s |
| QC (P15) | 4.3s |
| QC (P3) | 5.4s |
| QC (P10) | 5.7s |
| QC (P2) | 21s |
| QC (P9) | 19.8s |
| QC (P6) | 19.4s |
| QC (P8) | 30.9s |
| QC (P1) | 19.5s |
| NORMALIZE | 9.5s |
| INTEGRATION:INTEGRATE_HARMONY (harmony) | 27.3s |
| INTEGRATION:CLUSTER (harmony) | 31s |
| INTEGRATION:INTEGRATE_SCVI (scvi) | 17m 19s |
| INTEGRATION:CLUSTER (scvi) | 29.2s |
| INTEGRATION:INTEGRATE_SCANVI (scanvi) | 18m 47s |
| INTEGRATION:CLUSTER (scanvi) | 26.3s |
| BENCHMARK | 2m 52s |
| REPORT | 4s |

## Held-out scoring

scANVI trains with the labels of a random 30% of cells. Here every method is scored only on the other 70% (the same cells for all methods), so scANVI gets no credit for labels it saw. From [`metrics_heldout.csv`](metrics_heldout.csv).

| Embedding | Batch correction | Bio conservation | Total |
|---|---:|---:|---:|
| harmony | 0.590 | 0.747 | 0.684 |
| scanvi | 0.471 | 0.753 | 0.640 |
| scvi | 0.498 | 0.701 | 0.620 |
| Unintegrated | 0.396 | 0.600 | 0.518 |

## Seed spread

Mean and [min, max] of each score over 3 runs that differ only in `--seed` (training randomness, plus which cells scANVI sees labels for). From [`seeds.csv`](seeds.csv).

| Scoring | Embedding | Batch correction | Bio conservation | Total |
|---|---|---:|---:|---:|
| all cells | harmony | 0.576 [0.576, 0.577] | 0.788 [0.776, 0.795] | 0.704 [0.696, 0.708] |
| all cells | scanvi | 0.468 [0.454, 0.477] | 0.743 [0.726, 0.767] | 0.633 [0.623, 0.651] |
| all cells | scvi | 0.491 [0.486, 0.495] | 0.708 [0.664, 0.747] | 0.621 [0.597, 0.645] |
| all cells | Unintegrated | 0.383 [0.383, 0.383] | 0.769 [0.769, 0.769] | 0.614 [0.614, 0.614] |
| held-out cells | harmony | 0.593 [0.590, 0.597] | 0.753 [0.720, 0.792] | 0.689 [0.670, 0.711] |
| held-out cells | scanvi | 0.481 [0.471, 0.489] | 0.741 [0.696, 0.772] | 0.637 [0.611, 0.659] |
| held-out cells | scvi | 0.502 [0.498, 0.506] | 0.699 [0.684, 0.712] | 0.620 [0.612, 0.630] |
| held-out cells | Unintegrated | 0.394 [0.393, 0.396] | 0.683 [0.600, 0.737] | 0.567 [0.518, 0.599] |

## Batch mixing per cell type

Normalized entropy of batch labels among each cell's 30 nearest neighbours, averaged per cell type (0 = neighbours all from the same batch, 1 = perfectly mixed). From [`mixing_by_cell_type.csv`](mixing_by_cell_type.csv) (`assets/mixing_by_cell_type.py`).

| cell_type | n_cells | Unintegrated | harmony | scanvi | scvi |
|---|---:|---:|---:|---:|---:|
| T cell | 11609 | 0.411 | 0.671 | 0.501 | 0.506 |
| oral mucosa squamous cell | 7375 | 0.221 | 0.492 | 0.374 | 0.365 |
| myeloid cell | 4154 | 0.437 | 0.665 | 0.512 | 0.513 |
| B cell | 2107 | 0.466 | 0.643 | 0.523 | 0.533 |
| fibroblast | 1427 | 0.465 | 0.674 | 0.561 | 0.562 |
| endothelial cell | 871 | 0.626 | 0.703 | 0.632 | 0.634 |
| mast cell | 621 | 0.464 | 0.682 | 0.46 | 0.463 |
