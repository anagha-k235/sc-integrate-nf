#!/usr/bin/env python
"""Leiden clustering + UMAP on the integrated embedding.

Also writes a small per-cell UMAP table (umap coords, batch, label, leiden) so the
report can plot every method without staging the full h5ad files.
"""
import argparse
import pandas as pd
import scanpy as sc


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--method", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--label-key", default="cell_type")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--output", required=True)
    p.add_argument("--umap-output", required=True)
    args = p.parse_args()

    adata = sc.read_h5ad(args.input)
    sc.pp.neighbors(adata, use_rep="X_emb", random_state=args.seed)
    sc.tl.leiden(adata, key_added="leiden", flavor="igraph", n_iterations=2, random_state=args.seed)
    sc.tl.umap(adata, random_state=args.seed)
    actual_method = adata.uns.get("method", args.method)
    adata.obs["method"] = actual_method
    adata.write_h5ad(args.output)

    umap = pd.DataFrame(adata.obsm["X_umap"], index=adata.obs_names, columns=["UMAP1", "UMAP2"])
    umap["method"] = actual_method
    umap["batch"] = adata.obs[args.batch_key].astype(str).values
    umap["label"] = (adata.obs[args.label_key].astype(str).values
                     if args.label_key in adata.obs else "NA")
    umap["leiden"] = adata.obs["leiden"].astype(str).values
    umap.to_csv(args.umap_output)
    print(f"[cluster] {args.method}: {adata.obs['leiden'].nunique()} clusters -> {args.output}")


if __name__ == "__main__":
    main()
