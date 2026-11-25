#!/usr/bin/env python
"""Leiden clustering + UMAP on the integrated embedding."""
import argparse
import scanpy as sc


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--method", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    adata = sc.read_h5ad(args.input)
    sc.pp.neighbors(adata, use_rep="X_emb")
    sc.tl.leiden(adata, key_added="leiden", flavor="igraph", n_iterations=2)
    sc.tl.umap(adata)
    actual_method = adata.uns.get("method", args.method)
    adata.obs["method"] = actual_method
    adata.write_h5ad(args.output)
    print(f"[cluster] {args.method}: {adata.obs['leiden'].nunique()} clusters -> {args.output}")


if __name__ == "__main__":
    main()
