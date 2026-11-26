# Pan-cancer tumor microenvironment atlas, 100K-cell subset

Multi-tissue tumor microenvironment atlas (Nat Commun 2024, [doi:10.1038/s41467-024-49916-4](https://doi.org/10.1038/s41467-024-49916-4)), from CELLxGENE Discover: 13 studies, 8 tissues, 11 cell types including malignant cells. Random 100,000-cell subset (seed 0) of the 391,963-cell atlas, prepared with `python assets/prepare_real_data.py tme --subsample 100000`. Batch = study (`harm_study`). **Note:** this atlas's `.raw` counts do not line up with its normalized `X`, so counts were rebuilt from `X` and `nCount_RNA` (see the caveats in [docs/benchmark.md](../../benchmark.md#caveats)).

**98,516 cells** after QC · **13 batches** (`harm_study`) · 2,000 HVGs · benchmark: scib-metrics (full suite)

Scores below are from a **single seed (0)**. On OSCC, three seeds moved scVI's Total by up to 0.048, so gaps smaller than that are not meaningful (see [docs/benchmark.md](../../benchmark.md#seed-spread-oscc)).

## Ranking

Benchmark mode: **scib-metrics (full suite)**. Methods ranked by **Total** (higher is better).

| Embedding | Batch correction | Bio conservation | Total |
|---|---:|---:|---:|
| scanvi | 0.471 | 0.734 | 0.629 |
| scvi | 0.476 | 0.704 | 0.613 |
| harmony | 0.525 | 0.659 | 0.605 |
| Unintegrated | 0.332 | 0.643 | 0.519 |

<details><summary>All metrics</summary>

|  | scanvi | scvi | harmony | Unintegrated |
|---|---:|---:|---:|---:|
| Isolated labels | 0.688 | 0.684 | 0.626 | 0.641 |
| KMeans NMI | 0.782 | 0.743 | 0.653 | 0.613 |
| KMeans ARI | 0.608 | 0.560 | 0.458 | 0.431 |
| Silhouette label | 0.591 | 0.534 | 0.557 | 0.532 |
| cLISI | 1.000 | 1.000 | 1.000 | 1.000 |
| BRAS | 0.765 | 0.768 | 0.859 | 0.648 |
| iLISI | 0.012 | 0.010 | 0.048 | 0.003 |
| KBET | 0.129 | 0.123 | 0.220 | 0.101 |
| Graph connectivity | 0.913 | 0.926 | 0.874 | 0.905 |
| PCR comparison | 0.539 | 0.551 | 0.625 | 0.000 |
| Batch correction | 0.471 | 0.476 | 0.525 | 0.332 |
| Bio conservation | 0.734 | 0.704 | 0.659 | 0.643 |
| Total | 0.629 | 0.613 | 0.605 | 0.519 |

</details>

![Total score per method](../../../figures/tme_100k_scores.png)

## UMAP per method (left: batch, right: cell type)

![UMAP per method](../../../figures/tme_100k_umap.png)

## Files

- [`metrics.csv`](metrics.csv) — full scib-metrics table (one row per method + metric type)
- [`runtime.tsv`](runtime.tsv) — wall time per pipeline step
- [`metrics_heldout.csv`](metrics_heldout.csv) — scores on cells whose labels scANVI did not see

## Runtime (local executor, CPU only)

| Step | Wall time |
|---|---:|
| QC (AziziBRCA_3) | 4.9s |
| QC (DuranteUVM_UMM063) | 5.1s |
| QC (AziziBRCA_5) | 4.8s |
| QC (AziziBRCA_7) | 4.6s |
| QC (AziziBRCA_1) | 4.9s |
| QC (AziziBRCA_8) | 4.6s |
| QC (DuranteUVM_UMM059) | 4.4s |
| QC (DuranteUVM_UMM061) | 4.8s |
| QC (DuranteUVM_UMM062) | 5.1s |
| QC (DuranteUVM_UMM069) | 5.2s |
| QC (DuranteUVM_BSSR0022) | 4.9s |
| QC (AziziBRCA_6) | 5.1s |
| QC (AziziBRCA_2) | 5.4s |
| QC (DuranteUVM_UMM064) | 5.1s |
| QC (DuranteUVM_UMM041L) | 5.5s |
| QC (DuranteUVM_UMM067L) | 4.4s |
| QC (JerbyMEL_Mel103) | 4.3s |
| QC (DuranteUVM_UMM065) | 5.5s |
| QC (AziziBRCA_4) | 23.6s |
| QC (GestilingerOv_Tumor76) | 5.8s |
| QC (GestilingerOv_Tumor77) | 4.9s |
| QC (HLCALUAD_1) | 4.6s |
| QC (GestilingerOv_Tumor89) | 4.8s |
| QC (GestilingerOv_Tumor90) | 4.5s |
| QC (JerbyMEL_Mel04.3) | 4.7s |
| QC (JerbyMEL_Mel102) | 5s |
| QC (DuranteUVM_UMM066) | 20.4s |
| QC (GestilingerOv_Tumor59) | 21.1s |
| QC (JerbyMEL_Mel105) | 4.2s |
| QC (JerbyMEL_Mel106) | 4s |
| QC (JerbyMEL_Mel110) | 4s |
| QC (JerbyMEL_Mel112) | 3.9s |
| QC (JerbyMEL_Mel116) | 3.8s |
| QC (JerbyMEL_Mel121.1) | 3.8s |
| QC (JerbyMEL_Mel129pa) | 3.8s |
| QC (JerbyMEL_Mel128) | 3.8s |
| QC (JerbyMEL_Mel129pb) | 3.6s |
| QC (JerbyMEL_Mel126) | 3.6s |
| QC (JerbyMEL_Mel194) | 3.8s |
| QC (JerbyMEL_Mel53) | 3.8s |
| QC (JerbyMEL_Mel478) | 3.8s |
| QC (JerbyMEL_Mel60) | 3.9s |
| QC (JerbyMEL_Mel58) | 3.8s |
| QC (JerbyMEL_Mel71) | 3.9s |
| QC (JerbyMEL_Mel75) | 3.9s |
| QC (JerbyMEL_Mel72) | 3.9s |
| QC (JerbyMEL_Mel74) | 3.9s |
| QC (HLCALUAD_3) | 30.3s |
| QC (JerbyMEL_Mel78) | 4.1s |
| QC (JerbyMEL_Mel80) | 4.1s |
| QC (HLCALUAD_2) | 32.8s |
| QC (JerbyMEL_Mel81) | 4.1s |
| QC (JerbyMEL_Mel82) | 4s |
| QC (JerbyMEL_Mel79) | 4.3s |
| QC (JerbyMEL_Mel84) | 4s |
| QC (JerbyMEL_Mel88) | 4.1s |
| QC (JerbyMEL_Mel89) | 4.2s |
| QC (KaraayvazBRCA_PT058) | 4s |
| QC (JerbyMEL_Mel94) | 4.2s |
| QC (KaraayvazBRCA_PT039) | 4.1s |
| QC (JerbyMEL_Mel98) | 4.2s |
| QC (KaraayvazBRCA_PT084) | 4.1s |
| QC (KaraayvazBRCA_PT081) | 4.2s |
| QC (KaraayvazBRCA_PT089) | 4.2s |
| QC (KaraayvazBRCA_PT126) | 4s |
| QC (MaHCC_S02_) | 4.1s |
| QC (MaHCC_S08_) | 4.1s |
| QC (MaHCC_S07_) | 4s |
| QC (MaHCC_S09_) | 4s |
| QC (MaHCC_S11_) | 4.2s |
| QC (MaHCC_S10_) | 4s |
| QC (MaHCC_S12_) | 4.1s |
| QC (MaHCC_S15_) | 4.2s |
| QC (MaHCC_S19_) | 4.1s |
| QC (MaHCC_S21_) | 4s |
| QC (MaHCC_S16_) | 4s |
| QC (MaHCC_S20_) | 4s |
| QC (MaHCC_S351) | 4.1s |
| QC (MaHCC_S300) | 4.2s |
| QC (MaHCC_S305) | 4.1s |
| QC (MaHCC_S365) | 4.2s |
| QC (MaHCC_S358) | 4.2s |
| QC (MaHCC_S355) | 4.2s |
| QC (MaHCC_S364) | 4.2s |
| QC (Nieto_P1) | 4.3s |
| QC (QianBRCA_BC_1) | 4.5s |
| QC (QianBRCA_BC_13) | 4.3s |
| QC (QianBRCA_BC_10) | 4.3s |
| QC (QianBRCA_BC_14) | 4.4s |
| QC (QianBRCA_BC_2) | 4.5s |
| QC (QianBRCA_BC_12) | 4.2s |
| QC (QianBRCA_BC_11) | 4.5s |
| QC (QianBRCA_BC_3) | 4.5s |
| QC (QianBRCA_BC_4) | 4.6s |
| QC (QianCRC_CRC_1) | 4.9s |
| QC (QianCRC_CRC_3) | 4.8s |
| QC (QianBRCA_BC_6) | 4.3s |
| QC (QianBRCA_BC_5) | 4.7s |
| QC (QianBRCA_BC_8) | 4.5s |
| QC (QianBRCA_BC_7) | 4.4s |
| QC (QianBRCA_BC_9) | 4.7s |
| QC (QianCRC_CRC_2) | 4.8s |
| QC (QianCRC_CRC_7) | 4.4s |
| QC (QianCRC_CRC_5) | 4.3s |
| QC (QianCRC_CRC_6) | 4.3s |
| QC (QianLUAD_LC_1) | 4.3s |
| QC (QianCRC_CRC_4) | 4.4s |
| QC (QianLUAD_LC_2) | 4.3s |
| QC (QianLUAD_LC_6) | 4.8s |
| QC (QianLUAD_LC_8) | 4.9s |
| QC (QianOv_OvC_2) | 4.9s |
| QC (QianLUAD_LC_3) | 20.3s |
| QC (QianOv_OvC_3) | 6.5s |
| QC (QianLUAD_LC_4) | 21.1s |
| QC (QianLUAD_LC_7) | 21.3s |
| QC (QianOv_OvC_5) | 4.8s |
| QC (QianOv_OvC_4) | 4.9s |
| QC (QianLUAD_LC_5) | 23.5s |
| QC (SoleSKCM_S1) | 4.4s |
| QC (SoleSKCM_S5) | 4.5s |
| QC (SoleSKCM_S2) | 4.3s |
| QC (SoleSKCM_S4) | 4.3s |
| QC (SoleSKCM_S3) | 4.4s |
| QC (ZhengPBMC_1) | 4.3s |
| QC (ZilionisLUAD_p2) | 4.6s |
| QC (QianOv_OvC_1) | 25.3s |
| QC (ZilionisLUAD_p4) | 4.9s |
| QC (ZilionisLUAD_p3) | 5.7s |
| QC (ZilionisLUAD_p6) | 5.1s |
| QC (ZilionisLUAD_p7) | 5.3s |
| QC (ZilionisLUAD_p5) | 4.8s |
| QC (ZilionisLUAD_p1) | 20.9s |
| NORMALIZE | 22.4s |
| INTEGRATION:INTEGRATE_HARMONY (harmony) | 59s |
| INTEGRATION:CLUSTER (harmony) | 1m 3s |
| INTEGRATION:INTEGRATE_SCVI (scvi) | 20m 35s |
| INTEGRATION:CLUSTER (scvi) | 59.1s |
| INTEGRATION:INTEGRATE_SCANVI (scanvi) | 27m 18s |
| INTEGRATION:CLUSTER (scanvi) | 54.5s |
| BENCHMARK | 16m 34s |
| REPORT | 7.9s |

## Held-out scoring

scANVI trains with the labels of a random 30% of cells. Here every method is scored only on the other 70% (the same cells for all methods), so scANVI gets no credit for labels it saw. From [`metrics_heldout.csv`](metrics_heldout.csv).

| Embedding | Batch correction | Bio conservation | Total |
|---|---:|---:|---:|
| scanvi | 0.477 | 0.731 | 0.629 |
| scvi | 0.479 | 0.702 | 0.612 |
| harmony | 0.534 | 0.639 | 0.597 |
| Unintegrated | 0.332 | 0.646 | 0.520 |

## Batch mixing per cell type

Normalized entropy of batch labels among each cell's 30 nearest neighbours, averaged per cell type (0 = neighbours all from the same batch, 1 = perfectly mixed). From [`mixing_by_cell_type.csv`](mixing_by_cell_type.csv) (`assets/mixing_by_cell_type.py`).

| cell_type | n_cells | Unintegrated | harmony | scanvi | scvi |
|---|---:|---:|---:|---:|---:|
| T cell | 30033 | 0.168 | 0.415 | 0.272 | 0.263 |
| epithelial cell | 14039 | 0.041 | 0.171 | 0.06 | 0.062 |
| mononuclear phagocyte | 13125 | 0.144 | 0.361 | 0.254 | 0.218 |
| fibroblast | 12149 | 0.062 | 0.21 | 0.115 | 0.101 |
| malignant cell | 12066 | 0.027 | 0.152 | 0.045 | 0.043 |
| endothelial cell | 7268 | 0.096 | 0.176 | 0.15 | 0.142 |
| B cell | 5383 | 0.195 | 0.481 | 0.3 | 0.286 |
| neutrophil | 2931 | 0.041 | 0.087 | 0.029 | 0.031 |
| mast cell | 1135 | 0.13 | 0.332 | 0.202 | 0.176 |
| plasmacytoid dendritic cell | 356 | 0.356 | 0.607 | 0.457 | 0.44 |
| megakaryocyte | 31 | 0.359 | 0.41 | 0.349 | 0.337 |
