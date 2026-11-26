#!/usr/bin/env bash
# Download and prepare the public datasets used in docs/benchmark.md.
#
#   bash assets/download_data.sh           # pbmc, oscc, pan-cancer 100K subset
#   bash assets/download_data.sh --full    # also the full 392K-cell pan-cancer atlas
#
# Needs the conda env from env/environment.yml (conda activate sc-integrate).
# Downloads go to data/raw/ (~2.7 GB, reused on reruns); prepared per-sample h5ads and
# samplesheets go to data/<name>/. data/ is gitignored.
set -euo pipefail
cd "$(dirname "$0")/.."

python assets/prepare_real_data.py pbmc                       # ~45 MB, 12K cells
python assets/prepare_real_data.py oscc                       # ~0.3 GB, 28K cells
python assets/prepare_real_data.py tme --subsample 100000     # ~1.2 GB, 100K cells (2.4 GB download)
if [[ "${1:-}" == "--full" ]]; then
  python assets/prepare_real_data.py tme                      # ~3.9 GB, 392K cells; ~12 GB RAM to prepare
fi

echo "Done. Run e.g.:"
echo "  nextflow run . --input data/oscc/samplesheet.csv --batch_key donor_id --label_key cell_type --outdir results_oscc"
