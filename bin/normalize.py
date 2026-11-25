#!/usr/bin/env python
"""Concatenate QC'd samples, normalize, HVG, and an unintegrated PCA baseline."""
import argparse
import anndata as ad
import scanpy as sc


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", nargs="+", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--n-hvg", type=int, default=2000)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    adatas = [sc.read_h5ad(f) for f in args.inputs]
    adata = ad.concat(adatas, join="inner", label="_src", index_unique="-")
    if "counts" not in adata.layers:
        adata.layers["counts"] = adata.X.copy()

    sc.pp.normalize_total(adata, target_sum=1e4)
    sc.pp.log1p(adata)

    n_hvg = min(args.n_hvg, adata.n_vars)
    sc.pp.highly_variable_genes(
        adata, n_top_genes=n_hvg, flavor="seurat_v3",
        layer="counts", batch_key=args.batch_key,
    )
    adata = adata[:, adata.var["highly_variable"]].copy()

    # unintegrated baseline embedding for the benchmark ("Unintegrated")
    sc.pp.scale(adata, max_value=10, zero_center=True)
    sc.tl.pca(adata, n_comps=min(50, adata.n_vars - 1))
    adata.obsm["X_unintegrated"] = adata.obsm["X_pca"].copy()
    # restore log-norm X (scale() overwrote it); keep counts + lognorm for downstream
    adata.X = adata.layers["counts"].copy()
    sc.pp.normalize_total(adata, target_sum=1e4)
    sc.pp.log1p(adata)

    adata.write_h5ad(args.output)
    print(f"[normalize] {adata.n_obs} cells x {adata.n_vars} HVGs -> {args.output}")


if __name__ == "__main__":
    main()
