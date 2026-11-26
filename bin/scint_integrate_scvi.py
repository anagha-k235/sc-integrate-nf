#!/usr/bin/env python
"""scVI batch integration -> obsm['X_emb']."""
import argparse
import scanpy as sc
import scvi


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--n-latent", type=int, default=30)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    scvi.settings.seed = args.seed
    adata = sc.read_h5ad(args.input)
    scvi.model.SCVI.setup_anndata(adata, layer="counts", batch_key=args.batch_key)
    model = scvi.model.SCVI(adata, n_latent=args.n_latent)
    model.train(early_stopping=True)
    adata.obsm["X_emb"] = model.get_latent_representation()
    adata.uns["method"] = "scvi"
    adata.write_h5ad(args.output)
    print(f"[scvi] latent {adata.obsm['X_emb'].shape} -> {args.output}")


if __name__ == "__main__":
    main()
