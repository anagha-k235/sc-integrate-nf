#!/usr/bin/env python
"""Mean and spread of benchmark scores across runs that differ only in --seed.

  python assets/summarize_seeds.py results_oscc results_oscc_seed1 results_oscc_seed2 \
      --out docs/results/oscc/seeds.csv

Reads <run>/benchmark/metrics.csv (and metrics_heldout.csv when present) from each run.
"""
import argparse
from pathlib import Path

import pandas as pd

COLS = ["Batch correction", "Bio conservation", "Total"]


def _load(run: Path, name: str) -> pd.DataFrame:
    df = pd.read_csv(run / "benchmark" / name, index_col=0)
    return df.drop(index="Metric Type", errors="ignore")[COLS].astype(float)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("runs", nargs="+", help="pipeline --outdir of each seed's run")
    p.add_argument("--out", required=True)
    args = p.parse_args()

    rows = []
    for scoring, fname in [("all cells", "metrics.csv"), ("held-out cells", "metrics_heldout.csv")]:
        runs = [Path(r) for r in args.runs if (Path(r) / "benchmark" / fname).exists()]
        if len(runs) != len(args.runs):
            continue
        stacked = pd.concat({r.name: _load(r, fname) for r in runs}, names=["run", "Embedding"])
        g = stacked.groupby(level="Embedding")
        for method in g.groups:
            row = {"scoring": scoring, "Embedding": method, "n_seeds": len(runs)}
            for c in COLS:
                row[f"{c} mean"] = g[c].mean()[method]
                row[f"{c} min"] = g[c].min()[method]
                row[f"{c} max"] = g[c].max()[method]
            rows.append(row)

    out = pd.DataFrame(rows).sort_values(["scoring", "Total mean"], ascending=[True, False]).round(4)
    out.to_csv(args.out, index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
