#!/usr/bin/env python
"""Score every integration (plus the unintegrated baseline).

Primary path: the full scib-metrics Benchmarker (batch + bio-conservation suite).
Fallback path: if the Benchmarker's umap/numba dependency chain fails (known
version-sensitive regression), compute a core, dependency-light subset
(ARI, NMI, bio/batch silhouette) so the pipeline still emits a ranked table.
"""
import argparse
import traceback
import anndata as ad
import numpy as np
import scanpy as sc


def _emb(x):
    # scib-metrics/umap require C-contiguous float32 embeddings
    return np.ascontiguousarray(x, dtype=np.float32)


def _load(baseline, integrated):
    base = sc.read_h5ad(baseline)
    combined = ad.AnnData(X=base.X, obs=base.obs.copy())
    keys = []
    if "X_unintegrated" in base.obsm:
        combined.obsm["Unintegrated"] = _emb(base.obsm["X_unintegrated"])
        keys.append("Unintegrated")
    for f in integrated:
        a = sc.read_h5ad(f)
        name = str(a.obs["method"].iloc[0]) if "method" in a.obs else f.split(".")[0]
        combined.obsm[name] = _emb(a[combined.obs_names].obsm["X_emb"])
        keys.append(name)
    return combined, keys


def _full(combined, keys, batch_key, label_key, n_jobs):
    from scib_metrics.benchmark import Benchmarker

    bm = Benchmarker(
        combined, batch_key=batch_key, label_key=label_key,
        embedding_obsm_keys=keys, n_jobs=n_jobs,
        # PCR comparison against the unintegrated PCA instead of recomputing PCA on X
        pre_integrated_embedding_obsm_key="Unintegrated" if "Unintegrated" in keys else None,
    )
    bm.benchmark()
    return bm.get_results(min_max_scale=False)


def _fallback(combined, keys, batch_key, label_key):
    """Core metrics only. Not comparable to the full suite; the mode is reported."""
    import pandas as pd
    from sklearn.cluster import KMeans
    from sklearn.metrics import (
        adjusted_rand_score, normalized_mutual_info_score, silhouette_score,
    )

    labels = combined.obs[label_key].astype(str).values
    batches = combined.obs[batch_key].astype(str).values
    n_labels = len(np.unique(labels))
    n_batches = len(np.unique(batches))
    k = max(2, n_labels)
    # silhouette is O(n^2): subsample on large data
    sil_n = min(combined.n_obs, 10_000)
    rows = {}
    for key in keys:
        emb = combined.obsm[key]
        pred = KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(emb)
        ari = adjusted_rand_score(labels, pred)
        nmi = normalized_mutual_info_score(labels, pred)
        # bio: higher = cell types separated; batch: higher = batches mixed
        bio_sil = ((silhouette_score(emb, labels, sample_size=sil_n, random_state=0) + 1) / 2
                   if n_labels > 1 else np.nan)
        batch_sil = (1 - (silhouette_score(emb, batches, sample_size=sil_n, random_state=0) + 1) / 2
                     if n_batches > 1 else np.nan)
        bio = np.nanmean([ari, nmi, bio_sil])
        batch = np.nanmean([batch_sil])
        rows[key] = {
            "ARI": ari, "NMI": nmi, "bio_silhouette": bio_sil,
            "batch_silhouette": batch_sil,
            "Bio conservation": bio, "Batch correction": batch,
            "Total": 0.6 * bio + 0.4 * batch,
        }
    return pd.DataFrame(rows).T


def _score(combined, keys, batch_key, label_key, n_jobs):
    try:
        return _full(combined, keys, batch_key, label_key, n_jobs), "scib-metrics (full suite)"
    except Exception as e:  # known: numba/umap version regressions inside scib-metrics
        traceback.print_exc()
        print(f"[benchmark] full suite unavailable ({type(e).__name__}: {e}); "
              f"using core-metrics fallback. Pin env/environment.yml for the full suite.")
        return _fallback(combined, keys, batch_key, label_key), "core fallback"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--baseline", required=True, help="norm.h5ad (has X_unintegrated)")
    p.add_argument("--integrated", nargs="+", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--label-key", default="cell_type")
    p.add_argument("--n-jobs", type=int, default=1)
    p.add_argument("--output", required=True)
    p.add_argument("--mode-output", required=True)
    p.add_argument("--heldout-output", default=None,
                   help="also score all methods on the cells whose labels scANVI did not see")
    p.add_argument("--scanvi-label-frac", type=float, default=0.3)
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()

    combined, keys = _load(args.baseline, args.integrated)
    # config errors must fail loudly, not be hidden by the fallback below
    if args.batch_key not in combined.obs:
        raise KeyError(f"batch key {args.batch_key!r} not in obs: {list(combined.obs.columns)}")
    label_key = args.label_key if args.label_key in combined.obs else None
    if label_key is None:
        combined.obs["_label"] = "all"
        label_key = "_label"

    df, mode = _score(combined, keys, args.batch_key, label_key, args.n_jobs)
    df.to_csv(args.output)

    # scANVI trained on the labels of a random subset of cells; scoring everyone on the
    # remaining cells (the same cells for every method) removes that advantage
    if args.heldout_output and "scanvi" in keys and label_key == args.label_key:
        from scint_integrate_scanvi import label_mask
        seen = label_mask(combined.n_obs, args.scanvi_label_frac, args.seed)
        held = combined[~seen].copy()
        df_h, _ = _score(held, keys, args.batch_key, label_key, args.n_jobs)
        df_h.to_csv(args.heldout_output)
        print(f"[benchmark] held-out scoring on {held.n_obs} cells whose labels scANVI did not see")

    with open(args.mode_output, "w") as fh:
        fh.write(mode + "\n")

    print(f"[benchmark] mode={mode}; scored {keys} -> {args.output}")


if __name__ == "__main__":
    main()
