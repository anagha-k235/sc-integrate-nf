#!/usr/bin/env python

"""Harmony batch integration on PCA -> obsm['X_emb'].""" 

import argparse
import numpy as np
import scanpy as sc
import harmonypy


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    adata = sc.read_h5ad(args.input)

    if args.batch_key not in adata.obs:
        raise ValueError(f"Batch key '{args.batch_key}' not found in adata.obs")

    if "X_pca" not in adata.obsm:
        # scale a copy so the written X stays log-normalized
        tmp = sc.pp.scale(adata, max_value=10, copy=True)
        sc.tl.pca(tmp, n_comps=min(50, adata.n_vars - 1))
        adata.obsm["X_pca"] = tmp.obsm["X_pca"]

    x = adata.obsm["X_pca"].astype(np.float64)

    harmony_out = harmonypy.run_harmony(
        x,
        adata.obs,
        args.batch_key,
        random_state=args.seed,
    )

    embedding = np.asarray(harmony_out.Z_corr)

    # Support both Harmony output orientations.
    if embedding.shape == x.shape:
        pass
    elif embedding.shape == (x.shape[1], x.shape[0]):
        embedding = embedding.T
    else:
        raise ValueError(
            f"Unexpected Harmony output shape {embedding.shape}; "
            f"expected {x.shape} or {(x.shape[1], x.shape[0])}"
        )

    adata.obsm["X_emb"] = embedding
    adata.uns["method"] = "harmony"
    adata.write_h5ad(args.output)

    print(f"[harmony] emb {adata.obsm['X_emb'].shape} -> {args.output}")


if __name__ == "__main__":
    main()
