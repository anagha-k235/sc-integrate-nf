# sc-integrate-nf

[![ci](https://github.com/anagha-k235/sc-integrate-nf/actions/workflows/ci.yml/badge.svg)](https://github.com/anagha-k235/sc-integrate-nf/actions/workflows/ci.yml)

A reproducible **single-cell RNA-seq batch-integration + benchmarking** pipeline in Nextflow (DSL2). Runs multiple integration methods in parallel on the same dataset and scores them with the field-standard [`scib-metrics`](https://scib-metrics.readthedocs.io/) suite, so method choice is a measured decision instead of a default.

```
QC ─▶ NORMALIZE ─▶ INTEGRATION { scVI ∥ Harmony ∥ scANVI } ─▶ CLUSTER ─▶ BENCHMARK ─▶ REPORT
```

- **Parallel method fan-out** — each integration method is its own containerized process; add or drop one with `--methods`.
- **Standardized benchmark** — ARI, NMI, kBET, iLISI/cLISI, graph connectivity, silhouette (batch vs. bio), ranked into a single table + HTML report.
- **Portable** — `-profile docker|conda` locally, `-profile awsbatch` on the cloud, same code.
- **CI-tested** — GitHub Actions runs the synthetic Harmony workflow and QC validation tests on pushes and pull requests.

## Results

Run end to end on three public datasets, plus the full 392K-cell pan-cancer atlas (full writeup: [docs/benchmark.md](docs/benchmark.md)):

| Dataset | Cells | Batches | Best method (Total) | Runner-up | Unintegrated | Wall time |
|---|---:|---|---|---|---:|---:|
| [PBMC 4k + 8k](docs/results/pbmc/README.md) | 11,944 | 2 10x runs | Harmony 0.786 | scANVI 0.717 | 0.695 | 14 min |
| [Oral squamous cell carcinoma](docs/results/oscc/README.md) | 28,164 | 12 donors | Harmony 0.707 | scANVI 0.623 | 0.614 | 37 min |
| [Pan-cancer TME atlas, 100K subset](docs/results/tme_100k/README.md) | 98,516 | 13 studies | scANVI 0.629 | scVI 0.613 | 0.519 | 45 min |
| [Pan-cancer TME atlas, full](docs/results/tme_full/README.md) | 387,641 | 13 studies | scANVI 0.645 | scVI 0.610 | 0.557 | 4 h 14 min |

Local runs, CPU only (Apple M4 Max, 36 GB). `Total` = 0.4 × batch correction + 0.6 × bio conservation from scib-metrics. Scores are from **seed 0**. Across 3 seeds on OSCC, Harmony's lead held on every seed, while scANVI and scVI overlapped, and scVI's range (it moved by up to 0.048) also covered the baseline, so gaps under about 0.05 are ties ([seed spread](docs/benchmark.md#seed-spread-oscc)).

**Takeaway:** Harmony is the best and cheapest choice when batches come from one study (seconds vs. 10-30 min for scVI/scANVI). Across studies with different assays and tissues, the totals tie, but scVI/scANVI keep more cell-type structure and Harmony over-corrects malignant cells: it mixes them across studies 5.6x more than the unintegrated baseline, against 1.6x for scVI. Scoring only on cells whose labels scANVI never saw does not change its standing ([held-out scoring](docs/benchmark.md#held-out-scoring)). The full atlas ran on a 36 GB laptop (peak 22.6 GB); scib-metrics scoring, not integration, took most of the 4 hours ([scaling](docs/benchmark.md#scaling-100k-to-392k-cells)).

![Pan-cancer 100K: UMAP per method, colored by study (left) and cell type (right)](figures/tme_100k_umap.png)

*Pan-cancer TME atlas, 100K cells from 13 studies: each method's UMAP colored by study (left) and cell type (right).*

<table>
<tr>
<td><img src="figures/pbmc_scores.png" alt="PBMC Total score per method"><br><em>PBMC</em></td>
<td><img src="figures/oscc_scores.png" alt="OSCC Total score per method"><br><em>OSCC</em></td>
<td><img src="figures/tme_100k_scores.png" alt="Pan-cancer Total score per method"><br><em>Pan-cancer 100K</em></td>
</tr>
</table>

Each dataset page has the full metric table, UMAPs, runtime per step and batch mixing per cell type; the raw tables are in `docs/results/<dataset>/`.

## Quickstart

```bash
# 1. inputs: one row per sample/donor, each an .h5ad of raw counts
cat assets/samplesheet.csv          # sample,h5ad

# 2. build the container once (or push it and set params.container), then run
docker build -f env/Dockerfile -t sc-integrate:local .
nextflow run . -profile docker --container sc-integrate:local \
  --input assets/samplesheet.csv \
  --batch_key donor --label_key cell_type \
  --methods scvi,harmony,scanvi --outdir results

# 3. open the report
open results/report.html            # ranked metrics + bar chart
```

Try it with no data of your own:

```bash
python assets/make_test_data.py      # writes test_data/batch{1,2}.h5ad
nextflow run . -profile test         # synthetic, Harmony only, ~1-2 min
```

## Inputs

| column   | meaning                                   |
|----------|-------------------------------------------|
| `sample` | unique id; used as the batch label        |
| `h5ad`   | AnnData `.h5ad` with **raw counts** in `X`, `layers['counts']` or `.raw`; relative paths resolve against the samplesheet's folder |

If the h5ad already has a `--batch_key` column it is kept; otherwise the sample id is used as the batch.

Key params (see `nextflow.config`): `--batch_key`, `--label_key`, `--n_hvg`, `--n_latent`, `--max_pct_mt`, `--methods`, `--seed`, `--scanvi_label_frac` (fraction of cells whose labels scANVI may train on; the rest are hidden so the bio-conservation score isn't measured only on training labels).

## Running on AWS Batch

Fill in bucket + queue in `conf/awsbatch.config`, then:

```bash
nextflow run . -profile awsbatch,docker --input s3://your-bucket/samplesheet.csv
```

`nextflow.config` emits `results/_pipeline/{timeline,report,dag}.html` so each run records its own runtime, cost drivers, and DAG.

Local benchmark runs are under [Results](#results). Cost and wall time on AWS Batch are not yet measured.

## Outputs

```
results/
  qc/            per-sample QC'd h5ads
  normalize/     norm.h5ad (HVGs, counts layer, unintegrated baseline)
  integrate/     {method}.h5ad (obsm['X_emb'])
  cluster/       {method}.clustered.h5ad (Leiden + UMAP), {method}.umap.csv
  benchmark/     metrics.csv, benchmark_mode.txt (full scib-metrics suite or core fallback)
  report.html    ranked table + chart + UMAP per method
  _pipeline/     timeline / report / dag
```

## Stack

Nextflow DSL2 · scanpy · scvi-tools (scVI/scANVI) · harmonypy · scib-metrics · Docker. See `docs/benchmark.md` for the method comparison writeup.

## Notes / roadmap

- `-profile test` uses Harmony only so CI stays fast (scVI/scANVI train a model). The scVI path is exercised manually.
- `tests/main.nf.test` runs the synthetic Harmony workflow and checks that an unknown `--methods` value fails. `tests/qc.nf.test` checks that QC rejects an h5ad whose `.raw` counts don't line up with its normalized `X`. Run `python assets/make_test_data.py` once, then `nf-test test tests/`. GitHub Actions runs all of them on push and pull requests.
- Future extension: add scArches for single-cell reference mapping.
