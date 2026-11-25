# Integration method benchmark

_Template writeup — fill the blanks after your first real run. This page is the artifact to link from a resume / application: it shows you can design and read a benchmark, not just call a function._

## Question

Given multi-donor scRNA-seq with a real batch effect, which integration method best removes batch signal **without** erasing biological (cell-type) structure? Trade-offs are method- and dataset-specific, so measure rather than default.

## Setup

- **Data:** _N_ cells, _M_ donors/batches, _K_ annotated cell types. Source: _____.
- **Preprocessing:** `normalize_total(1e4)` → `log1p` → top `n_hvg` HVGs (seurat_v3, batch-aware) → counts retained for the VAE models.
- **Methods:** scVI (deep generative), Harmony (PCA-space correction), scANVI (label-aware scVI). Baseline = unintegrated PCA.
- **Scoring:** `scib-metrics` Benchmarker.

## Metrics

Batch removal: **kBET**, **iLISI**, **graph connectivity**, **batch silhouette**.
Bio conservation: **ARI**, **NMI**, **cLISI**, **label silhouette**.
`Total` = weighted blend (scib convention: 0.4 batch / 0.6 bio).

## Results

| Method        | Batch corr. | Bio cons. | Total | Runtime | Notes |
|---------------|-------------|-----------|-------|---------|-------|
| Unintegrated  |             |           |       | —       | reference |
| Harmony       |             |           |       |         | fastest; PCA-space |
| scVI          |             |           |       |         | counts model |
| scANVI        |             |           |       |         | uses labels |

_(bar chart auto-rendered in `results/report.html`)_

## Reading the result

- If **bio conservation** matters most (rare populations, downstream DE) and labels exist → scANVI usually wins.
- If you need **speed / many datasets** and only batch mixing → Harmony is the cheap default.
- scVI sits between: strong when counts are the right model and no labels are trusted.

Write the actual verdict here once numbers are in — one honest paragraph on what won on *this* data and why.
