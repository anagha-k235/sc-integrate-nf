# Pan-cancer tumor microenvironment atlas, full 392K cells

Multi-tissue tumor microenvironment atlas (Nat Commun 2024, [doi:10.1038/s41467-024-49916-4](https://doi.org/10.1038/s41467-024-49916-4)), from CELLxGENE Discover: 13 studies, 8 tissues, 11 cell types including malignant cells. All 391,963 cells, prepared with `bash assets/download_data.sh --full`. Batch = study (`harm_study`). **Note:** this atlas's `.raw` counts do not line up with its normalized `X`, so counts were rebuilt from `X` and `nCount_RNA` (see the caveats in [docs/benchmark.md](../../benchmark.md#caveats)).

**387,641 cells** after QC · **13 batches** (`harm_study`) · 2,000 HVGs · benchmark: scib-metrics (full suite)

Scores below are from a **single seed (0)**. On OSCC, three seeds moved scVI's Total by up to 0.048, so gaps smaller than that are not meaningful (see [docs/benchmark.md](../../benchmark.md#seed-spread-oscc)).

## Ranking

Benchmark mode: **scib-metrics (full suite)**. Methods ranked by **Total** (higher is better).

| Embedding | Batch correction | Bio conservation | Total |
|---|---:|---:|---:|
| scanvi | 0.477 | 0.757 | 0.645 |
| scvi | 0.459 | 0.711 | 0.610 |
| harmony | 0.530 | 0.659 | 0.607 |
| Unintegrated | 0.342 | 0.700 | 0.557 |

<details><summary>All metrics</summary>

|  | scanvi | scvi | harmony | Unintegrated |
|---|---:|---:|---:|---:|
| Isolated labels | 0.737 | 0.691 | 0.620 | 0.653 |
| KMeans NMI | 0.793 | 0.737 | 0.654 | 0.683 |
| KMeans ARI | 0.640 | 0.588 | 0.463 | 0.632 |
| Silhouette label | 0.613 | 0.541 | 0.557 | 0.531 |
| cLISI | 1.000 | 1.000 | 1.000 | 1.000 |
| BRAS | 0.778 | 0.766 | 0.873 | 0.663 |
| iLISI | 0.005 | 0.003 | 0.027 | 0.001 |
| KBET | 0.173 | 0.162 | 0.253 | 0.155 |
| Graph connectivity | 0.926 | 0.924 | 0.861 | 0.894 |
| PCR comparison | 0.505 | 0.439 | 0.636 | 0.000 |
| Batch correction | 0.477 | 0.459 | 0.530 | 0.342 |
| Bio conservation | 0.757 | 0.711 | 0.659 | 0.700 |
| Total | 0.645 | 0.610 | 0.607 | 0.557 |

</details>

![Total score per method](../../../figures/tme_full_scores.png)

## UMAP per method (left: batch, right: cell type)

![UMAP per method](../../../figures/tme_full_umap.png)

## Files

- [`metrics.csv`](metrics.csv) — full scib-metrics table (one row per method + metric type)
- [`runtime.tsv`](runtime.tsv) — wall time per pipeline step
- [`metrics_heldout.csv`](metrics_heldout.csv) — scores on cells whose labels scANVI did not see

## Runtime (local executor, CPU only)

| Step | Wall time |
|---|---:|
| QC (AziziBRCA_8) | 5.8s |
| QC (AziziBRCA_7) | 5.8s |
| QC (DuranteUVM_BSSR0022) | 5.5s |
| QC (AziziBRCA_5) | 5.2s |
| QC (AziziBRCA_3) | 4.8s |
| QC (DuranteUVM_UMM059) | 5s |
| QC (AziziBRCA_6) | 20.2s |
| QC (AziziBRCA_1) | 26.8s |
| QC (DuranteUVM_UMM061) | 21.2s |
| QC (DuranteUVM_UMM062) | 27s |
| QC (DuranteUVM_UMM063) | 21s |
| QC (DuranteUVM_UMM064) | 6.6s |
| QC (DuranteUVM_UMM067L) | 6.5s |
| QC (AziziBRCA_2) | 31.2s |
| QC (DuranteUVM_UMM041L) | 33.9s |
| QC (DuranteUVM_UMM065) | 36s |
| QC (DuranteUVM_UMM069) | 31.5s |
| QC (DuranteUVM_UMM066) | 46.9s |
| QC (GestilingerOv_Tumor59) | 44.4s |
| QC (AziziBRCA_4) | 1m 1s |
| QC (GestilingerOv_Tumor77) | 25.3s |
| QC (GestilingerOv_Tumor89) | 22.4s |
| QC (GestilingerOv_Tumor90) | 23s |
| QC (GestilingerOv_Tumor76) | 42.4s |
| QC (JerbyMEL_Mel04.3) | 8.6s |
| QC (JerbyMEL_Mel102) | 6.8s |
| QC (JerbyMEL_Mel103) | 6.9s |
| QC (JerbyMEL_Mel105) | 6.7s |
| QC (HLCALUAD_1) | 24s |
| QC (JerbyMEL_Mel116) | 3.9s |
| QC (JerbyMEL_Mel106) | 4.1s |
| QC (JerbyMEL_Mel112) | 4s |
| QC (JerbyMEL_Mel110) | 4.1s |
| QC (JerbyMEL_Mel121.1) | 4.2s |
| QC (JerbyMEL_Mel126) | 4.3s |
| QC (JerbyMEL_Mel128) | 4.3s |
| QC (JerbyMEL_Mel129pa) | 4.5s |
| QC (JerbyMEL_Mel129pb) | 4.2s |
| QC (JerbyMEL_Mel194) | 4.4s |
| QC (JerbyMEL_Mel478) | 4.3s |
| QC (JerbyMEL_Mel74) | 4.3s |
| QC (JerbyMEL_Mel71) | 4.4s |
| QC (JerbyMEL_Mel53) | 4.5s |
| QC (JerbyMEL_Mel60) | 4.5s |
| QC (JerbyMEL_Mel58) | 4.4s |
| QC (JerbyMEL_Mel72) | 4.4s |
| QC (JerbyMEL_Mel75) | 4.5s |
| QC (JerbyMEL_Mel78) | 4.5s |
| QC (JerbyMEL_Mel79) | 4.8s |
| QC (JerbyMEL_Mel80) | 4.7s |
| QC (JerbyMEL_Mel82) | 4.6s |
| QC (JerbyMEL_Mel81) | 4.6s |
| QC (JerbyMEL_Mel88) | 4.7s |
| QC (JerbyMEL_Mel84) | 4.5s |
| QC (JerbyMEL_Mel98) | 4.6s |
| QC (JerbyMEL_Mel89) | 4.7s |
| QC (JerbyMEL_Mel94) | 4.6s |
| QC (KaraayvazBRCA_PT039) | 4.6s |
| QC (KaraayvazBRCA_PT058) | 4.6s |
| QC (KaraayvazBRCA_PT084) | 4.6s |
| QC (KaraayvazBRCA_PT081) | 4.7s |
| QC (KaraayvazBRCA_PT126) | 4.6s |
| QC (KaraayvazBRCA_PT089) | 4.6s |
| QC (MaHCC_S02_) | 4.7s |
| QC (MaHCC_S07_) | 4.5s |
| QC (MaHCC_S08_) | 4.7s |
| QC (MaHCC_S09_) | 4.7s |
| QC (MaHCC_S11_) | 4.9s |
| QC (MaHCC_S10_) | 4.7s |
| QC (MaHCC_S355) | 4.7s |
| QC (MaHCC_S12_) | 4.6s |
| QC (MaHCC_S16_) | 4.6s |
| QC (MaHCC_S15_) | 4.9s |
| QC (MaHCC_S19_) | 4.7s |
| QC (MaHCC_S21_) | 4.6s |
| QC (MaHCC_S20_) | 4.6s |
| QC (MaHCC_S300) | 5s |
| QC (MaHCC_S305) | 4.7s |
| QC (MaHCC_S351) | 4.7s |
| QC (MaHCC_S358) | 4.8s |
| QC (MaHCC_S364) | 4.7s |
| QC (MaHCC_S365) | 5s |
| QC (Nieto_P1) | 5.1s |
| QC (QianBRCA_BC_11) | 6.8s |
| QC (QianBRCA_BC_10) | 5.6s |
| QC (QianBRCA_BC_13) | 5.9s |
| QC (QianBRCA_BC_12) | 4.8s |
| QC (QianBRCA_BC_9) | 6.5s |
| QC (QianBRCA_BC_14) | 6.3s |
| QC (QianBRCA_BC_4) | 6.4s |
| QC (QianBRCA_BC_1) | 25.3s |
| QC (QianBRCA_BC_6) | 5s |
| QC (QianBRCA_BC_8) | 6s |
| QC (QianBRCA_BC_3) | 23.9s |
| QC (QianBRCA_BC_2) | 24.3s |
| QC (QianBRCA_BC_7) | 5.5s |
| QC (HLCALUAD_3) | 2m 7s |
| QC (QianBRCA_BC_5) | 24.7s |
| QC (QianCRC_CRC_5) | 5.7s |
| QC (QianCRC_CRC_4) | 6.2s |
| QC (QianLUAD_LC_1) | 5.2s |
| QC (HLCALUAD_2) | 2m 20s |
| QC (QianLUAD_LC_2) | 5.2s |
| QC (QianCRC_CRC_6) | 4.7s |
| QC (QianCRC_CRC_7) | 4.8s |
| QC (QianCRC_CRC_1) | 31.1s |
| QC (QianCRC_CRC_3) | 27s |
| QC (QianCRC_CRC_2) | 28.9s |
| QC (QianLUAD_LC_6) | 5.2s |
| QC (QianLUAD_LC_8) | 8s |
| QC (QianLUAD_LC_4) | 53.4s |
| QC (QianOv_OvC_4) | 28.2s |
| QC (QianLUAD_LC_3) | 47.3s |
| QC (SoleSKCM_S2) | 4.9s |
| QC (QianLUAD_LC_7) | 51.8s |
| QC (SoleSKCM_S1) | 6s |
| QC (QianLUAD_LC_5) | 1m 4s |
| QC (SoleSKCM_S4) | 6.1s |
| QC (QianOv_OvC_5) | 26.4s |
| QC (QianOv_OvC_2) | 23.3s |
| QC (QianOv_OvC_1) | 1m 6s |
| QC (SoleSKCM_S3) | 19.7s |
| QC (ZhengPBMC_1) | 7.1s |
| QC (QianOv_OvC_3) | 24s |
| QC (SoleSKCM_S5) | 24.3s |
| QC (ZilionisLUAD_p2) | 27.2s |
| QC (ZilionisLUAD_p6) | 25.4s |
| QC (ZilionisLUAD_p4) | 22.9s |
| QC (ZilionisLUAD_p7) | 27.8s |
| QC (ZilionisLUAD_p5) | 21.6s |
| QC (ZilionisLUAD_p1) | 58.5s |
| QC (ZilionisLUAD_p3) | 39.6s |
| NORMALIZE | 52.5s |
| INTEGRATION:INTEGRATE_HARMONY (harmony) | 3m 35s |
| INTEGRATION:CLUSTER (harmony) | 3m 27s |
| INTEGRATION:INTEGRATE_SCVI (scvi) | 19m 42s |
| INTEGRATION:CLUSTER (scvi) | 3m 27s |
| INTEGRATION:INTEGRATE_SCANVI (scanvi) | 47m 22s |
| INTEGRATION:CLUSTER (scanvi) | 3m |
| BENCHMARK | 3h 16m 16s |
| REPORT | 24.8s |

## Held-out scoring

scANVI trains with the labels of a random 30% of cells. Here every method is scored only on the other 70% (the same cells for all methods), so scANVI gets no credit for labels it saw. From [`metrics_heldout.csv`](metrics_heldout.csv).

| Embedding | Batch correction | Bio conservation | Total |
|---|---:|---:|---:|
| scanvi | 0.477 | 0.743 | 0.636 |
| scvi | 0.460 | 0.719 | 0.616 |
| harmony | 0.531 | 0.636 | 0.594 |
| Unintegrated | 0.342 | 0.654 | 0.529 |

## Batch mixing per cell type

Normalized entropy of batch labels among each cell's 30 nearest neighbours, averaged per cell type (0 = neighbours all from the same batch, 1 = perfectly mixed). From [`mixing_by_cell_type.csv`](mixing_by_cell_type.csv) (`assets/mixing_by_cell_type.py`).

| cell_type | n_cells | Unintegrated | harmony | scanvi | scvi |
|---|---:|---:|---:|---:|---:|
| T cell | 117431 | 0.15 | 0.346 | 0.24 | 0.21 |
| epithelial cell | 55531 | 0.031 | 0.139 | 0.045 | 0.041 |
| mononuclear phagocyte | 51551 | 0.097 | 0.288 | 0.188 | 0.143 |
| fibroblast | 48038 | 0.044 | 0.153 | 0.079 | 0.059 |
| malignant cell | 47471 | 0.017 | 0.115 | 0.033 | 0.026 |
| endothelial cell | 28733 | 0.069 | 0.127 | 0.111 | 0.097 |
| B cell | 21264 | 0.165 | 0.408 | 0.246 | 0.216 |
| neutrophil | 11636 | 0.024 | 0.056 | 0.017 | 0.017 |
| mast cell | 4505 | 0.09 | 0.275 | 0.149 | 0.11 |
| plasmacytoid dendritic cell | 1351 | 0.242 | 0.566 | 0.376 | 0.321 |
| megakaryocyte | 130 | 0.212 | 0.244 | 0.237 | 0.221 |
