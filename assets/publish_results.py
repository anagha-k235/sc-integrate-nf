#!/usr/bin/env python
"""Copy a finished run's small, GitHub-friendly outputs into the repo so they render
when browsing it (pipeline outputs under --outdir stay gitignored).

  python assets/publish_results.py results_oscc oscc --batch-key donor_id \
      --title "Oral squamous cell carcinoma" --source "CELLxGENE ..."

Writes
  figures/<name>_scores.png, figures/<name>_umap.png
  docs/results/<name>/metrics.csv      full scib-metrics table
  docs/results/<name>/runtime.tsv      wall time per pipeline step (from the trace)
  docs/results/<name>/README.md        dataset size, ranking, figures, runtime
Needs <results>/_pipeline/trace.tsv (run with -with-trace <results>/_pipeline/trace.tsv).
"""
import argparse
import shutil
from pathlib import Path

import anndata as ad
import pandas as pd


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("results", help="pipeline --outdir of a finished run")
    p.add_argument("name", help="dataset name used for file/folder names")
    p.add_argument("--title", required=True)
    p.add_argument("--source", default="", help="one-line data source / citation")
    p.add_argument("--batch-key", default="batch")
    args = p.parse_args()

    res = Path(args.results)
    figs = Path("figures")
    out = Path("docs/results") / args.name
    figs.mkdir(exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)

    for f in ["scores", "umap"]:
        shutil.copy(res / f"{f}.png", figs / f"{args.name}_{f}.png")
    shutil.copy(res / "benchmark" / "metrics.csv", out / "metrics.csv")
    heldout = res / "benchmark" / "metrics_heldout.csv"
    if heldout.exists():
        shutil.copy(heldout, out / "metrics_heldout.csv")
    seeds = out / "seeds.csv"  # from assets/summarize_seeds.py, if run

    trace = pd.read_csv(res / "_pipeline" / "trace.tsv", sep="\t")
    trace = trace[trace["status"].isin(["COMPLETED", "CACHED"])][["name", "realtime"]]  # CACHED keeps the original time
    trace.to_csv(out / "runtime.tsv", sep="\t", index=False)

    norm = ad.read_h5ad(res / "normalize" / "norm.h5ad", backed="r")
    n_batches = norm.obs[args.batch_key].nunique()
    mode = (res / "benchmark" / "benchmark_mode.txt").read_text().strip()

    runtime = ["| Step | Wall time |", "|---|---:|"] + [f"| {n} | {r} |" for n, r in trace.itertuples(index=False)]
    md = [
        f"# {args.title}",
        "",
        args.source,
        "",
        f"**{norm.n_obs:,} cells** after QC · **{n_batches} batches** (`{args.batch_key}`) · "
        f"{norm.n_vars:,} HVGs · benchmark: {mode}",
        "",
        (f"Scores below are from **seed 0**; spread across {pd.read_csv(seeds)['n_seeds'].max()} seeds is under "
         "[Seed spread](#seed-spread)." if seeds.exists() else
         "Scores below are from a **single seed (0)**. On OSCC, three seeds moved scVI's Total by up to 0.048, "
         "so gaps smaller than that are not meaningful (see [docs/benchmark.md](../../benchmark.md#seed-spread-oscc))."),
        "",
        "## Ranking",
        "",
        (res / "summary.md").read_text(),
        f"![Total score per method](../../../figures/{args.name}_scores.png)",
        "",
        "## UMAP per method (left: batch, right: cell type)",
        "",
        f"![UMAP per method](../../../figures/{args.name}_umap.png)",
        "",
        "## Files",
        "",
        "- [`metrics.csv`](metrics.csv) — full scib-metrics table (one row per method + metric type)",
        "- [`runtime.tsv`](runtime.tsv) — wall time per pipeline step",
        "- [`metrics_heldout.csv`](metrics_heldout.csv) — scores on cells whose labels scANVI did not see",
        "",
        "## Runtime (local executor, CPU only)",
        "",
        "\n".join(runtime),
        "",
    ]
    if heldout.exists():
        h = pd.read_csv(heldout, index_col=0).drop(index="Metric Type", errors="ignore")
        h = h[["Batch correction", "Bio conservation", "Total"]].astype(float).sort_values("Total", ascending=False)
        md += [
            "## Held-out scoring",
            "",
            "scANVI trains with the labels of a random 30% of cells. Here every method is scored only on the other 70% "
            "(the same cells for all methods), so scANVI gets no credit for labels it saw. "
            "From [`metrics_heldout.csv`](metrics_heldout.csv).",
            "",
            "| Embedding | Batch correction | Bio conservation | Total |",
            "|---|---:|---:|---:|",
            *[f"| {i} | {r['Batch correction']:.3f} | {r['Bio conservation']:.3f} | {r['Total']:.3f} |" for i, r in h.iterrows()],
            "",
        ]
    if seeds.exists():
        sd = pd.read_csv(seeds)
        md += [
            "## Seed spread",
            "",
            f"Mean and [min, max] of each score over {sd['n_seeds'].max()} runs that differ only in `--seed` "
            "(training randomness, plus which cells scANVI sees labels for). From [`seeds.csv`](seeds.csv).",
            "",
            "| Scoring | Embedding | Batch correction | Bio conservation | Total |",
            "|---|---|---:|---:|---:|",
            *[f"| {r['scoring']} | {r['Embedding']} | " + " | ".join(
                f"{r[c + ' mean']:.3f} [{r[c + ' min']:.3f}, {r[c + ' max']:.3f}]"
                for c in ["Batch correction", "Bio conservation", "Total"]) + " |"
              for _, r in sd.iterrows()],
            "",
        ]
    mixing = out / "mixing_by_cell_type.csv"
    if mixing.exists():  # from assets/mixing_by_cell_type.py
        m = pd.read_csv(mixing, index_col=0)
        md += [
            "## Batch mixing per cell type",
            "",
            "Normalized entropy of batch labels among each cell's 30 nearest neighbours, averaged per cell type "
            "(0 = neighbours all from the same batch, 1 = perfectly mixed). "
            "From [`mixing_by_cell_type.csv`](mixing_by_cell_type.csv) (`assets/mixing_by_cell_type.py`).",
            "",
            "| " + " | ".join([m.index.name] + list(m.columns)) + " |",
            "|---" + "|---:" * len(m.columns) + "|",
            *["| " + " | ".join([str(i)] + [f"{v:g}" for v in r]) + " |" for i, r in m.iterrows()],
            "",
        ]
    (out / "README.md").write_text("\n".join(md))
    print(f"published {res} -> {out}/ and figures/{args.name}_*.png")


if __name__ == "__main__":
    main()
