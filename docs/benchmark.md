# Integration method benchmark

Which integration method removes batch effects **without** erasing cell-type structure? This pipeline was run end to end on three public datasets of increasing difficulty, scoring scVI, Harmony and scANVI against the unintegrated PCA baseline with the full [`scib-metrics`](https://scib-metrics.readthedocs.io/) suite.

## Datasets

| Dataset | Cells after QC | Batches (key) | Cell types | Batch effect | Details |
|---|---:|---|---:|---|---|
| PBMC 4k + 8k (10x) | 11,944 | 2 runs (`batch`) | 9 | mild, technical | [results](results/pbmc/README.md) |
| Oral squamous cell carcinoma | 28,164 | 12 donors (`donor_id`) | 7 | strong donor effect, one study | [results](results/oscc/README.md) |
| Pan-cancer TME atlas, 100K subset | 98,516 | 13 studies (`harm_study`) | 11 | studies differ in assay (10x v1/v2/v3, 5', inDrop, Smart-seq2) and tissue | [results](results/tme_100k/README.md) |
| Pan-cancer TME atlas, full | 387,641 | 13 studies (`harm_study`) | 11 | same atlas, all cells; used for [Scaling](#scaling-100k-to-392k-cells) | [results](results/tme_full/README.md) |

The first three are downloaded and prepared by `bash assets/download_data.sh` (the full atlas needs `--full`) (wrapping `assets/prepare_real_data.py`; sources and citations are in each results page).

## Results

`Total` = 0.4 × batch correction + 0.6 × bio conservation (scib convention). Higher is better; best per dataset in bold.

**All tables in this section are a single run with seed 0.** OSCC was also run with seeds 1 and 2, and scVI's Total moved by up to 0.048 between seeds (see [Seed spread (OSCC)](#seed-spread-oscc)). Treat gaps smaller than about 0.05 as ties.

| Method | PBMC | OSCC | Pan-cancer 100K |
|---|---:|---:|---:|
| Harmony | **0.786** | **0.707** | 0.605 |
| scANVI | 0.717 | 0.623 | **0.629** |
| scVI | 0.704 | 0.622 | 0.613 |
| Unintegrated | 0.695 | 0.614 | 0.519 |

Batch correction / bio conservation behind those totals:

| Method | PBMC | OSCC | Pan-cancer 100K |
|---|---|---|---|
| Harmony | 0.890 / 0.717 | 0.576 / 0.795 | **0.525** / 0.659 |
| scANVI | 0.787 / 0.670 | 0.454 / 0.735 | 0.471 / **0.734** |
| scVI | 0.793 / 0.644 | 0.486 / 0.713 | 0.476 / 0.704 |
| Unintegrated | 0.666 / 0.715 | 0.383 / 0.769 | 0.332 / 0.643 |

Integration time (CPU only, Apple M4 Max, 14 cores, 36 GB; the three methods run concurrently):

| Step | PBMC | OSCC | Pan-cancer 100K |
|---|---:|---:|---:|
| Harmony | 7 s | 28 s | 1 min |
| scVI | 11 min | 19 min | 21 min |
| scANVI | 12 min | 21 min | 28 min |
| Benchmark (scib-metrics) | 52 s | 5 min | 13 min |
| **Whole pipeline, wall clock** | **14 min** | **37 min** | **45 min** |

![Pan-cancer 100K: UMAP per method, colored by study (left) and cell type (right)](../figures/tme_100k_umap.png)

## Seed spread (OSCC)

Three runs that differ only in `--seed` (training randomness, and which 30% of cells scANVI sees labels for). Mean [min, max] of Total:

| Method | All cells | Held-out cells |
|---|---|---|
| Harmony | **0.704** [0.696, 0.708] | **0.689** [0.671, 0.711] |
| scANVI | 0.633 [0.623, 0.651] | 0.637 [0.611, 0.659] |
| scVI | 0.621 [0.597, 0.645] | 0.620 [0.612, 0.630] |
| Unintegrated | 0.614 (no randomness) | 0.567 [0.518, 0.599] |

- **Harmony's lead holds on every seed.** Its worst seed (0.696) beats the best seed of any other method (0.651).
- **scANVI vs scVI is a tie.** Their ranges overlap almost entirely, so the seed-0 order (0.623 vs 0.622) means nothing.
- **scVI vs the unintegrated baseline on OSCC is also a tie** on all cells (0.597–0.645 against 0.614).
- **scVI's bio conservation is the noisiest score** (0.664–0.747). Harmony's batch correction barely moves (0.576–0.577).

Full table: [results/oscc/README.md#seed-spread](results/oscc/README.md#seed-spread) ([`seeds.csv`](results/oscc/seeds.csv), from `assets/summarize_seeds.py`).

## Held-out scoring

scANVI trains with the labels of 30% of cells, and bio conservation is scored against the same labels. To remove that advantage, every method is also scored only on the other 70% of cells (the same cells for all methods; `metrics_heldout.csv`). Total, seed 0:

| Method | PBMC all / held-out | OSCC all / held-out | Pan-cancer all / held-out |
|---|---|---|---|
| Harmony | 0.786 / 0.778 | 0.707 / 0.684 | 0.605 / 0.597 |
| scANVI | 0.717 / 0.736 | 0.623 / 0.640 | 0.629 / 0.629 |
| scVI | 0.704 / 0.718 | 0.622 / 0.620 | 0.613 / 0.612 |
| Unintegrated | 0.695 / 0.688 | 0.614 / 0.518 | 0.519 / 0.520 |

**scANVI does not lose ground on cells whose labels it never saw**, so with 30% masking its score was not inflated by label leakage. All methods shift a little because the scores are computed on a different set of cells. On OSCC the baseline drops most (0.614 → 0.518); compare methods within a column, not across columns.

## Reading the result

**Harmony wins when the batches come from one study.** On PBMC and OSCC it has the best total, the best batch correction and the best bio conservation, in seconds rather than tens of minutes. It is also the only method that does not lose cell-type structure relative to the unintegrated baseline: scVI's bio-conservation score is below Unintegrated on both datasets (0.644 vs 0.715 on PBMC, 0.713 vs 0.769 on OSCC).

**Across studies, Harmony loses its lead.** On the pan-cancer subset, where each study brings its own assay, chemistry and tissue, the totals are scANVI 0.629, scVI 0.613, Harmony 0.605. Those gaps are smaller than the seed noise measured on OSCC, so on Total the three are tied. What separates them is the trade-off: Harmony mixes studies the most (best batch score, 0.525) but keeps the least cell-type structure (bio conservation 0.659 vs 0.704–0.734; KMeans ARI 0.458 vs 0.608 for scANVI). A linear correction in PCA space cannot model differences in counts between inDrop, Smart-seq2 and 10x as well as a count-based model can.

**Over-correction shows up in malignant cells.** Tumor cells are patient-specific, so a method that mixes them across studies as readily as immune cells may be erasing real biology. Mixing per cell type (normalized entropy of study labels among each cell's 30 nearest neighbours; 0 = all neighbours from the same study) on the pan-cancer subset:

| Cell type | Unintegrated | Harmony | scVI | scANVI |
|---|---:|---:|---:|---:|
| T cell | 0.168 | 0.415 | 0.263 | 0.272 |
| B cell | 0.195 | 0.481 | 0.286 | 0.300 |
| malignant cell | 0.027 | 0.152 | 0.043 | 0.045 |

Harmony raises malignant-cell mixing 5.6-fold over the baseline; scVI and scANVI raise it about 1.6-fold, in line with the 1.5-fold rise they give T and B cells. In OSCC (one study) all methods treat tumor epithelium similarly relative to T cells. Full tables: [OSCC](results/oscc/README.md#batch-mixing-per-cell-type), [pan-cancer](results/tme_100k/README.md#batch-mixing-per-cell-type), produced by `assets/mixing_by_cell_type.py`.

**Verdict.** Start with Harmony: on single-study data it was the best method on every seed and costs about a minute. Move to scVI or scANVI when batches are separate studies or assays, especially when malignant cells must keep their patient-specific identity: totals are tied there, but they keep more cell-type structure and over-correct tumor cells far less. Between scVI and scANVI the data here cannot pick a winner. scANVI is the natural choice when trustworthy labels exist, and held-out scoring shows it does not depend on seeing the labels it is scored on.

## Scaling: 100K to 392K cells

The full pan-cancer atlas (391,963 cells, 387,641 after QC) ran end to end on the same laptop, with the task time limit raised (see [Reproduce](#reproduce)). Right after it, the 100K subset was rerun from scratch with the same memory tracking for comparison. That rerun reproduced every 100K metric exactly; its step times differ a little from the Results table above because machine load differed.

| Step | 100K: longest task | 100K: peak RAM | 392K: longest task | 392K: peak RAM |
|---|---:|---:|---:|---:|
| Prepare (`prepare_real_data.py`) | – | – | 52 s | 12.2 GB |
| QC (132 donors, in parallel) | 0.5 min | 4.2 GB | 2.3 min | 8.1 GB |
| NORMALIZE (HVGs, PCA) | 0.3 min | 14.0 GB | 0.9 min | 18.3 GB |
| Harmony | 0.9 min | 1.7 GB | 3.6 min | 4.7 GB |
| scVI | 17.5 min | 1.1 GB | 19.7 min | 2.0 GB |
| scANVI | 23.4 min | 1.5 GB | 47.4 min | 3.8 GB |
| CLUSTER (per method) | 1.0 min | 2.0 GB | 3.4 min | 7.1 GB |
| **BENCHMARK (scib-metrics)** | 15.4 min | 9.1 GB | **196 min** | **22.6 GB** |
| **Whole pipeline, wall clock** | **43 min** | 14.0 GB | **4 h 14 min** | 22.6 GB |

Times are each step's longest task from the Nextflow trace. Peak RAM is the largest resident set of the step's process, sampled every 2 s with `ps` (the local executor on macOS does not record `peak_rss`), so short spikes may be missed. The three integrations run concurrently, so their times include contention.

What this shows:

- **Memory is not the limit at this size.** Peak use was 22.6 GB of 36 GB. NORMALIZE grew only from 14.0 to 18.3 GB, so a memory-flat (backed or chunked) NORMALIZE is not needed below about 400K cells on a 36 GB machine.
- **Benchmarking is the bottleneck.** scib-metrics went from 15 min to 3 h 16 min (13x for 4x the cells) and used the most memory. Its kNN-based metrics (kBET, LISI, BRAS) grow faster than linearly. Scoring a stratified subsample would cut most of this time.
- **scVI barely slows down.** scvi-tools scales the epoch count down as the dataset grows (about 20 epochs at 392K vs 80 at 100K), so training time stays near 20 min. scANVI doubled: after that scVI pretraining it trains a fixed 20 epochs (`max_epochs=20` in `bin/scint_integrate_scanvi.py`), and the cost of those grows with cell count.

Scores on the full atlas (single seed): scANVI 0.645, scVI 0.610, Harmony 0.607, Unintegrated 0.557. The ranking and the trade-off match the 100K subset: Harmony has the best batch score (0.530) and the lowest bio conservation (0.659), and raises malignant-cell mixing 6.8-fold over the baseline against 1.5-fold for scVI and 1.9-fold for scANVI ([table](results/tme_full/README.md#batch-mixing-per-cell-type)).

## Caveats

- **scANVI sees labels.** It trains with 30% of cells labelled (`--scanvi_label_frac 0.3`), using the same annotations the bio-conservation metrics are scored against. Held-out scoring (above) shows this did not inflate its ranking.
- **Study is confounded with tissue** in the pan-cancer atlas: 11 of the 13 studies cover a single tissue. Perfect mixing of studies is therefore neither expected nor desirable, which is why iLISI stays near zero for every method there (at most 0.048).
- **Pan-cancer counts were rebuilt.** The atlas's `.raw` counts do not line up with its normalized `X` (detected-gene overlap 0.10–0.39 for 11 of 13 studies), so `prepare_real_data.py` rebuilds integer counts from `X` and each cell's `nCount_RNA`. QC now rejects files with this problem (`bin/scint_qc.py`, tested by `tests/qc.nf.test`).
- **Seeds measured on one dataset only.** Runs are deterministic: full recomputes reproduced every metric exactly on all three datasets. Seed variance was measured on OSCC only; PBMC and both pan-cancer runs are single-seed. Variance across data subsamples (a different 100K cells, or other donors) is not measured.
- **Local CPU only.** scVI and scANVI would be several times faster on a GPU; cloud cost per run is not yet measured.

## Reproduce

```bash
bash assets/download_data.sh                   # pbmc, oscc, pan-cancer 100K (add --full for 392K)
nextflow run . --input data/oscc/samplesheet.csv --batch_key donor_id --label_key cell_type --outdir results_oscc
python assets/mixing_by_cell_type.py results_oscc --batch-key donor_id --out docs/results/oscc/mixing_by_cell_type.csv
python assets/publish_results.py results_oscc oscc --batch-key donor_id --title "..." --source "..."

# full 392K atlas (after download_data.sh --full): lift the per-task time limits
echo 'process { time = 12.h }' > bigrun.config
nextflow run . -c bigrun.config --input data/tme/samplesheet.csv --batch_key harm_study --label_key cell_type --outdir results_tme_full
```

Batch keys: PBMC `batch`, OSCC `donor_id`, pan-cancer `harm_study`.
