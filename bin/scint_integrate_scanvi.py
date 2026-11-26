#!/usr/bin/env python
"""scANVI (label-aware) integration -> obsm['X_emb']. Falls back to scVI if no labels.

Only a random --label-frac of cells keep their label (rest -> "Unknown"), so the
benchmark's bio-conservation score is not measured purely on labels scANVI trained on.
"""
import argparse
import numpy as np
import scanpy as sc
import scvi


def label_mask(n_obs: int, frac: float, seed: int) -> np.ndarray:
    """Cells whose label scANVI may see. Also used by scint_benchmark.py to score on the rest."""
    return np.random.default_rng(seed).random(n_obs) < frac


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--label-key", default="cell_type")
    p.add_argument("--n-latent", type=int, default=30)
    p.add_argument("--label-frac", type=float, default=0.3)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    scvi.settings.seed = args.seed
    adata = sc.read_h5ad(args.input)
    scvi.model.SCVI.setup_anndata(adata, layer="counts", batch_key=args.batch_key)
    vae = scvi.model.SCVI(adata, n_latent=args.n_latent)
    vae.train(early_stopping=True)

    labels = args.label_key if args.label_key in adata.obs else None
    if labels is None:
        adata.obsm["X_emb"] = vae.get_latent_representation()
        adata.uns["method"] = "scvi_fallback"
    else:
        seen = label_mask(adata.n_obs, args.label_frac, args.seed)
        adata.obs["_scanvi_label"] = np.where(seen, adata.obs[labels].astype(str), "Unknown")
        lvae = scvi.model.SCANVI.from_scvi_model(
            vae, adata=adata, labels_key="_scanvi_label", unlabeled_category="Unknown")
        lvae.train(max_epochs=20)
        adata.obsm["X_emb"] = lvae.get_latent_representation()
        adata.uns["method"] = "scanvi"
        adata.uns["scanvi_label_frac"] = args.label_frac
        del adata.obs["_scanvi_label"]
    adata.write_h5ad(args.output)
    print(f"[scanvi] emb {adata.obsm['X_emb'].shape} -> {args.output}")


if __name__ == "__main__":
    main()
