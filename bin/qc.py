#!/usr/bin/env python
"""Per-sample QC: filter, mito%, doublet removal."""
import argparse
import scanpy as sc


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--sample", required=True)
    p.add_argument("--batch-key", default="batch")
    p.add_argument("--min-genes", type=int, default=200)
    p.add_argument("--min-cells", type=int, default=3)
    p.add_argument("--max-pct-mt", type=float, default=20.0)
    p.add_argument("--output", required=True)
    args = p.parse_args()

    adata = sc.read_h5ad(args.input)
    # tag the batch so NORMALIZE can concatenate with a consistent key
    adata.obs[args.batch_key] = args.sample
    adata.var_names_make_unique()

    adata.var["mt"] = adata.var_names.str.upper().str.startswith("MT-")
    sc.pp.calculate_qc_metrics(adata, qc_vars=["mt"], inplace=True, percent_top=None)

    sc.pp.filter_cells(adata, min_genes=args.min_genes)
    sc.pp.filter_genes(adata, min_cells=args.min_cells)
    adata = adata[adata.obs["pct_counts_mt"] < args.max_pct_mt].copy()

    try:
        sc.pp.scrublet(adata)
        adata = adata[~adata.obs["predicted_doublet"]].copy()
    except Exception as e:  # scrublet can fail on tiny/synthetic data — don't kill the run
        print(f"[qc] scrublet skipped: {e}")

    # keep raw counts for scVI/scANVI
    adata.layers["counts"] = adata.X.copy()
    adata.write_h5ad(args.output)
    print(f"[qc] {args.sample}: {adata.n_obs} cells x {adata.n_vars} genes -> {args.output}")


if __name__ == "__main__":
    main()
