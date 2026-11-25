# sc-integrate-nf

[![ci](https://github.com/REPLACE_ME/sc-integrate-nf/actions/workflows/ci.yml/badge.svg)](https://github.com/REPLACE_ME/sc-integrate-nf/actions/workflows/ci.yml)

A reproducible **single-cell RNA-seq batch-integration + benchmarking** pipeline in Nextflow (DSL2). Runs multiple integration methods in parallel on the same dataset and scores them with the field-standard [`scib-metrics`](https://scib-metrics.readthedocs.io/) suite, so method choice is a measured decision instead of a default.

```
QC ─▶ NORMALIZE ─▶ INTEGRATION { scVI ∥ Harmony ∥ scANVI } ─▶ CLUSTER ─▶ BENCHMARK ─▶ REPORT
```

- **Parallel method fan-out** — each integration method is its own containerized process; add or drop one with `--methods`.
- **Standardized benchmark** — ARI, NMI, kBET, iLISI/cLISI, graph connectivity, silhouette (batch vs. bio), ranked into a single table + HTML report.
- **Portable** — `-profile docker|conda` locally, `-profile awsbatch` on the cloud, same code.
- **CI-gated** — every push runs the whole pipeline end-to-end on synthetic data (GitHub Actions).

## Quickstart

```bash
# 1. inputs: one row per sample/donor, each an .h5ad of raw counts
cat assets/samplesheet.csv          # sample,h5ad

# 2. run locally with containers
nextflow run . -profile docker \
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
| `h5ad`   | AnnData `.h5ad` with **raw counts** in `X` |

Key params (see `nextflow.config`): `--batch_key`, `--label_key`, `--n_hvg`, `--n_latent`, `--max_pct_mt`, `--methods`.

## Running on AWS Batch

Fill in bucket + queue in `conf/awsbatch.config`, then:

```bash
nextflow run . -profile awsbatch,docker --input s3://your-bucket/samplesheet.csv
```

`nextflow.config` emits `results/_pipeline/{timeline,report,dag}.html` so each run records its own runtime, cost drivers, and DAG.

> **Benchmark run (fill in after your first real run):** _N_ cells × _M_ donors, 3 methods, **~$X / Y min** on AWS Batch (spot). Best method by Total score: _____.

## Outputs

```
results/
  qc/            per-sample QC'd h5ads
  normalize/     norm.h5ad (HVGs, counts layer, unintegrated baseline)
  integrate/     {method}.h5ad (obsm['X_emb'])
  cluster/       {method}.clustered.h5ad (Leiden + UMAP)
  benchmark/     metrics.csv
  report.html    ranked table + chart
  _pipeline/     timeline / report / dag
```

## Stack

Nextflow DSL2 · scanpy · scvi-tools (scVI/scANVI) · harmonypy · scib-metrics · Docker. See `docs/benchmark.md` for the method comparison writeup.

## Notes / roadmap

- `-profile test` uses Harmony only so CI stays fast (scVI/scANVI train a model). The scVI path is exercised manually.
- `tests/main.nf.test` provides an executable nf-test check for the synthetic Harmony workflow. Run it from the project root with `NXF_FILE_ROOT="$PWD" nf-test test tests/main.nf.test`. GitHub Actions also runs the end-to-end Harmony workflow on push and pull requests.
- Roadmap: add scArches (reference mapping), a `variant_call` sibling subworkflow (Mutect2/DeepVariant + VEP) for DNA work.
