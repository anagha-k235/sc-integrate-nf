#!/usr/bin/env python
"""Score every integration (plus the unintegrated baseline).

Primary path: the full scib-metrics Benchmarker (batch + bio-conservation suite).
Fallback path: if the Benchmarker's umap/numba dependency chain fails (known
version-sensitive regression), compute a core, dependency-light subset
(ARI, NMI, bio/batch silhouette) so the pipeline still emits a ranked table.
"""
import argparse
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


def _full(combined, keys, batch_key, label_key):
    from scib_metrics.benchmark import Benchmarker

    bm = Benchmarker(
        combined, batch_key=batch_key, label_key=label_key,
        embedding_obsm_keys=keys, n_jobs=-1,
    )
    bm.benchmark()
    return bm.get_results(min_max_scale=False)


def _fallback(combined, keys, batch_key, label_key):
    import pandas as pd
    from sklearn.cluster import KMeans
    from sklearn.metrics import (
        adjusted_rand_score, normalized_mutual_info_score, silhouette_score,
    )

    labels = combined.obs[label_key].astype(str).values
    batches = combined.obs[batch_key].astype(str).values
    k = max(2, len(np.unique(labels)))
    rows = {}
    for key in keys:
        emb = combined.obsm[key]
        pred = KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(emb)
        ari = adjusted_rand_score(labels, pred)
        nmi = normalized_mutual_info_score(labels, pred)
        # bio: higher = cell types separated; batch: higher = batches mixed
        bio_sil = (silhouette_score(emb, labels) + 1) / 2 if k > 1 else np.nan
        batch_sil = 1 - (silhouette_score(emb, batches) + 1) / 2 if len(set(batches)) > 1 else np.nan
        bio = np.nanmean([ari, nmi, bio_sil])
        batch = np.nanmean([batch_sil])
        rows[key] = {
            "ARI": ari, "NMI": nmi, "bio_silhouette": bio_sil,
            "batch_silhouette": batch_sil,
            "Bio conservation": bio, "Batch correction": batch,
            "Total": 0.6 * bio + 0.4 * batch,
        }
    return pd.DataFrame(rows).T


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--baseline", required=True, help="norm.h5ad (has X_unintegrated)")
    p.add_argument("--integrated", nargs="+", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--label-key", default="cell_type")
    p.add_argument("--output", required=True)
    args = p.parse_args()

    combined, keys = _load(args.baseline, args.integrated)
    label_key = args.label_key if args.label_key in combined.obs else None
    if label_key is None:
        combined.obs["_label"] = "all"
        label_key = "_label"

    try:
        df = _full(combined, keys, args.batch_key, label_key)
        mode = "scib-metrics (full suite)"
    except Exception as e:
        print(f"[benchmark] full suite unavailable ({type(e).__name__}); "
              f"using core-metrics fallback. Pin env/environment.yml for the full suite.")
        df = _fallback(combined, keys, args.batch_key, label_key)
        mode = "core fallback"

    df.to_csv(args.output)

    mode_path = args.output.replace("metrics.csv", "benchmark_mode.txt")
    with open(mode_path, "w") as fh:
        fh.write(mode + "\n")

    print(f"[benchmark] mode={mode}; scored {keys} -> {args.output}")


if __name__ == "__main__":
    main()
