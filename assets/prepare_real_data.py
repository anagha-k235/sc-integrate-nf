#!/usr/bin/env python
"""Download public scRNA-seq datasets and lay them out as pipeline input.

  python assets/prepare_real_data.py pbmc   # 10x PBMC 4k + 8k, 2 batches, ~12K cells (scVI paper)
  python assets/prepare_real_data.py oscc   # oral squamous cell carcinoma, 12 donors, ~28K cells (CELLxGENE)
  python assets/prepare_real_data.py tme --subsample 100000
                                         # pan-cancer tumor microenvironment atlas, 13 studies / 132 donors,
                                         # ~392K cells (CELLxGENE, Nat Commun 2024); batch = study

Writes data/<name>/<sample>.h5ad (raw counts in X, gene symbols as var_names) and
data/<name>/samplesheet.csv, then run e.g.:

  nextflow run . --input data/oscc/samplesheet.csv --batch_key donor_id --label_key cell_type
"""
import argparse
import hashlib
import re
import urllib.request
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import scanpy as sc
from scipy import sparse

OSCC_URL = "https://datasets.cellxgene.cziscience.com/986e3fb7-b087-442a-8a30-9fe94d28873f.h5ad"
TME_URL = "https://datasets.cellxgene.cziscience.com/a224abb3-7161-4a35-adc0-029b27bd4c48.h5ad"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _download(url: str, dest: Path) -> Path:
    if not dest.exists():
        print(f"downloading {url}")
        tmp = dest.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(dest)
    print(f"{dest.name} sha256={_sha256(dest)}")
    return dest


def pbmc(raw_dir: Path) -> tuple[ad.AnnData, str]:
    import scvi
    a = scvi.data.pbmc_dataset(save_path=str(raw_dir))
    a.obs["batch"] = a.obs["batch"].map({0: "pbmc8k", 1: "pbmc4k"}).astype(str)
    a.obs["cell_type"] = a.obs["str_labels"].astype(str)
    if "gene_symbols" in a.var:
        a.var_names = a.var["gene_symbols"].astype(str)
    a = ad.AnnData(X=a.X, obs=a.obs[["batch", "cell_type"]].copy(), var=pd.DataFrame(index=a.var_names))
    return a, "batch"


def _raw_matches_x(a: ad.AnnData, n: int = 500) -> float:
    """Mean Jaccard overlap of detected genes in X vs .raw over a random sample of cells."""
    idx = np.sort(np.random.default_rng(0).choice(a.n_obs, size=min(n, a.n_obs), replace=False))
    x, r = sparse.csr_matrix(a.X[idx]), sparse.csr_matrix(a.raw.X[idx])
    return float(np.mean([
        len(set(x[i].indices) & set(r[i].indices)) / max(1, len(set(x[i].indices) | set(r[i].indices)))
        for i in range(len(idx))
    ]))


def _counts_from_lognorm(a: ad.AnnData, total_col: str = "nCount_RNA", target: float = 1e4):
    """Invert X = log1p(counts / total * target); fail unless the result is integer."""
    x = sparse.csr_matrix(a.X, dtype=np.float64)
    x.data = np.expm1(x.data)
    counts = sparse.csr_matrix(x.multiply(a.obs[total_col].to_numpy(dtype=np.float64)[:, None] / target))
    err = np.abs(counts.data - np.round(counts.data))
    if err.size and err.max() > 0.05:
        raise ValueError(f"X is not log1p(counts/{total_col}*{target:g}): max rounding error {err.max():.3f}")
    counts.data = np.round(counts.data).astype(np.float32)
    counts.eliminate_zeros()
    return counts


def _cellxgene(path: Path, obs_cols: list[str]) -> ad.AnnData:
    """CELLxGENE: normalized X, raw counts in .raw, Ensembl ids with symbols in feature_name."""
    a = ad.read_h5ad(path)
    counts, var = a.X, a.var
    if a.raw is not None:
        overlap = _raw_matches_x(a)
        if overlap > 0.99:
            counts, var = a.raw.X, a.raw.var
        else:
            # seen in the pan-cancer TME atlas: .raw's gene axis does not line up with X for most
            # studies (integer, so a counts check alone passes). Rebuild counts from X instead.
            print(f"WARNING: .raw does not match X (detected-gene Jaccard {overlap:.2f}); "
                  "rebuilding counts from X and nCount_RNA")
            counts = _counts_from_lognorm(a)
    out = ad.AnnData(X=counts, obs=a.obs[obs_cols].copy(),
                     var=pd.DataFrame(index=var["feature_name"].astype(str).values))
    out.obs = out.obs.astype(str)
    return out


def oscc(raw_dir: Path) -> tuple[ad.AnnData, str]:
    a = _cellxgene(_download(OSCC_URL, raw_dir / "oscc_cellxgene.h5ad"),
                   ["donor_id", "cell_type", "disease", "tissue"])
    return a, "donor_id"


def tme(raw_dir: Path) -> tuple[ad.AnnData, str]:
    # one h5ad per donor; the pipeline's batch key is the study (harm_study), which
    # carries the assay/protocol differences (10x v1/v2/v3, 5', inDrop, Smart-seq2)
    a = _cellxgene(_download(TME_URL, raw_dir / "tme_cellxgene.h5ad"),
                   ["donor_id", "harm_study", "cell_type", "assay", "tissue", "disease", "harm_sample.type"])
    return a, "donor_id"


DATASETS = {"pbmc": pbmc, "oscc": oscc, "tme": tme}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("dataset", choices=DATASETS)
    p.add_argument("--outdir", default="data")
    p.add_argument("--subsample", type=int, default=None, help="random subset of N cells (seed 0)")
    args = p.parse_args()

    name = args.dataset + (f"_{args.subsample // 1000}k" if args.subsample else "")
    out = Path(args.outdir) / name
    raw_dir = Path(args.outdir) / "raw"
    out.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    adata, split_key = DATASETS[args.dataset](raw_dir)
    adata.var_names_make_unique()
    if args.subsample and args.subsample < adata.n_obs:
        adata = sc.pp.subsample(adata, n_obs=args.subsample, random_state=0, copy=True)
    rows = []
    for value in sorted(adata.obs[split_key].unique()):
        sample = re.sub(r"[^A-Za-z0-9_.-]", "_", str(value))
        sub = adata[adata.obs[split_key] == value].copy()
        sub.write_h5ad(out / f"{sample}.h5ad")
        rows.append({"sample": sample, "h5ad": f"{sample}.h5ad"})
        print(f"  {sample}: {sub.n_obs} cells")
    pd.DataFrame(rows).to_csv(out / "samplesheet.csv", index=False)
    print(f"{name}: {adata.n_obs} cells x {adata.n_vars} genes, {len(rows)} samples "
          f"(one file per '{split_key}') -> {out}/samplesheet.csv")


if __name__ == "__main__":
    main()
