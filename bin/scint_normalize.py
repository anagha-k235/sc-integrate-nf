#!/usr/bin/env python
"""Concatenate QC'd samples, normalize, HVG, and an unintegrated PCA baseline."""
import argparse
from pathlib import Path

import anndata as ad
import scanpy as sc


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", nargs="+", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--n-hvg", type=int, default=2000)
    p.add_argument("--min-cells", type=int, default=3)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    # sorted + keyed by sample id: cell order and obs_names don't depend on input order
    files = sorted(args.inputs)
    keys = [Path(f).name.removesuffix(".qc.h5ad") for f in files]
    adatas = [sc.read_h5ad(f) for f in files]
    adata = ad.concat(adatas, join="inner", keys=keys, label="_src", index_unique="-")
    if "counts" not in adata.layers:
        adata.layers["counts"] = adata.X.copy()

    # gene filter on the combined data (not per sample)
    sc.pp.filter_genes(adata, min_cells=args.min_cells)
    adata.X = adata.layers["counts"].copy()

    sc.pp.normalize_total(adata, target_sum=1e4)
    sc.pp.log1p(adata)

    n_hvg = min(args.n_hvg, adata.n_vars)
    hvg_kw = dict(n_top_genes=n_hvg, flavor="seurat_v3", layer="counts", batch_key=args.batch_key)
    try:
        sc.pp.highly_variable_genes(adata, **hvg_kw)
    except ValueError as e:
        # seurat_v3 fits a LOESS per batch; very small batches (~100s of cells) can make it
        # numerically singular. A wider span stabilizes the fit.
        # the LOESS library reports this as "reciprocal condition number ..." or "... near singularities ..."
        if not any(m in str(e) for m in ("condition number", "singular")):
            raise
        print(f"[normalize] seurat_v3 LOESS singular ({e!s}); retrying with span=0.5")
        sc.pp.highly_variable_genes(adata, span=0.5, **hvg_kw)
    adata = adata[:, adata.var["highly_variable"]].copy()
    adata.layers["lognorm"] = adata.X.copy()

    # unintegrated baseline embedding for the benchmark ("Unintegrated")
    sc.pp.scale(adata, max_value=10, zero_center=True)
    sc.tl.pca(adata, n_comps=min(50, adata.n_vars - 1))
    adata.obsm["X_unintegrated"] = adata.obsm["X_pca"].copy()
    # restore log-norm X (scale() overwrote it), normalized on the full library like the PCA input
    adata.X = adata.layers["lognorm"]
    del adata.layers["lognorm"]

    adata.write_h5ad(args.output)
    print(f"[normalize] {adata.n_obs} cells x {adata.n_vars} HVGs -> {args.output}")


if __name__ == "__main__":
    main()
