#!/usr/bin/env python
"""Batch mixing per cell type, for every embedding of a finished run.

For each cell: normalized entropy of the batch labels among its k nearest neighbours
(0 = all neighbours from the cell's own batch, 1 = batches perfectly mixed), averaged
per cell type. The benchmark's single Total hides that tumor cells are patient-specific:
a method that mixes malignant cells across donors as much as immune cells may be
erasing real biology.

  python assets/mixing_by_cell_type.py results_oscc --batch-key donor_id --out docs/results/oscc/mixing_by_cell_type.csv
"""
import argparse
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors


def batch_entropy(emb: np.ndarray, batches: np.ndarray, k: int) -> np.ndarray:
    idx = NearestNeighbors(n_neighbors=k + 1).fit(emb).kneighbors(emb, return_distance=False)[:, 1:]
    n = batches.max() + 1
    counts = np.zeros((len(batches), n))
    np.add.at(counts, (np.repeat(np.arange(len(batches)), k), batches[idx].ravel()), 1)
    p = counts / k
    with np.errstate(divide="ignore", invalid="ignore"):
        h = -np.nansum(np.where(p > 0, p * np.log(p), 0.0), axis=1)
    return h / np.log(n)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("results", help="pipeline --outdir of a finished run")
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--label-key", default="cell_type")
    p.add_argument("--k", type=int, default=30)
    p.add_argument("--out", required=True)
    args = p.parse_args()

    res = Path(args.results)
    norm = ad.read_h5ad(res / "normalize" / "norm.h5ad", backed="r")
    obs = norm.obs[[args.batch_key, args.label_key]].copy()
    batches = pd.Categorical(obs[args.batch_key]).codes.astype(int)

    embs = {"Unintegrated": np.asarray(norm.obsm["X_unintegrated"])}
    for f in sorted((res / "cluster").glob("*.clustered.h5ad")):
        a = ad.read_h5ad(f, backed="r")
        embs[f.name.removesuffix(".clustered.h5ad")] = np.asarray(a[obs.index].obsm["X_emb"])

    table = pd.DataFrame({
        name: pd.Series(batch_entropy(e, batches, args.k), index=obs.index)
                .groupby(obs[args.label_key], observed=True).mean()
        for name, e in embs.items()
    })
    table.insert(0, "n_cells", obs[args.label_key].value_counts())
    table = table.sort_values("n_cells", ascending=False).round(3)
    table.index.name = args.label_key
    table.to_csv(args.out)
    print(table.to_string())


if __name__ == "__main__":
    main()
