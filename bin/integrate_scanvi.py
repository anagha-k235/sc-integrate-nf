#!/usr/bin/env python
"""scANVI (label-aware) integration -> obsm['X_emb']. Falls back to scVI if no labels."""
import argparse
import scanpy as sc
import scvi


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--label-key", default="cell_type")
    p.add_argument("--n-latent", type=int, default=30)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    adata = sc.read_h5ad(args.input)
    scvi.model.SCVI.setup_anndata(adata, layer="counts", batch_key=args.batch_key)
    vae = scvi.model.SCVI(adata, n_latent=args.n_latent)
    vae.train(early_stopping=True)

    labels = args.label_key if args.label_key in adata.obs else None
    if labels is None:
        adata.obsm["X_emb"] = vae.get_latent_representation()
        adata.uns["method"] = "scvi_fallback"
    else:
        lvae = scvi.model.SCANVI.from_scvi_model(
            vae, adata=adata, labels_key=labels, unlabeled_category="Unknown")
        lvae.train(max_epochs=20)
        adata.obsm["X_emb"] = lvae.get_latent_representation()
        adata.uns["method"] = "scanvi"
    adata.write_h5ad(args.output)
    print(f"[scanvi] emb {adata.obsm['X_emb'].shape} -> {args.output}")


if __name__ == "__main__":
    main()
