#!/usr/bin/env python
"""Generate two tiny synthetic batches with a shared cell_type label, for CI.

Each cell type up-regulates its own block of marker genes (biology that survives
library-size normalization); each batch applies a per-gene multiplicative distortion
and a different sequencing depth (a batch effect integration has to remove).
"""
import os
import numpy as np
import anndata as ad

N_GENES = 300
CELL_TYPES = ["Tcell", "Bcell", "Mono"]
MARKERS_PER_TYPE = 30

_rng = np.random.default_rng(42)
BASE = _rng.gamma(shape=2.0, scale=0.5, size=N_GENES)          # shared baseline profile
PROGRAM = {ct: np.ones(N_GENES) for ct in CELL_TYPES}
for i, ct in enumerate(CELL_TYPES):                              # cell-type marker blocks
    PROGRAM[ct][i * MARKERS_PER_TYPE:(i + 1) * MARKERS_PER_TYPE] = 2.0


def make_batch(name: str, n: int, seed: int, depth: float, batch_sd: float) -> ad.AnnData:
    rng = np.random.default_rng(seed)
    batch_factor = rng.lognormal(0.0, batch_sd, N_GENES)          # per-gene batch distortion
    cts = rng.choice(CELL_TYPES, size=n)
    mu = np.stack([BASE * PROGRAM[c] for c in cts]) * batch_factor * depth
    X = rng.poisson(mu * rng.lognormal(0, 0.3, (n, 1))).astype("float32")
    a = ad.AnnData(X)
    a.var_names = [f"g{i}" for i in range(N_GENES)]
    a.obs_names = [f"{name}_{i}" for i in range(n)]
    a.obs["cell_type"] = cts
    return a


if __name__ == "__main__":
    os.makedirs("test_data", exist_ok=True)
    make_batch("b1", 400, 0, depth=3.0, batch_sd=0.0).write_h5ad("test_data/batch1.h5ad")
    make_batch("b2", 400, 1, depth=2.0, batch_sd=0.3).write_h5ad("test_data/batch2.h5ad")
    print("wrote test_data/batch1.h5ad, test_data/batch2.h5ad")

    # CELLxGENE-style inputs for the QC counts check: log-normalized X, raw counts in .raw.
    # raw_mismatched.h5ad has .raw's gene axis shuffled relative to X (still integer counts).
    import scanpy as sc
    from scipy import sparse
    for fname, shuffle in [("raw_ok.h5ad", False), ("raw_mismatched.h5ad", True)]:
        counts = make_batch("r", 400, 2, depth=3.0, batch_sd=0.0)
        a = counts.copy()
        sc.pp.normalize_total(a, target_sum=1e4)
        sc.pp.log1p(a)
        raw = counts.copy()
        if shuffle:
            raw.X = raw.X[:, np.random.default_rng(3).permutation(N_GENES)]
        raw.X = sparse.csr_matrix(raw.X)
        a.raw = raw
        a.write_h5ad(f"test_data/{fname}")
    print("wrote test_data/raw_ok.h5ad, test_data/raw_mismatched.h5ad")
