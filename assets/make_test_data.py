#!/usr/bin/env python
"""Generate two tiny synthetic batches with a shared cell_type label, for CI."""
import os
import numpy as np
import anndata as ad


def make_batch(name: str, n: int, seed: int, shift: float, n_genes: int = 300):
    rng = np.random.default_rng(seed)
    cts = rng.choice(["Tcell", "Bcell", "Mono"], size=n)
    base = {"Tcell": 2.0, "Bcell": 4.0, "Mono": 6.0}
    means = np.array([base[c] for c in cts])[:, None] + shift
    X = rng.poisson(np.clip(means + rng.normal(0, 1, (n, n_genes)), 0.1, None)).astype("float32")
    a = ad.AnnData(X)
    a.var_names = [f"g{i}" for i in range(n_genes)]
    a.obs_names = [f"{name}_{i}" for i in range(n)]
    a.obs["cell_type"] = cts
    return a


if __name__ == "__main__":
    os.makedirs("test_data", exist_ok=True)
    make_batch("b1", 400, 0, 0.0).write_h5ad("test_data/batch1.h5ad")
    make_batch("b2", 400, 1, 1.5).write_h5ad("test_data/batch2.h5ad")  # batch effect
    print("wrote test_data/batch1.h5ad, test_data/batch2.h5ad")
