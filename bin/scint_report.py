#!/usr/bin/env python
"""Render a standalone HTML report: benchmark mode, ranked metrics table,
Total-score bar chart, and a UMAP grid (batch / label per method).

Also writes summary.md + scores.png + umap.png: plain files that render on GitHub
(see assets/publish_results.py)."""
import argparse
import base64
import io
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _png(fig, path=None) -> str:
    if path:
        fig.savefig(path, dpi=110)
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=110); plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def _md(df: pd.DataFrame) -> str:
    """GitHub markdown table (avoids a tabulate dependency)."""
    head = "| " + " | ".join([str(df.index.name or "")] + [str(c) for c in df.columns]) + " |"
    sep = "|---" + "|---:" * len(df.columns) + "|"
    rows = ["| " + " | ".join([str(i)] + [f"{v:.3f}" if isinstance(v, float) else str(v) for v in r]) + " |"
            for i, r in zip(df.index, df.itertuples(index=False))]
    return "\n".join([head, sep] + rows)


def _umap_grid(umaps: list[str]) -> str:
    tables = [pd.read_csv(f, index_col=0) for f in sorted(umaps)]
    if not tables:
        return ""
    fig, axes = plt.subplots(len(tables), 2, figsize=(10, 4.2 * len(tables)), squeeze=False)
    for row, t in zip(axes, tables):
        for ax, col in zip(row, ["batch", "label"]):
            cats = t[col].astype("category")
            n = cats.cat.categories.size
            cmap = plt.cm.tab10 if n <= 10 else plt.cm.tab20
            colors = [cmap(i % cmap.N) for i in range(n)]
            # shuffled draw order so no category hides another
            order = t.sample(frac=1, random_state=0).index
            ax.scatter(t.loc[order, "UMAP1"], t.loc[order, "UMAP2"], s=2, rasterized=True,
                       c=[colors[k] for k in cats.loc[order].cat.codes])
            for i, cat in enumerate(cats.cat.categories):
                ax.scatter([], [], s=8, color=colors[i], label=cat)
            ax.set_title(f"{t['method'].iloc[0]} - {col}")
            ax.set_xticks([]); ax.set_yticks([])
            if cats.cat.categories.size <= 20:
                ax.legend(markerscale=4, fontsize=7, frameon=False, loc="center left", bbox_to_anchor=(1, 0.5))
    fig.tight_layout()
    return f'<h2>UMAP per method</h2><img src="data:image/png;base64,{_png(fig, "umap.png")}" style="max-width:100%">'


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--metrics", required=True)
    p.add_argument("--mode", required=True, help="benchmark_mode.txt")
    p.add_argument("--umaps", nargs="*", default=[])
    p.add_argument("--output", required=True)
    args = p.parse_args()

    mode = open(args.mode).read().strip()
    df = pd.read_csv(args.metrics, index_col=0)
    df = df.apply(pd.to_numeric, errors="coerce")
    score_col = next((c for c in ["Total", "Overall"] if c in df.columns), df.columns[-1])
    df = df.dropna(subset=[score_col])
    ranked = df.sort_values(score_col, ascending=False)

    fig, ax = plt.subplots(figsize=(6, 3))
    ranked[score_col].plot.barh(ax=ax, color="#4C72B0")
    ax.invert_yaxis(); ax.set_xlabel(score_col); fig.tight_layout()
    png = _png(fig, "scores.png")

    full = mode.startswith("scib-metrics")
    banner = ("" if full else
              '<p style="background:#fdecea;padding:8px;border-left:4px solid #c62828">'
              "<b>Fallback metrics:</b> the scib-metrics suite failed, so only core metrics were computed. "
              "Scores are not comparable with full-suite runs.</p>")

    html = f"""<!doctype html><meta charset="utf-8">
<title>sc-integrate-nf report</title>
<style>body{{font-family:system-ui,Arial;margin:2rem;max-width:1000px}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #ddd;padding:6px 10px;text-align:right}}
th{{background:#f4f4f4}}td:first-child,th:first-child{{text-align:left}}</style>
<h1>Single-cell integration benchmark</h1>
{banner}
<p>Methods ranked by <b>{score_col}</b> (benchmark mode: <b>{mode}</b>). Higher is better.</p>
<img src="data:image/png;base64,{png}" style="max-width:100%">
<h2>Full metrics</h2>
{ranked.round(3).to_html()}
{_umap_grid(args.umaps)}
"""
    with open(args.output, "w") as fh:
        fh.write(html)

    cols = [c for c in ["Batch correction", "Bio conservation", score_col] if c in ranked.columns]
    with open("summary.md", "w") as fh:
        fh.write(f"Benchmark mode: **{mode}**. Methods ranked by **{score_col}** (higher is better).\n\n")
        fh.write(_md(ranked[cols]) + "\n\n<details><summary>All metrics</summary>\n\n")
        fh.write(_md(ranked.T) + "\n\n</details>\n")
    print(f"[report] {args.output} (best = {ranked.index[0]}, mode = {mode})")


if __name__ == "__main__":
    main()
