#!/usr/bin/env python
"""Per-sample QC: filter cells, mito%, doublet removal.

Gene filtering is done after concatenation (NORMALIZE) so a gene absent from one
sample is not dropped from all of them.
"""
import argparse
import anndata as ad
import numpy as np
import pandas as pd
import scanpy as sc
from scipy import sparse


def _is_counts(x) -> bool:
    vals = x.data if sparse.issparse(x) else np.asarray(x).ravel()
    vals = vals[:100_000]
    return vals.size > 0 and bool(np.all(vals >= 0)) and bool(np.allclose(vals, np.round(vals)))


def _check_counts_match_x(adata: ad.AnnData, counts, counts_genes, source: str,
                          n_cells: int = 500, min_overlap: float = 0.95) -> None:
    """Fail if the counts don't line up with the normalized X they came from.

    log-normalizing keeps zeros at zero, so for each cell X and its counts must detect the
    same genes. A counts matrix whose gene axis is shuffled relative to X is still integer
    and passes _is_counts, but every downstream result would be meaningless.
    """
    x = adata.X
    vals = x.data if sparse.issparse(x) else np.asarray(x).ravel()
    if vals.size == 0 or vals.min() < 0:
        return  # scaled X (negative values): zeros are not preserved, nothing to compare
    shared = adata.var_names.intersection(pd.Index(counts_genes))
    if len(shared) == 0:
        raise ValueError(f"{source} shares no gene names with X; cannot trust it as X's raw counts.")
    idx = np.sort(np.random.default_rng(0).choice(adata.n_obs, size=min(n_cells, adata.n_obs), replace=False))
    xs = sparse.csr_matrix(x[idx][:, adata.var_names.get_indexer(shared)]) != 0
    cs = sparse.csr_matrix(counts[idx][:, pd.Index(counts_genes).get_indexer(shared)]) != 0
    inter = np.asarray(xs.multiply(cs).sum(axis=1)).ravel()
    union = np.asarray(xs.sum(axis=1)).ravel() + np.asarray(cs.sum(axis=1)).ravel() - inter
    overlap = float(np.mean(inter / np.maximum(union, 1)))
    if overlap < min_overlap:
        raise ValueError(
            f"{source} does not match X: detected genes per cell overlap {overlap:.2f} "
            f"(expected >= {min_overlap}) over {len(idx)} cells. The counts' gene axis is "
            "probably misaligned with X; fix the input h5ad rather than integrating it.")


def _with_raw_counts(adata: ad.AnnData) -> ad.AnnData:
    """Return an AnnData whose X holds raw counts (X, layers['counts'] or .raw)."""
    if "counts" in adata.layers and _is_counts(adata.layers["counts"]):
        if not _is_counts(adata.X):
            _check_counts_match_x(adata, adata.layers["counts"], adata.var_names, "layers['counts']")
        adata.X = adata.layers["counts"].copy()
        return adata
    if _is_counts(adata.X):
        return adata
    if adata.raw is not None and _is_counts(adata.raw.X):
        _check_counts_match_x(adata, adata.raw.X, adata.raw.var_names, ".raw")
        return ad.AnnData(X=adata.raw.X.copy(), obs=adata.obs.copy(), var=adata.raw.var.copy())
    raise ValueError("No raw counts found in X, layers['counts'] or .raw - scVI/scANVI and "
                     "seurat_v3 HVG selection need integer counts.")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--sample", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--min-genes", type=int, default=200)
    p.add_argument("--max-pct-mt", type=float, default=20.0)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    adata = _with_raw_counts(sc.read_h5ad(args.input))
    if not sparse.issparse(adata.X):
        adata.X = sparse.csr_matrix(adata.X)
    # keep an existing batch column; only default it to the sample id
    if args.batch_key not in adata.obs:
        adata.obs[args.batch_key] = args.sample
    adata.var_names_make_unique()

    adata.var["mt"] = adata.var_names.str.upper().str.startswith("MT-")
    sc.pp.calculate_qc_metrics(adata, qc_vars=["mt"], inplace=True, percent_top=None)

    n0 = adata.n_obs
    sc.pp.filter_cells(adata, min_genes=args.min_genes)
    adata = adata[adata.obs["pct_counts_mt"] < args.max_pct_mt].copy()

    try:
        sc.pp.scrublet(adata, random_state=0)
        adata = adata[~adata.obs["predicted_doublet"]].copy()
    except Exception as e:  # scrublet can fail on tiny/synthetic data — don't kill the run
        print(f"[qc] scrublet skipped: {e}")

    # keep raw counts for scVI/scANVI
    adata.layers["counts"] = adata.X.copy()
    adata.write_h5ad(args.output)
    print(f"[qc] {args.sample}: {n0} -> {adata.n_obs} cells x {adata.n_vars} genes -> {args.output}")


if __name__ == "__main__":
    main()
